# Project: UPAO RAG-based Search System

## Architecture
- Offline RAG (Retrieval-Augmented Generation) system.
- Documents source: `../documentos UPAO` (relative to working directory `Proyecto_RAG_UPAO`).
- PDF Parser: extracts text from 19 PDFs.
- Embeddings / Vector Store: local search using simple TF-IDF / BM25 or lightweight offline embedding models.
- LLM generator: local offline simulation / rule-based context synthesis.
- Interface: CLI / GUI to query.
- Documentation: `Documentacion/informe_tecnico.md`.

## Milestones
| # | Name | Scope | Dependencies | Status |
|---|------|-------|-------------|--------|
| 1 | M1: Environment & Exploration | Explore system environment (python, pip libraries, PDF parsing libraries) | None | DONE |
| 2 | M2: E2E Test Suite | Design and implement E2E testing framework, test cases, and verification script | M1 | DONE |
| 3 | M3: RAG Core (Index) | PDF extraction and document index/vector store creation | M1 | DONE |
| 4 | M4: RAG Query & LLM | Retrieve chunks and generate response with citations | M3, M2 | DONE |
| 5 | M5: CLI/GUI Interface | Command Line or Graphical Interface to input queries and display answers | M4 | DONE |
| 6 | M6: Tech Report & Audit | Complete documentation in `Documentacion/informe_tecnico.md` and pass forensic audit | M5 | DONE |

## Code Layout
- `Proyecto_RAG_UPAO/Proyecto/`: Python source code files.
- `Proyecto_RAG_UPAO/Documentacion/`: `informe_tecnico.md` and user guide.
- `Proyecto_RAG_UPAO/tests/`: Test scripts.
