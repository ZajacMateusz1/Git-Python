from git_python.object import GitObject


class Tree(GitObject):
    def __init__(self, entries: list[tuple[str, str, str]] | None = None):
        self._entries = entries if entries is not None else []
        self._content = self._serialize_entries()
        super().__init__("tree", self._content)

    def _serialize_entries(self) -> bytes:
        content = b""
        for name, mode, object_hash in sorted(self._entries):
            content += f"{name} {mode}\0".encode()
            content += bytes.fromhex(object_hash)
        return content

    @classmethod
    def _deserialize_entries(cls, content: bytes) -> list[tuple[str, str, str]]:
        entries = []
        while content:
            null_index = content.find(b"\0")
            if null_index == -1:
                break
            entry = content[:null_index].decode()
            content = content[null_index + 1 :]
            name, mode = entry.split(" ", 1)
            object_hash = content[:20].hex()
            content = content[20:]
            entries.append((name, mode, object_hash))
        return cls(entries)

    def add_entry(self, name: str, mode: str, object_hash: str) -> None:
        self._entries.append((name, mode, object_hash))
        self._content = self._serialize_entries()
