# Stack: Local-First RAG & Vector Retrieval (`rag-local`)

Zero-cloud-lock-in retrieval stack using **FastEmbed** (local ONNX embeddings), **FAISS** (in-memory vector index), **Qdrant** (local embedded/Docker hybrid search), and **DuckDB** (metadata filtering & evaluation logs).

## Install
```bash
pip install -e ".[rag]"
```

## Architecture & Evaluation Invariants
1. **Symmetric baselines (`EG-10`):** Always benchmark semantic/hybrid retrieval against a plain BM25/keyword baseline over the exact same corpus and query set before adopting embeddings.
2. **Versioned snapshots:** Store chunking parameters, embedding model ID, and index build timestamp alongside the index.
3. **Provenance tagging (`EG-9`):** Every retrieved chunk carries `{source_path, section, score, indexed_at}`; never fall back silently to empty context on an index error.
4. **Metrics reported with `N` (`EG-13`):** Report `Hit@k` and `MRR` with explicit query count `N` and corpus size.
