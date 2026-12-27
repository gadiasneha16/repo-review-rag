# Repo Review RAG (WIP)

Local-first PR/commit diff review prototype focused on grounded evidence, targeted unit-test suggestions, and explicit abstention instead of unverified bug claims.

> **Status:** Experimental `WIP` sandbox (intentionally unpinned on GitHub so core placement repositories stay separate).

## What It Does (V1.1)
- **Git diff ingestion:** Extracts file paths, hunk headers (`@@ ... @@`), and added/removed lines via `git diff`.
- **Hybrid retrieval integration:** Reuses `HybridRetriever` (BM25 + RRF) from `~/rag-from-scratch` with chunk-to-file citation mapping and a token-overlap fallback.
- **Scope-aware test hints:** Suggests targeted test checks for code hunks while skipping docs-only diffs.
- **Citation & abstention guardrails:** `verifier.py` filters out bug claims whose citations do not match retrieved evidence; reports validate required keys and save artifacts under `runs/<sha>.json`.

## Intentionally Out of Scope for V1.1
- Generic "code quality" / style grading
- Full repository documentation generation
- Standalone function explainers
- Unprofiled performance/micro-optimization advice

## Project Structure
```text
repo-review-rag/
├── src/review_rag/
│   ├── cli.py                # Diff runner, schema check, runs/<sha>.json writer
│   ├── reviewer.py           # Hunk parser, term extraction, draft report builder
│   ├── retriever_adapter.py  # Adapter for rag-from-scratch HybridRetriever
│   └── verifier.py           # Citation-grounded bug filtering & abstentions
├── tests/
│   └── test_reviewer.py      # Hunk parsing, docs-skipping, and verifier tests
└── runs/                     # Saved JSON review artifacts (ignored or local runs)
cd ~/repo-review-rag
python -m venv .venv
source .venv/Scripts/activate
pip install -r requirements.txt pytest

PYTHONPATH=src python -m review_rag.cli --repo ~/kv-db-engine --base HEAD~3 --head HEAD
PYTHONPATH=src pytest -q
Output Contract
Each run emits JSON containing:

range, retrieval_mode, hunk_count, code_hunk_count

retrieved_evidence (rank, citation, score, preview)

potential_bugs (empty until an LLM/rule verifier is wired into reviewer.py)

suggested_tests

abstentions
Next Milestones
Wire filter_grounded_bugs directly inside build_draft_report() when verifier candidates are added.

Add a small multi-commit evaluation fixture (kv-db-engine / local repos) to track abstention and citation accuracy.
