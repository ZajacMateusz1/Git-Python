from pathlib import Path
import json


class Repository:
    def __init__(self, path: str = "."):
        self.path = Path(path).resolve()
        self.git_dir = self.path / ".pygit"
        self.objects_dir = self.git_dir / "objects"
        self.refs_dir = self.git_dir / "refs"
        self.heads_dir = self.refs_dir / "heads"
        self.head_file = self.git_dir / "HEAD"
        self.index_file = self.git_dir / "index"

    def init(self) -> None:
        if self.git_dir.exists():
            raise Exception("Repository already exists.")

        self.git_dir.mkdir()
        self.objects_dir.mkdir()
        self.refs_dir.mkdir()
        self.heads_dir.mkdir()

        self.head_file.write_text("ref: refs/heads/main\n")
        self.index_file.write_text(json.dumps({}, indent=2))

        print(f"Initialized empty Git repository in {self.git_dir}")

    def add(self, files: list[str]) -> None:
        if not self.git_dir.exists():
            raise Exception("Not a git repository. Please run 'git init' first.")

        for file in files:
            file_path = self.path / file
            if not file_path.exists():
                raise Exception(f"File '{file}' does not exist.")

            if file_path.is_file():
                print(f"'{file}' is a file.")
            elif file_path.is_dir():
                print(f"'{file}' is a directory.")
            else:
                raise Exception(f"'{file}' is neither a file nor a directory.")
