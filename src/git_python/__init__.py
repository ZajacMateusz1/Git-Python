import argparse
import sys

from git_python.repository import Repository


def main() -> None:
    parser = argparse.ArgumentParser(description="Git-Python")
    subparsers = parser.add_subparsers(dest="command")

    init_parser = subparsers.add_parser("init", help="Initialize a new Git repository")

    args = parser.parse_args()

    try:
        match args.command:
            case "init":
                repo = Repository()
                if not repo.init():
                    print("Repository already exists.")
            case _:
                parser.print_help()
        return
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
