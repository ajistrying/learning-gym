import json
from itertools import count
from typing import Protocol

import pytest

from exercise import InMemoryTaskRepository, JsonTaskRepository, Task, TaskRepository, TaskService


@pytest.fixture(params=["memory", "json"])
def repo(request, tmp_path):
    if request.param == "memory":
        return InMemoryTaskRepository()
    return JsonTaskRepository(tmp_path / "tasks.json")


# ---- contract: every repository must pass these ----

def test_protocol():
    assert Protocol in TaskRepository.__mro__


def test_empty(repo):
    assert repo.all() == []
    with pytest.raises(KeyError):
        repo.get("nope")
    with pytest.raises(KeyError):
        repo.delete("nope")


def test_save_get_replace_delete(repo):
    repo.save(Task("1", "a"))
    repo.save(Task("2", "b"))
    repo.save(Task("1", "a", done=True))
    assert repo.get("1") == Task("1", "a", done=True)
    assert repo.all() == [Task("1", "a", done=True), Task("2", "b")]
    repo.delete("1")
    assert repo.all() == [Task("2", "b")]


# ---- JSON specifics ----

def test_json_persists_across_instances(tmp_path):
    path = tmp_path / "tasks.json"
    JsonTaskRepository(path).save(Task("1", "write tests"))
    assert JsonTaskRepository(path).get("1") == Task("1", "write tests")
    assert json.loads(path.read_text()) == [{"id": "1", "title": "write tests", "done": False}]


# ---- service, using either repository ----

def test_service(repo):
    ids = count(1)
    svc = TaskService(repo, new_id=lambda: str(next(ids)))
    a = svc.create("  buy milk ")
    b = svc.create("call mum")
    assert a == Task("1", "buy milk")
    assert svc.complete("1") == Task("1", "buy milk", done=True)
    assert svc.pending() == [b]
    with pytest.raises(ValueError):
        svc.create("   ")
    with pytest.raises(KeyError):
        svc.complete("99")


def test_service_default_ids_are_unique():
    svc = TaskService(InMemoryTaskRepository())
    assert svc.create("a").id != svc.create("b").id
