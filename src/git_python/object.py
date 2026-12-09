import hashlib, zlib


class GitObject:
    def __init__(
        self,
        obj_type: str,
        content: str,
    ):
        self.obj_type = obj_type
        self.content = content.encode()

    def hash(self) -> str:
        header = f"{self.obj_type} {len(self.content)}\0".encode()
        store = header + self.content
        return hashlib.sha1(store).hexdigest()

    def serialize(self) -> bytes:
        header = f"{self.obj_type} {len(self.content)}\0".encode()
        return zlib.compress(header + self.content)

    @classmethod
    def deserialize(cls, data: bytes) -> "GitObject":
        decompressed = zlib.decompress(data)
        null_idx = decompressed.find(b"\0")
        header = decompressed[null_idx:]
        content = decompressed[null_idx + 1 :]
        obj_type, _ = header.split()
        return cls(obj_type, content)
