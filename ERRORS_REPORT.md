(The file `c:\Users\mzhim\OneDrive\Desktop\ChatBot\ERRORS_REPORT.md` exists, but is empty)
# Errors Report — Prioritized Fixes

Generated: 2026-05-23

This document lists the most important issues discovered in the repository, ordered by priority (High → Medium → Low). Each item includes: description, affected files, impact, and recommended fix.

---

## High Priority (Blockers)

1) Retrieval API misuse — incorrect retriever calls
- Affected: `src/rag_backend.py`, `src/search.py`
- Description: Code calls `retriever.invoke(query)` (and similar). Standard LangChain retrievers expose methods such as `get_relevant_documents(query)` or `retrieve(query)`, not `.invoke()`.
- Impact: Document retrieval will fail or return unexpected types, breaking the RAG flow and causing empty or erroneous LLM responses.
- Recommended fix: Replace `.invoke(query)` with the appropriate retriever method (e.g., `retriever.get_relevant_documents(query)` or `retriever.invoke(query)`) and normalize the returned objects to LangChain `Document` instances.

2) FAISS query/vector dtype and shape errors
- Affected: `src/vectorstore.py`, `src/search.py`, `src/ingest.py`
- Description: Index search requires query vectors shaped `(1, dim)` and dtype `float32`. Code sometimes passes 1-D arrays or wrong dtypes.
- Impact: Runtime exceptions from FAISS when querying, preventing search results.
- Recommended fix: Ensure embeddings are `np.asarray(..., dtype='float32').reshape(1, -1)` before calling `index.search()` or vectorstore search wrappers.

3) Prompt context passed as Python list (not joined string)
- Affected: `src/rag_backend.py`
- Description: `context = context_chunks[:3]` then injected into LLM prompt — this inserts the list representation (e.g., `['...','...']`) rather than a readable string.
- Impact: Poor prompts and degraded LLM outputs; possible hallucinations.
- Recommended fix: Join the selected chunks into a single string: `context = "\n\n".join(context_chunks[:3])` and truncate if too long.

4) Missing / unchecked environment variables and hard-coded empty keys
- Affected: `src/ingest.py`, `src/rag_backend.py`, `src/search.py`, `debug_hf.py`
- Description: API keys (HF_TOKEN, NOMIC_API_KEY, GROQ key) are read but not validated; `groq_api_key` is set to an empty string.
- Impact: Clients fail with unclear errors; silent fallbacks may hide configuration issues.
- Recommended fix: Validate required env vars at startup and raise or return clear errors. Do not hardcode empty keys.

5) Ingest `DATA_PATH` uses brittle relative path
- Affected: `src/ingest.py`
- Description: `DATA_PATH = "../data"` assumes caller's CWD. If run from project root, it points to wrong folder.
- Impact: No documents loaded; index not created.
- Recommended fix: Resolve paths relative to the script or project root, e.g. `BASE_DIR = Path(__file__).resolve().parent.parent` then `DATA_PATH = BASE_DIR / 'data'`.

---

## Medium Priority (Breaks / Misuses)

6) Inconsistent FAISS index paths across modules
- Affected: `src/rag_backend.py`, `src/ingest.py`, `src/vectorstore.py`, top-level `faiss_index/` folder
- Description: Modules use different relative paths and folder names (`faiss_index`, `faiss_store`, etc.).
- Impact: Index saved by one module may not be found by another.
- Recommended fix: Centralize `FAISS_INDEX_PATH` as an absolute path shared by modules (or a small config module).

7) LLM / client response parsing assumptions
- Affected: `src/rag_backend.py`, `debug_hf.py`, `src/search.py`, `src/evaluate.py`
- Description: Code assumes provider response shapes like `.choices[0].message.content` or `.content` without normalization.
- Impact: AttributeError or incorrect extraction depending on provider and client version.
- Recommended fix: Add adapter/normalizer functions that inspect the response and extract text safely with fallbacks; log the full response when errors occur.

8) Streamlit API parameter misuse (`st.button` width parameter)
- Affected: `app.py`
- Description: Calls such as `st.button("Home", width="stretch")` may not be supported by the Streamlit version in use.
- Impact: UI may crash on load with TypeError.
- Recommended fix: Use supported parameters or upgrade Streamlit and adapt calls (e.g., `st.button("Label", use_container_width=True)` where applicable).

9) Mixed/document loader imports across modules
- Affected: `src/ingest.py`, `src/data_loader.py`
- Description: Multiple import styles from `langchain_community` and different loader modules may not match installed package versions.
- Impact: ImportError during startup.
- Recommended fix: Consolidate loader usage and pin package versions in `requirements.txt`.

---

## Low Priority (Style / Minor bugs)

10) Example `__main__` blocks use relative imports that may fail
- Affected: `src/vectorstore.py`, `src/embedding.py`
- Fix: Use package-style imports or document how to run examples (set PYTHONPATH or run via `python -m src.embedding`).

11) `auth.init_db()` executes on import and may race with concurrent runs
- Affected: `auth.py`
- Fix: Consider exposing an explicit `init_db()` call or guard to avoid side effects during import-time tests.

12) Extra commented debug code and prints
- Affected: multiple files
- Fix: Clean up or move to proper logging with levels.

---

## Recommended Immediate Work Order
1. Fix retriever `.invoke()` calls (High, blocks RAG functionality).
2. Ensure FAISS query vectors are correct dtype/shape (High).
3. Join and sanitize prompt context (High).
4. Add env var checks and avoid empty hard-coded keys (High).
5. Standardize FAISS index and data paths (Medium).
6. Add response normalization for LLM clients (Medium).

---

If you want, I can start applying the first fix (retriever call replacements) now and run quick syntax checks. Reply with "start" to proceed.
