import argparse
import subprocess
from pathlib import Path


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
    changed_files = [
        line.removeprefix("+++ b/")
        for line in diff.splitlines()
        if line.startswith("+++ b/")
    ]
    print(f"Repo: {args.repo}")
    print(f"Range: {args.base}..{args.head}")
    print(f"Changed files ({len(changed_files)}):")
    for f in changed_files:
        print(f"  - {f}")
    print("Abstention gate: no LLM/RAG index wired yet; refusing bug claims.")


if __name__ == "__main__":
    main()
