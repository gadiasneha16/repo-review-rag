from __future__ import annotations

import re
import sys
from pathlib import Path


def load_rag_src() -> Path:
    rag_root = Path.home() / "rag-from-scratch"
    rag_src = rag_root / "src"
    for entry in (rag_src, rag_root):
        if entry.exists() and str(entry) not in sys.path:
            sys.path.insert(0, str(entry))
    return rag_src


def _iter_repo_chunks(repo: Path, exts: set[str], chunk_text_fn) -> list[tuple[str, str]]:
    skip_dirs = {".git", ".venv", "node_modules", "__pycache__", "target", "dist", "build"}
    chunks: list[tuple[str, str]] = []
    for path in repo.rglob("*"):
        if not path.is_file() or any(part in skip_dirs for part in path.parts):
            continue
        if path.suffix.lower() not in exts:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        rel = str(path.relative_to(repo)).replace("\\", "/")
        try:
            parts = chunk_text_fn(text, rel, 600, 80)
            for item in parts:
                content = getattr(item, "text", None) or getattr(item, "content", None) or str(item)
                if content.strip():
                    chunks.append((rel, content))
        except Exception:
            if text.strip():
                chunks.append((rel, text[:600]))
    return chunks


def retrieve_with_hybrid(repo: Path, query: str, exts: set[str], limit: int = 5) -> tuple[str, list[dict]]:
    rag_src = load_rag_src()
    if not (rag_src / "retrieve" / "hybrid.py").exists():
        return "missing_rag_repo", []

    try:
        from ingest.chunker import chunk_text
        from retrieve.hybrid import HybridRetriever
    except Exception:
        return "import_error", []

    corpus = _iter_repo_chunks(repo, exts, chunk_text)
    if not corpus:
        return "empty_corpus", []

    docs = [content for _, content in corpus]
    retriever = HybridRetriever(docs)
    hits = retriever.retrieve(query, top_k=limit)

    results: list[dict] = []
    for rank, hit in enumerate(hits[:limit], start=1):
        if isinstance(hit, dict):
            text = hit.get("text") or hit.get("content") or str(hit)
            score = hit.get("score")
            source = hit.get("source")
        elif isinstance(hit, (tuple, list)):
            text = str(hit[0]) if hit else ""
            score = hit[1] if len(hit) > 1 and isinstance(hit[1], (int, float)) else None
            source = None
        else:
            text = getattr(hit, "text", None) or getattr(hit, "content", None) or str(hit)
            score = getattr(hit, "score", None)
            source = getattr(hit, "source", None)

        matched_path = str(source) if source else "repo"
        if not source:
            probe = str(text)[:80]
            for rel, doc_text in corpus:
                if probe and probe in doc_text:
                    matched_path = rel
                    break

        results.append({
            "rank": rank,
            "citation": f"{matched_path}:chunk-{rank}",
            "score": round(float(score), 4) if isinstance(score, (int, float)) else None,
            "preview": re.sub(r"\s+", " ", str(text))[:300].strip(),
        })

    if not results:
        return "no_hybrid_hits", []
    return "hybrid_rrf", results
