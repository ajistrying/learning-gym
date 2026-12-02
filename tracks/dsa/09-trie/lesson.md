# Trie (prefix tree)

**Why this exists.** Autocomplete, spell checkers and IP routing all ask the same question: "which
stored strings start with this prefix?" A hash set can answer "is this exact word stored?" but a
prefix query means scanning every word. A **trie** stores strings as paths of characters from a root,
so words that share a prefix share the nodes for it. Answering a prefix query is just walking the
prefix, then everything below that node is a match.

```
         (root)
           c
           a
         /   \
        r*    t*        * = a word ends here
        |
        t*              words: car, cart, cat
```

**First principles**
- Each node has `children`: a mapping from one character to the next node.
- A node needs an `is_end` flag: "car" is a word, but the `a` node in "cart" is not, even though both
  lie on the same path.
- `search(word)` and `starts_with(prefix)` walk the same way; they differ only in whether they require
  `is_end` at the last node.
- Collecting all words under a node is a depth-first walk that carries the characters so far.

**The rule for this exercise.** Build the tree. Do not keep a flat list or set of all words on the side
(the tests look at the node structure). A `dict` for each node's children is fine and normal.

## Your task (`exercise.py`)
`TrieNode` is given (`children: dict[str, TrieNode]`, `is_end: bool`). Implement `Trie` with a `root`:
- `insert(word)`: inserting the same word twice is harmless. The empty string is a valid word.
- `search(word) -> bool`: exact word stored?
- `starts_with(prefix) -> bool`: is any stored word prefixed by it? (`""` is a prefix of every word,
  so it is True when the trie has at least one word.)
- `words_with_prefix(prefix) -> list[str]`: all stored words starting with `prefix`, sorted.

Example: insert car, cart, cat -> `search("ca") is False`, `starts_with("ca") is True`,
`words_with_prefix("car") == ["car", "cart"]`.
