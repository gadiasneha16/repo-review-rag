import argparse
import subprocess
from pathlib import Path

from review_rag.reviewer import build_draft_report


def get_diff(repo: Path, base: str, head: str) -> str:
    proc = subprocess.run(
        ["git", "-C", str(repo), "diff", "--unified=3", f"{base}..{head}"],
        capture_output=True,
        text=True,
        check=True,
    )
    return proc.stdout


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect a git diff for V1 review.")
    parser.add_argument("--repo", required=True, type=Path)
    parser.add_argument("--base", default="HEAD~1")
    parser.add_argument("--head", default="HEAD")
    args = parser.parse_args()

    diff = get_diff(args.repo, args.base, args.head)
    print(build_draft_report(args.repo, args.base, args.head, diff))


if __name__ == "__main__":
    main()
