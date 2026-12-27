# Repo Review RAG (WIP)

Local-first PR diff bug-finder and targeted unit-test generator using hybrid retrieval (BM25 + cosine/RRF), citations, and an abstention gate.

## Scope (V1)
- Kept: Potential bug detection on diffs + targeted unit tests.
- Cut for V1: Generic code quality, full doc generation, function explainers, and unprofiled perf advice.

## Quick Run
python -m venv .venv
source .venv/Scripts/activate
pip install -r requirements.txt
PYTHONPATH=src python -m review_rag.cli --repo ~/kv-db-engine --base HEAD~1 --head HEAD
