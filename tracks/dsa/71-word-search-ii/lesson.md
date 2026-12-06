# Word search II: trie + backtracking

**Why this exists.** Exercise 70 searched a grid for *one* word. Now you get a board and a dictionary
of thousands of words: "which of these appear?" (Boggle, word games, matching many patterns against
one text). Running 70 once per word repeats the same grid walks over and over: `oath`, `oats` and
`oaths` all walk o-a-t. A **trie** (09) of the words lets one walk serve every word with that prefix.

## The combination

- The **grid DFS** from 70 (mark, explore 4 neighbors, unmark) generates candidate paths.
- The **trie** says whether the letters spelled so far are a prefix of *any* word. If not, stop:
  no word can come from this path. That is the pruning, now for all words at once.
- The DFS carries the **trie node** instead of an index into one word. Moving to a neighbor cell with
  letter `ch` means moving to `node.children[ch]`.

```
words: oath, oat, eat          trie:  (root)
                                       /    \
board: o a a n                        o      e
       e t a e                        |      |
       i h k r                        a      a
       i f l v                        |      |
                                      t*     t*      * = word ends here (node.word = "oat"/"eat")
                                      |
                                      h*  ("oath")
```

Trace from (0,0) 'o': root has 'o' -> node(o). Neighbors: (0,1) 'a' in node(o).children -> node(oa).
(1,1) 't' -> node(oat): word "oat" found, record it. (2,1) 'h' -> node(oath): "oath" found. Every other
neighbor's letter is not a child: those branches are never entered. One walk, two words.

## Details that matter

**Store the word at its end node** (`node.word = "oath"`): when you get there you can record it
directly instead of rebuilding it from the path.

**Report each word once.** The same word may be spelled by several paths. After recording, set
`node.word = None`.

**Prune the trie as you go.** After exploring below a node, if it has no children and no word left,
delete it from its parent. Found words vanish, and once every word under a branch is found the branch
is gone. On a board of all `a`'s with words `a`, `aa`, ..., this is the difference between one walk and
re-walking millions of paths from every start cell.

**Restore the board.** Same rule as 70: mark the cell (`'#'`), recurse, put the letter back.

## Complexity
- Build: O(total letters in words).
- Search: O(R * C * 3^(L-1)) worst case for longest word length L (4 directions at the first step, 3
  after), but in practice bounded by how much of the trie the board can actually spell, and independent
  of how many words share each prefix.
- Space: O(total letters) for the trie, O(L) recursion depth.

## One word or many?

| Situation | Pick |
|---|---|
| One word | 70: DFS with mark/unmark, letter-count pruning |
| Many words, shared prefixes | trie + DFS (this one) |
| Many words, only "is X in the dictionary?" | a set |
| "Which words start with this prefix?" | trie (09) |
| Words can be any substring of a text (not a grid) | Aho-Corasick (trie + failure links) |

## Your task (`exercise.py`)
`find_words(board, words) -> list[str]`
- `board` is a non-empty list of lists of lowercase letters; `words` is a list of non-empty strings
  (may contain duplicates).
- Return every word that can be spelled by a path of up/down/left/right moves using each cell at most
  once in that word. Each word at most once, any order. Leave `board` as you found it.
- `TrieNode` is given in `exercise.py` (`children` dict and a `word` slot); use it or write your own.

Examples: board `oaan / etae / ihkr / iflv`, words `["oath", "pea", "eat", "rain"]` ->
`["eat", "oath"]` (any order).

The tests include about 100,000 words on a 12 x 12 board (word-by-word search is too slow) and a
10 x 10 board of `a`'s with words `a` ... `aaaaaaaaaaaaaaa` (needs trie pruning).

## Interview variants
- **Boggle** with 8 directions: the same code with 8 neighbor offsets.
- **Concatenated words**, **word break II**: trie + DFS over a string instead of a grid.
- **Stream of characters** (does any word end at this point?): a trie of the *reversed* words.
- Follow-up questions: "what if the board is huge and the word list small?" (back to per-word search
  with letter-count pruning); "what if words change often?" (trie insert/delete, 09).

## How this connects
- **09 (trie)**: the structure, with `word` stored at the end node and nodes removed when empty.
- **70 (word search)**: the single-word version; same mark / explore / unmark grid DFS.
- **29-31 (backtracking)**: choose / explore / un-choose; the trie is a shared pruning oracle.
- **27 (count islands)** and **10 (graph BFS/DFS)**: grid neighbors and visited marking; here marks are
  undone because cells can be reused by other paths.
- **11 (union-find)** and **41-44 (graph algorithms)**: polynomial tools for connectivity and
  distances; word search needs actual paths, so it stays exponential in the worst case and lives or
  dies by pruning.
