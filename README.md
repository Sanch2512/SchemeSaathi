# SchemeSaathi

SchemeSaathi is a bilingual voice-and-text RAG assistant for Indian citizens who may qualify for government welfare schemes but do not know what to search for. It accepts everyday English, Hindi, or Hinglish and returns grounded guidance with official myScheme links.

> Educational project only: SchemeSaathi does not decide eligibility. Scheme details can change, so users must verify every answer on the linked official portal.

## Architecture

```text
voice -> MediaRecorder -> Whisper (default) / Sarvam (optional)
                                      |
text ---------------------------------+
                                      v
                     multilingual MiniLM embedding
                                      |
                                      v
                             FAISS top 5 schemes
                                      |
                                      v
                       configurable LLM + strict prompt
                                      |
                                      v
                 grounded answer + evidence + official URLs
```

## Tech stack

| Part | Choice | Why |
|---|---|---|
| Frontend | HTML, CSS, JavaScript | No build step; simple enough to explain line by line |
| API | FastAPI, Pydantic, Uvicorn | Typed validation and a small Python HTTP layer |
| Speech | Whisper `base`; optional Sarvam Saaras v3 | Free offline default plus an India-focused API option |
| Embeddings | Multilingual MiniLM-L12-v2 | Handles English and Indic text within an 8 GB laptop |
| Search | FAISS `IndexFlatIP` | Exact cosine-style search is practical for 3,397 vectors |
| Generation | OpenAI-compatible client | Switches Groq, OpenAI, or Gemini through configuration |
| Data/config | Python CSV/JSON, `python-dotenv` | Familiar packages and secrets outside source code |

## Verified evidence

| Measurement | Result |
|---|---:|
| Raw rows / clean unique schemes | 3,400 / 3,397 |
| MiniLM vectors and official myScheme-form URLs | 3,397 |
| Frozen evaluation queries | 50 |
| Retrieval Top-1 / Top-3 / Top-5 | 38% / 74% / 84% |
| English / Hindi-Hinglish / mixed Top-3 | 85% / 55% / 90% |

Labels use pooled manual relevance judgment: some correct IDs were added after reviewing MiniLM's candidates. Therefore 74% is a benchmark-specific retrieval result, not independent end-to-end answer accuracy. See [`docs/05-evaluation.md`](docs/05-evaluation.md).

## Data provenance

The input is Jainam Gada's [CC0 Kaggle dataset](https://www.kaggle.com/datasets/jainamgada45/indian-government-schemes), a third-party 2025 scrape containing 3,397 unique usable records. It is a subset, **not the full portal and not an official myScheme export**. We credit the uploader and [myScheme](https://www.myscheme.gov.in), operated by Digital India Corporation, MeitY. The Apache-2.0 [gov_myscheme PDFs](https://huggingface.co/datasets/shrijayan/gov_myscheme) remain an unused fallback.

## Setup in exact order

```bash
git clone <your-repository-url>
cd SchemeSaathi
brew install ffmpeg
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r backend/requirements.txt
cp backend/.env.example backend/.env
```

Edit `backend/.env`: keep `LLM_PROVIDER=groq` or choose another provider, then add only that provider's real API key. `.env` is Git-ignored.

Download the Kaggle ZIP manually and place it inside `scratch/kaggle_data/`. This project intentionally does not scrape myScheme because its Terms of Use require permission. Then run:

```bash
python backend/scripts/load_dataset.py
python backend/scripts/clean_schemes.py
python backend/scripts/build_index.py
```

Expected final build evidence: `Vectors indexed: 3397` and `Embedding dimension: 384`.

## Run

Backend terminal:

```bash
source .venv/bin/activate
uvicorn backend.app.main:app --reload
```

Frontend terminal:

```bash
python3 -m http.server 5500 --directory frontend
```

Open `http://127.0.0.1:5500`, allow microphone permission, and do not use `file://`.

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/health` | Reports index, model, STT, and LLM readiness |
| POST | `/api/ask` | Answers a JSON text query |
| POST | `/api/voice-ask` | Transcribes an upload and answers the transcript |

Reproduce evaluation:

```bash
python backend/eval/run_eval.py
```

Expected: Top-1 `38%`, Top-3 `74%`, and Top-5 `84%`.

## Limitations and future work

- Hindi/Hinglish Top-3 retrieval is 55%, versus 85% for English.
- The CC0 dataset has 3,397 usable records, not every current myScheme entry.
- State/ministry columns are incomplete, so there is no state or ministry filter.
- Eligibility is matched from text, not executed by a formal rules engine.
- Whisper can take seconds on slower CPUs and struggles with noise, accents, and code-mixing.
- Third-party data may be stale; official links remain mandatory.
- Prompt grounding reduces hallucination risk but cannot recover a scheme retrieval missed.
- Future work: reliable state metadata, BM25/vector hybrid search, reranking, and rule-based eligibility checks.

## Screenshots

- `[Add screenshot: bilingual home screen]`
- `[Add screenshot: recording and loading state]`
- `[Add screenshot: grounded answer and scheme cards]`
- `[Add screenshot: evaluation summary]`

## Documentation

Start with [`docs/README.md`](docs/README.md) for the phase-by-phase guide, verified resume claims, negative experiments, and interview preparation.
