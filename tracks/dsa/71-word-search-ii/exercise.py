class TrieNode:
    def __init__(self):
        self.children: dict[str, "TrieNode"] = {}
        self.word: str | None = None  # set on the node that ends a word


def find_words(board: list[list[str]], words: list[str]) -> list[str]:
    raise NotImplementedError
