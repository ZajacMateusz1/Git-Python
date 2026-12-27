from pathlib import Path
import json, hashlib

from git_python.object import GitObject
from git_python.blob import Blob
from git_python.tree import Tree


class Repository:
    def __init__(self, path: str = "."):
        self.path = Path(path).resolve()
        self.git_dir = self.path / ".pygit"
        self.objects_dir = self.git_dir / "objects"
        self.refs_dir = self.git_dir / "refs"
        self.heads_dir = self.refs_dir / "heads"
        self.head_file = self.git_dir / "HEAD"
        self.index_file = self.git_dir / "index"
        self.gitignore_file = self.path / ".pygitignore"

    def init(self) -> None:
        if self.git_dir.exists():
            raise Exception("Repository already exists.")

        self.git_dir.mkdir()
        self.objects_dir.mkdir()
        self.refs_dir.mkdir()
        self.heads_dir.mkdir()

        self.head_file.write_text("ref: refs/heads/main\n")
        self._save_index({})

        print(f"Initialized empty Git repository in {self.git_dir}")

    def _load_index(self) -> dict[str, str]:
        if not self.index_file.exists():
            return {}
        try:
            return json.loads(self.index_file.read_text())
        except json.JSONDecodeError:
            return {}

    def _save_index(self, index: dict[str, str]) -> None:
        self.index_file.write_text(json.dumps(index, indent=2))

    def _store_object(self, obj: GitObject) -> str:
        obj_hash = obj.hash()
        obj_dir = self.objects_dir / obj_hash[:2]
        obj_dir.mkdir(exist_ok=True)
        obj_file = obj_dir / obj_hash[2:]
        if not obj_file.exists():
            obj_file.write_bytes(obj.serialize())
        return obj_hash

    def _add_file(self, file: str) -> None:
        path = self.path / file
        content = path.read_bytes()
        blob = Blob(content)
        obj_hash = self._store_object(blob)
        index = self._load_index()
        index[file] = obj_hash
        self._save_index(index)

        print(f"Added '{path}'")

    def _add_directory(self, directory: str) -> None:
        directory_path = self.path / directory
        for root, dirnames, filenames in directory_path.walk():
            if ".pygit" in str(root):
                continue
            for filename in filenames:
                file_path = Path(root) / filename
                relative_path = file_path.relative_to(self.path)
                self._add_file(str(relative_path))

    def add(self, files: list[str]) -> None:
        if not self.git_dir.exists():
            raise Exception("Not a git repository. Please run 'init' first.")
        if not files:
            raise Exception("No files specified to add.")

        for element in files:
            if ".pygit" in element:
                raise Exception("Cannot add files from the .pygit directory.")

            file_path = self.path / element
            if not file_path.exists():
                raise Exception(f"File '{element}' does not exist.")

            if file_path.is_file():
                self._add_file(element)
            elif file_path.is_dir():
                self._add_directory(element)
            else:
                raise Exception(f"'{element}' is neither a file nor a directory.")

    def _build_nested_index(self) -> dict[str, str]:
        index_file = self._load_index()
        index = {}
        if not index_file:
            return index
        for path, blob_hash in index_file.items():
            path_elements = path.split("/")
            if len(path_elements) == 1:
                index[path_elements[0]] = blob_hash
            else:
                curr = index
                for path_element in path_elements[:-1]:
                    if path_element not in curr:
                        curr[path_element] = {}
                    curr = curr[path_element]
                curr[path_elements[-1]] = blob_hash
        return index

    def _create_tree_from_index(self, index: dict[str, str]) -> Tree:
        tree = Tree()
        for name in index:
            if isinstance(index[name], dict):
                child_tree = self._create_tree_from_index(index[name])
                tree.add_entry(
                    name,
                    "040000",
                    child_tree.hash(),
                )
                self._store_object(child_tree)
            else:
                tree.add_entry(name, "100644", index[name])
        return tree

    def commit(self, message: str, author: str) -> None:
        nested_index = self._build_nested_index()
        tree = self._create_tree_from_index(nested_index)
        self._store_object(tree)
