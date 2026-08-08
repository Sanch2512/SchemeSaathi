# SchemeSaathi documentation index

Read these documents in order. Each phase explains what changed, the underlying
concept, exact commands, expected output, trade-offs, and interview questions.

| Order | Document | Main topic |
|---:|---|---|
| 00 | [Project overview](00-project-overview.md) | Problem, users, architecture, and folder boundaries |
| 01 | [Data collection](01-data-collection.md) | Terms of Use, third-party CC0 data, and raw CSV |
| 02 | [Data cleaning](02-data-cleaning.md) | Structured fields, deduplication, and `search_text` |
| 03 | [Embeddings and FAISS](03-embeddings-and-faiss.md) | Multilingual vectors, normalization, and indexing |
| 04 | [Retrieval](04-retrieval.md) | Semantic search service, scores, and nonsense queries |
| 05 | [Evaluation](05-evaluation.md) | Frozen queries, pooled labels, Top-K results, and bias |
| 05A | [Model comparison](05-step-2-model-comparison.md) | MiniLM versus E5-base and IndicSBERT |
| 06 | [RAG generation](06-rag-generation.md) | Grounding, refusal, official URLs, and state conflicts |
| 07 | [Speech to text](07-speech-to-text.md) | Whisper default and optional Sarvam Saaras v3 |
| 08 | [Backend API](08-backend-api.md) | FastAPI startup, Pydantic, CORS, and temporary audio |
| 09 | [Frontend](09-frontend.md) | MediaRecorder, loading states, DOM rendering, and access |
| 10 | [Project completion](10-project-completion.md) | Final evidence, weakest part, and safe wording |
| 10A | [Resume claim verification](10-resume-claims-verification.md) | Claim-by-claim proof and corrections |
| 11 | [Interview preparation](11-interview-prep.md) | Fifteen likely questions with first-person answers |

The most important evidence files are:

- [`../backend/data/processed/schemes.json`](../backend/data/processed/schemes.json)
- [`../backend/index/id_map.json`](../backend/index/id_map.json)
- [`../backend/eval/test_queries.json`](../backend/eval/test_queries.json)
- [`../backend/eval/results/eval_report.md`](../backend/eval/results/eval_report.md)

Start the application with the root [`README.md`](../README.md).
