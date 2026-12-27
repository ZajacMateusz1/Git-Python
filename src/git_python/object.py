import hashlib, zlib


class GitObject:
    def __init__(
        self,
        obj_type: str,
        content: bytes,
    ):
        self._obj_type = obj_type
        self._content = content

    def hash(self) -> str:
        header = f"{self._obj_type} {len(self._content)}\0".encode()
        store = header + self._content
        return hashlib.sha1(store).hexdigest()

    def serialize(self) -> bytes:
        header = f"{self._obj_type} {len(self._content)}\0".encode()
        return zlib.compress(header + self._content)

    @classmethod
    def deserialize(cls, data: bytes) -> "GitObject":
        decompressed = zlib.decompress(data)
        null_idx = decompressed.find(b"\0")
        header = decompressed[:null_idx]
        content = decompressed[null_idx + 1 :]
        obj_type, _ = header.split()
        return cls(obj_type.decode(), content)
