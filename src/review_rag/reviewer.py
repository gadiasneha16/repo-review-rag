from review_rag.retriever_adapter import retrieve_with_hybrid
from dataclasses import dataclass
import json
import re
from pathlib import Path

DOC_EXTS = {".md", ".txt", ".rst", ".adoc"}
CODE_EXTS = {".py", ".java", ".js", ".ts", ".rs", ".go"}


@dataclass
class DiffHunk:
    file_path: str
    header: str
    added_lines: list[str]
    removed_lines: list[str]


def parse_hunks(diff_text: str) -> list[DiffHunk]:
    hunks: list[DiffHunk] = []
    current_file = ""
    for line in diff_text.splitlines():
        if line.startswith("+++ b/"):
            current_file = line.removeprefix("+++ b/")
        elif line.startswith("@@ ") and current_file:
            hunks.append(DiffHunk(current_file, line, [], []))
        elif hunks and hunks[-1].file_path == current_file:
            if line.startswith("+") and not line.startswith("+++"):
                hunks[-1].added_lines.append(line[1:])
            elif line.startswith("-") and not line.startswith("---"):
                hunks[-1].removed_lines.append(line[1:])
    return hunks


def extract_terms(hunks: list[DiffHunk]) -> set[str]:
    terms: set[str] = set()
    for h in hunks:
        for text in [h.file_path, *h.added_lines, *h.removed_lines]:
            for tok in re.findall(r"[A-Za-z_][A-Za-z0-9_]{2,}", text):
                terms.add(tok.lower())
    return terms


def retrieve_snippets(repo: Path, terms: set[str], limit: int = 5) -> list[dict]:
    scored: list[tuple[int, str, int, str]] = []
    skip_dirs = {".git", ".venv", "node_modules", "__pycache__", "target", "dist"}
    for path in repo.rglob("*"):
        if not path.is_file() or any(part in skip_dirs for part in path.parts):
            continue
        if path.suffix.lower() not in (CODE_EXTS | DOC_EXTS):
            continue
        try:
            lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
        except OSError:
            continue
        joined = "\n".join(lines).lower()
        score = sum(1 for t in terms if t in joined)
        if score > 0:
            rel = str(path.relative_to(repo)).replace("\\", "/")
            preview = "\n".join(lines[:12])[:400].strip()
            scored.append((score, rel, len(lines), preview))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [
        {
            "citation": f"{rel}:1-{min(total, 12)}",
            "score": score,
            "preview": preview,
        }
        for score, rel, total, preview in scored[:limit]
    ]


def build_draft_report(repo: Path, base: str, head: str, diff_text: str) -> str:
    hunks = parse_hunks(diff_text)
    if not hunks:
        return json.dumps(
            {
                "range": f"{base}..{head}",
                "potential_bugs": [],
                "suggested_tests": [],
                "abstentions": ["Empty diff; no code hunks to review."],
            },
            indent=2,
        )

    terms = extract_terms(hunks)
    query = " ".join(sorted(terms)[:25])
    retrieval_mode, evidence = retrieve_with_hybrid(repo, query, CODE_EXTS | DOC_EXTS, limit=5)
    if not evidence:
        retrieval_mode = "token_fallback"
        evidence = retrieve_snippets(repo, terms)
    code_hunks = [h for h in hunks if Path(h.file_path).suffix.lower() in CODE_EXTS]

    suggested_tests = [
        {"target": h.file_path, "reason": f"Verify behavior around {h.header}"}
        for h in code_hunks[:3]
    ]
    abstentions = [
        "No LLM verifier wired yet; bug claims abstained to prevent false positives."
    ]
    if not code_hunks:
        abstentions.append("Diff contains only docs/non-code files; skipped unit-test generation.")

    payload = {
        "range": f"{base}..{head}",
        "retrieval_mode": retrieval_mode,
        "hunk_count": len(hunks),
        "code_hunk_count": len(code_hunks),
        "retrieved_evidence": evidence,
        "potential_bugs": [],
        "suggested_tests": suggested_tests,
        "abstentions": abstentions,
    }
    return json.dumps(payload, indent=2)
