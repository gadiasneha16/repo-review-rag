from __future__ import annotations

import sys
from pathlib import Path


def load_rag_src() -> Path:
    rag_src = Path.home() / "rag-from-scratch" / "src"
    if rag_src.exists() and str(rag_src) not in sys.path:
        sys.path.insert(0, str(rag_src))
    return rag_src


def hybrid_available() -> bool:
    rag_src = load_rag_src()
    return (rag_src / "retrieve" / "hybrid.py").exists()
