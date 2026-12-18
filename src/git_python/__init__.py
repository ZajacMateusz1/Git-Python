import argparse
import sys

from git_python.repository import Repository


def main() -> None:
    parser = argparse.ArgumentParser(description="Git-Python")
    subparsers = parser.add_subparsers(dest="command")

    init_parser = subparsers.add_parser("init", help="Initialize a new Git repository")
    add_parser = subparsers.add_parser("add", help="Add files to the staging area")
    add_parser.add_argument("files", nargs="+", help="Files to add to the staging area")
    commit_parser = subparsers.add_parser(
        "commit", help="Commit changes to the repository"
    )
    commit_parser.add_argument("-m", "--message", required=True, help="Commit message")

    args = parser.parse_args()

    repo = Repository()
    try:
        match args.command:
            case "init":
                repo.init()
            case "add":
                repo.add(args.files)
            case "commit":
                repo.commit(args.message)
            case _:
                parser.print_help()
        return
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
