class TrieNode:
    def __init__(self):
        self.children: dict[str, "TrieNode"] = {}
        self.is_end = False


class Trie:
    def __init__(self):
        self.root = TrieNode()
        self._count = 0

    def insert(self, word: str) -> None:
        node = self.root
        for ch in word:
            node = node.children.setdefault(ch, TrieNode())
        if not node.is_end:
            node.is_end = True
            self._count += 1

    def _walk(self, s: str):
        node = self.root
        for ch in s:
            node = node.children.get(ch)
            if node is None:
                return None
        return node

    def search(self, word: str) -> bool:
        node = self._walk(word)
        return node is not None and node.is_end

    def starts_with(self, prefix: str) -> bool:
        node = self._walk(prefix)
        return node is not None and (node.is_end or bool(node.children))

    def words_with_prefix(self, prefix: str) -> list[str]:
        out = []

        def collect(node, path):
            if node.is_end:
                out.append(path)
            for ch, child in node.children.items():
                collect(child, path + ch)

        node = self._walk(prefix)
        if node is not None:
            collect(node, prefix)
        return sorted(out)
