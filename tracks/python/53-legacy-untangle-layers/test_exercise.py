import ast
import json
from datetime import date
from pathlib import Path

import pytest

import exercise


def seed():
    def book(title, borrower=None, due=None):
        return {"title": title, "borrower": borrower, "due": due}
    return {
        "books": {
            "111": book("Dune"), "222": book("Emma", "bo", "2026-11-10"), "333": book("Ulysses"),
            "666": book("Beloved", "di", "2026-11-20"), "777": book("Ivanhoe", "di", "2026-11-20"),
            "888": book("Lolita", "di", "2026-11-20"),
        },
        "members": {"ada": {"fines": 0}, "bo": {"fines": 0}, "cy": {"fines": 600}, "di": {"fines": 0}},
    }


@pytest.fixture
def cli(tmp_path, monkeypatch, capsys):
    """Run the tool like the shell does: a JSON file at DB_PATH, argv in, exit code and stdout out."""
    path = tmp_path / "library.json"
    path.write_text(json.dumps(seed()))
    monkeypatch.setattr(exercise, "DB_PATH", str(path))

    def run(*argv):
        try:
            code = exercise.main(list(argv)) or 0
        except SystemExit as e:
            code = e.code
        db = json.loads(path.read_text()) if path.exists() else None
        return code, capsys.readouterr().out.strip(), db
    run.path = path
    return run


# ---- characterization: the tool behaves exactly as before ----

def test_borrow(cli):
    code, out, db = cli("borrow", "111", "ada", "--date", "2026-11-02")
    assert (code, out) == (0, "ada borrowed Dune, due 2026-11-16")
    assert db["books"]["111"] == {"title": "Dune", "borrower": "ada", "due": "2026-11-16"}


def test_date_flag_can_come_first(cli):
    assert cli("--date", "2026-11-02", "borrow", "111", "ada")[:2] == (0, "ada borrowed Dune, due 2026-11-16")


@pytest.mark.parametrize("argv,message", [
    (["borrow", "222", "ada"], "error: Emma is out until 2026-11-10"),
    (["borrow", "999", "ada"], "error: no book 999"),
    (["borrow", "111", "zed"], "error: unknown member zed"),
    (["borrow", "999", "zed"], "error: unknown member zed"),       # member is checked first
    (["borrow", "111", "cy"], "error: cy owes 6.00, pay first"),
    (["borrow", "111", "di"], "error: di already has 3 books"),
    (["return", "111"], "error: 111 is not on loan"),
    (["return", "999"], "error: 999 is not on loan"),
])
def test_rule_violations_exit_1_and_change_nothing(cli, argv, message):
    code, out, db = cli(*argv, "--date", "2026-11-02")
    assert (code, out, db) == (1, message, seed())


def test_late_return_charges_a_fine(cli):
    code, out, db = cli("return", "222", "--date", "2026-11-13")
    assert (code, out) == (0, "bo returned Emma 3 days late, fine 0.75")
    assert db["members"]["bo"] == {"fines": 75}
    assert db["books"]["222"] == {"title": "Emma", "borrower": None, "due": None}


def test_on_time_return(cli):
    code, out, db = cli("return", "222", "--date", "2026-11-10")
    assert (code, out, db["members"]["bo"]) == (0, "bo returned Emma", {"fines": 0})


def test_bad_date_exits_2(cli):
    assert cli("borrow", "111", "ada", "--date", "2026-13-01") == (2, "error: bad date '2026-13-01'", seed())


@pytest.mark.parametrize("argv", [[], ["borrow", "111"], ["return"], ["return", "222", "--date"], ["lend", "111"]])
def test_usage_exits_2(cli, argv):
    code, out, db = cli(*argv)
    assert (code, out, db) == (2, exercise.USAGE, seed())
    assert out.startswith("usage: library borrow ISBN MEMBER [--date YYYY-MM-DD] | library return ISBN")


def test_missing_file_is_an_empty_library(cli):
    cli.path.unlink()
    assert cli("borrow", "111", "ada", "--date", "2026-11-02") == (1, "error: unknown member ada", None)


# ---- structure: four layers, dependencies point one way ----

LAYERS = {
    "domain": {"LoanError", "Book", "Library", "Loan", "Returned", "borrow", "return_book", "renew"},
    "storage": {"JsonLibraryStore"},
    "service": {"LibraryStore", "LibraryService"},
    "cli": {"main"},
}
MAY_USE = {"domain": set(), "storage": {"domain"}, "service": {"domain"}, "cli": {"domain", "storage", "service"}}
NO_IO = {"print", "open", "input", "sys", "os", "json", "Path", "argparse", "date.today", "datetime.now"}


def module_graph():
    tree = ast.parse(Path(exercise.__file__).read_text())
    top = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef | ast.ClassDef):
            top[node.name] = node
        elif isinstance(node, ast.Assign | ast.AnnAssign):
            for target in node.targets if isinstance(node, ast.Assign) else [node.target]:
                if isinstance(target, ast.Name):
                    top[target.id] = node

    def refs(node):
        names = {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}
        return names | {f"{n.value.id}.{n.attr}" for n in ast.walk(node)
                        if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name)}
    return top, refs


def uses(name):
    """Everything `name` references, following unlisted helpers (like _parse) transitively."""
    top, refs = module_graph()
    listed = set().union(*LAYERS.values())
    assert name in top, f"{name} is not defined at module level yet"
    seen, todo, found = set(), [name], set()
    while todo:
        current = todo.pop()
        if current in seen:
            continue
        seen.add(current)
        for ref in refs(top[current]):
            found.add(ref)
            if ref in top and ref not in listed:
                todo.append(ref)
    return found


def layer_of(name):
    return next((layer for layer, names in LAYERS.items() if name in names), None)


def test_every_layer_member_exists():
    top, _ = module_graph()
    missing = set().union(*LAYERS.values()) - set(top)
    assert not missing, f"define these at module level: {sorted(missing)}"


@pytest.mark.parametrize("layer", ["domain", "storage", "service"])
def test_dependencies_point_one_way(layer):
    for name in LAYERS[layer]:
        wrong = {ref for ref in uses(name) if layer_of(ref) not in (None, layer, *MAY_USE[layer])}
        assert not wrong, f"{layer} code {name} must not depend on {sorted(wrong)} ({[layer_of(w) for w in wrong]})"


@pytest.mark.parametrize("layer", ["domain", "service"])
def test_no_io_in_domain_or_service(layer):
    for name in LAYERS[layer]:
        found = uses(name) & NO_IO
        assert not found, f"{name} ({layer}) does I/O or reads the clock: {sorted(found)}"


# ---- each layer is testable on its own ----

def library():
    Book = exercise.Book
    return exercise.Library(
        books={"111": Book("Dune"), "222": Book("Emma", "bo", date(2026, 11, 10))},
        members={"ada": 0, "bo": 0, "cy": 600})


def test_domain_without_files_or_stdout():
    lib = library()
    loan = exercise.borrow(lib, "111", "ada", date(2026, 11, 2))
    assert loan == exercise.Loan("ada", "Dune", date(2026, 11, 16))
    assert lib.books["111"] == exercise.Book("Dune", "ada", date(2026, 11, 16))
    returned = exercise.return_book(lib, "222", date(2026, 11, 13))
    assert returned == exercise.Returned("bo", "Emma", 3, 75)
    assert lib.members["bo"] == 75 and lib.books["222"] == exercise.Book("Emma")
    with pytest.raises(exercise.LoanError, match="cy owes 6.00, pay first"):
        exercise.borrow(lib, "111", "cy", date(2026, 11, 2))
    assert issubclass(exercise.LoanError, Exception)


class MemoryStore:
    def __init__(self, lib):
        self.lib, self.saves = lib, 0

    def load(self):
        return self.lib

    def save(self, lib):
        self.lib, self.saves = lib, self.saves + 1


def test_service_with_an_in_memory_store():
    store = MemoryStore(library())
    service = exercise.LibraryService(store)
    assert service.borrow("111", "ada", date(2026, 11, 2)).due == date(2026, 11, 16)
    assert store.saves == 1
    with pytest.raises(exercise.LoanError):
        service.borrow("111", "bo", date(2026, 11, 2))
    assert store.saves == 1, "a broken rule must not be saved"


def test_json_store_round_trip(tmp_path):
    path = tmp_path / "lib.json"
    path.write_text(json.dumps(seed()))
    store = exercise.JsonLibraryStore(path)
    lib = store.load()
    assert lib.books["222"] == exercise.Book("Emma", "bo", date(2026, 11, 10))
    assert lib.members["cy"] == 600
    store.save(lib)
    assert json.loads(path.read_text()) == seed()
    assert exercise.JsonLibraryStore(tmp_path / "missing.json").load() == exercise.Library({}, {})


def test_main_accepts_any_store(capsys):
    store = MemoryStore(library())
    assert exercise.main(["borrow", "111", "ada", "--date", "2026-11-02"], store=store) == 0
    assert capsys.readouterr().out == "ada borrowed Dune, due 2026-11-16\n"


# ---- the new requirement: renew ----

def test_renew_in_the_domain():
    lib = library()
    assert exercise.renew(lib, "222", date(2026, 11, 8)) == exercise.Loan("bo", "Emma", date(2026, 11, 22))
    assert lib.books["222"].due == date(2026, 11, 22)
    assert exercise.renew(lib, "222", date(2026, 11, 22)).due == date(2026, 12, 6)  # due today is fine
    with pytest.raises(exercise.LoanError, match="Emma is overdue since 2026-12-06, return it first"):
        exercise.renew(lib, "222", date(2026, 12, 7))
    with pytest.raises(exercise.LoanError, match="111 is not on loan"):
        exercise.renew(lib, "111", date(2026, 11, 8))


def test_renew_from_the_command_line(cli):
    code, out, db = cli("renew", "222", "--date", "2026-11-08")
    assert (code, out) == (0, "bo renewed Emma, due 2026-11-22")
    assert db["books"]["222"]["due"] == "2026-11-22"
    assert cli("renew", "222", "--date", "2026-11-23")[:2] == (1, "error: Emma is overdue since 2026-11-22, return it first")
    assert "renew ISBN" in exercise.USAGE
