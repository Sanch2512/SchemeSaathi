# Phase 8: Backend API

## 1. What we built in this phase

We placed a small FastAPI layer in front of the existing SchemeSaathi services.
The API accepts either a typed question or an uploaded audio recording.
Text questions go to the grounded RAG generation service.
Audio questions are transcribed first and then follow the same RAG path.
FastAPI loads retrieval resources and the selected speech provider during startup.
Health information shows whether each important resource is ready.
Pydantic checks incoming and outgoing JSON against clear schemas.
Temporary audio is deleted after every request, including failed requests.
All failures are returned as JSON messages instead of stack traces.

## 2. Files created or changed

| File path | What it does | Why it exists |
|---|---|---|
| `backend/app/main.py` | Creates FastAPI, loads resources, enables CORS, and handles errors | Central application entry point |
| `backend/app/routes/api.py` | Defines the three API endpoints | Keeps HTTP details out of service code |
| `backend/app/models/schemas.py` | Defines Pydantic request and response shapes | Validates and documents API data |
| `backend/app/services/retrieval.py` | Prefers the cached embedding model before downloading | Makes startup work offline after setup |
| `backend/app/services/transcription.py` | Exposes the cached Whisper loader to startup | Prevents per-request model loading |
| `backend/requirements.txt` | Lists Pydantic explicitly | We import Pydantic directly |
| `docs/07-speech-to-text.md` | Clarifies startup versus standalone CLI loading | Keeps the previous phase accurate |
| `docs/08-backend-api.md` | Documents this phase | Makes the API explainable and testable |

## 3. The concept behind it

A **REST API** is like a reception desk. A client gives the desk a request at a
known address, such as `POST /api/ask`, and receives a structured response. HTTP
methods describe the action: `GET` reads information and `POST` submits input.
JSON is the shared form that both the frontend and backend understand.

The API layer is separate from the service layer for the same reason a receptionist
does not perform every specialist's job. Routes handle HTTP, uploads, and response
codes. Retrieval, transcription, and generation functions do the actual AI work.
The same services can therefore be used by the API, CLI tools, and evaluation code.

Pydantic acts like a form checker. It confirms that `query` is text, rejects an
empty question, and verifies every response field. This catches bad input at the
boundary instead of allowing confusing errors deep inside the RAG pipeline.

FastAPI's modern `lifespan` hook is its startup event. Code before `yield` runs once
before a worker accepts requests. We load FAISS, MiniLM, and local Whisper there.
Without startup loading, every user could wait for large model files to load and
RAM could be repeatedly wasted. The global service caches add a second safeguard.
With `uvicorn --reload`, resources reload only when the worker restarts, not for
each request.

## 4. Why this approach

We did not put retrieval and LLM prompt code directly inside the routes. That would
duplicate tested Phase 4 and Phase 6 logic and make CLI evaluation harder.

We also did not keep uploaded audio in an `uploads/` folder. A voice recording may
contain sensitive personal details. It is written to an operating-system temporary
file only because Whisper needs a file path, then a `finally` block deletes it even
when transcription or generation fails.

The LLM is a remote provider, so there is no LLM model to load into local RAM.
Startup only validates its configuration. Health reports this separately as
`llm_configured` rather than claiming that Groq, OpenAI, or Gemini was loaded.

## 5. Code walkthrough

The most important function is `lifespan()` in `backend/app/main.py`:

1. `@asynccontextmanager` turns the function into FastAPI's startup/shutdown hook.
2. The function receives the current `app`.
3. It initializes every health flag to `False` and creates an empty error list.
4. `load_index()` loads and caches FAISS, the ID map, schemes, and MiniLM.
5. Successful objects change the index and embedding flags to `True`.
6. A retrieval failure is recorded so `/api/health` remains available for diagnosis.
7. `get_stt_settings()` reads whether Whisper or Sarvam was selected.
8. For Whisper, `load_whisper_model()` places the base model in memory once.
9. For Sarvam, validating the provider and key is enough because its model is remote.
10. `get_llm_settings()` checks that the selected LLM provider is configured.
11. `yield` tells FastAPI that startup is complete and requests may now run.

## 6. How to run and test this phase

From the project root:

```bash
source .venv/bin/activate
python -m pip install -r backend/requirements.txt
uvicorn backend.app.main:app --reload
```

Expected startup lines include the MiniLM and Whisper model names. Visit health:

```text
GET http://127.0.0.1:8000/api/health
```

The normal response has `status: "ok"`, all local readiness flags set to `true`,
`stt_provider: "whisper"`, and an empty `startup_errors` list.

Test a text question:

```bash
curl -X POST http://127.0.0.1:8000/api/ask \
  -H "Content-Type: application/json" \
  -d '{"query":"I am a farmer and need crop insurance"}'
```

Test a voice question, replacing the path with a real recording:

```bash
curl -X POST http://127.0.0.1:8000/api/voice-ask \
  -F "audio=@/absolute/path/to/sample.wav"
```

The first response contains `answer` and `schemes_used`. The second additionally
contains `transcript` and `detected_language`. Tests produced HTTP 200 for health,
text, and real Whisper upload paths. The text test returned a grounded agriculture
insurance answer with official myScheme URLs.

## 7. Interview questions

**Why did you load models during startup?**  
I load expensive shared resources once per worker, so each request only performs
inference or search instead of repeatedly reading models and wasting latency and RAM.

**What does Pydantic do in your API?**  
I use Pydantic to validate request types, reject blank queries, validate responses,
and keep the contract between the frontend and backend explicit.

**Why separate routes from services?**  
I keep HTTP concerns in routes and reusable AI logic in services. This lets my CLI,
evaluation harness, and API call the same tested functions.

**How do you protect uploaded voice data?**  
I use a uniquely named operating-system temporary file and delete it in `finally`,
so cleanup happens on both success and failure. I never store user audio permanently.

**What does the health endpoint prove?**  
It proves the API process is alive and reports whether FAISS, MiniLM, STT, and LLM
configuration were ready at startup. It does not prove that an external provider
will never have a later network outage.

## 8. Problems I hit and how I fixed them

(fill this in as you go)
