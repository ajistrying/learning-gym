from exercise import Trie, TrieNode


def build(*words):
    t = Trie()
    for w in words:
        t.insert(w)
    return t


def count_nodes(node):
    return 1 + sum(count_nodes(c) for c in node.children.values())


def test_example():
    t = build("car", "cart", "cat")
    assert t.search("car") and t.search("cart") and t.search("cat")
    assert not t.search("ca") and not t.search("carts") and not t.search("dog")
    assert t.starts_with("ca") and t.starts_with("cart") and not t.starts_with("cb")
    assert t.words_with_prefix("car") == ["car", "cart"]
    assert t.words_with_prefix("c") == ["car", "cart", "cat"]
    assert t.words_with_prefix("x") == []


def test_shares_prefix_nodes():
    t = build("car", "cart", "cat", "car")
    assert isinstance(t.root, TrieNode)
    assert count_nodes(t.root) == 6
    node = t.root.children["c"].children["a"]
    assert not node.is_end and set(node.children) == {"r", "t"}


def test_no_flat_word_storage():
    t = build("alpha", "beta")
    stored = [v for v in vars(t).values() if isinstance(v, (list, set, tuple, dict))]
    assert not any("alpha" in v for v in stored), "keep words in the tree, not in a side collection"


def test_empty_trie_and_empty_string():
    t = Trie()
    assert not t.search("") and not t.starts_with("") and not t.starts_with("a")
    assert t.words_with_prefix("") == []
    t.insert("")
    assert t.search("") and t.words_with_prefix("") == [""]


def test_empty_prefix_lists_everything_sorted():
    words = ["to", "tea", "ted", "ten", "inn", "in", "i", "a"]
    t = build(*words)
    assert t.words_with_prefix("") == sorted(words)
    assert t.words_with_prefix("te") == ["tea", "ted", "ten"]
    assert t.starts_with("")
