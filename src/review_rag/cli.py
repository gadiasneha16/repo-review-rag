import argparse
import json
import subprocess
from pathlib import Path

from review_rag.reviewer import build_draft_report

REQUIRED_KEYS = {
    "range",
    "retrieval_mode",
    "potential_bugs",
    "suggested_tests",
    "abstentions",
}


def get_diff(repo: Path, base: str, head: str) -> str:
    proc = subprocess.run(
        ["git", "-C", str(repo), "diff", "--unified=3", f"{base}..{head}"],
        capture_output=True,
        text=True,
        check=True,
    )
    return proc.stdout


def get_head_sha(repo: Path, head: str) -> str:
    proc = subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "--short", head],
        capture_output=True,
        text=True,
        check=True,
    )
    return proc.stdout.strip()


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect a git diff for V1 review.")
    parser.add_argument("--repo", required=True, type=Path)
    parser.add_argument("--base", default="HEAD~1")
    parser.add_argument("--head", default="HEAD")
    parser.add_argument("--json-out", type=Path, default=None)
    args = parser.parse_args()

    diff = get_diff(args.repo, args.base, args.head)
    raw = build_draft_report(args.repo, args.base, args.head, diff)
    payload = json.loads(raw)

    missing = REQUIRED_KEYS - set(payload.keys())
    if missing:
        raise ValueError(f"Report missing required keys: {sorted(missing)}")

    out_path = args.json_out
    if out_path is None:
        sha = get_head_sha(args.repo, args.head)
        out_path = Path("runs") / f"{sha}.json"

    out_path.parent.mkdir(parents=True, exist_ok=True)
    formatted = json.dumps(payload, indent=2)
    out_path.write_text(formatted + "\n", encoding="utf-8")
    print(formatted)


if __name__ == "__main__":
    main()
