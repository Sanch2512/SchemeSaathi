# Phase 10: Project completion and interview preparation

## 1. What we built in this phase

We converted the README from an early skeleton into a reproducible project guide.
Every headline number was checked against the current data, index, or evaluation file.
We separated measured claims from design claims so the resume does not overpromise.
The final RAG prompt now treats a stated state as an eligibility constraint.
A live Rajasthan test warned about Bihar and refused false Rajasthan applicability.
The known Hindi/Hinglish retrieval weakness remains frozen and documented.
We recorded negative model and search-text experiments instead of hiding them.
This file provides safe resume wording, the weakest-part explanation, and interview answers.

## 2. Files created or changed

| File path | What it does | Why it exists |
|---|---|---|
| `README.md` | Gives architecture, setup, results, provenance, and limitations | Makes the repository understandable from its first page |
| `backend/app/services/generation.py` | Adds strict state-conflict grounding rules | Prevents misleading cross-state eligibility language |
| `docs/05-evaluation.md` | Records the Rajasthan retrieval miss | Preserves an honest concrete limitation |
| `docs/06-rag-generation.md` | Records the state-aware refusal result | Shows grounding reducing harm after a retrieval miss |
| `docs/10-project-completion.md` | Verifies claims and prepares interview explanations | Prevents unsupported resume statements |

## 3. The concept behind it

Evidence-backed project reporting is like showing working in an exam. A polished
answer is not enough: counts should come from data, accuracy from a frozen test, and
limitations from failed examples. This makes a resume claim reproducible rather than
marketing language.

| Claim | Evidence | Safe wording |
|---|---|---|
| 3,397 schemes | Processed JSON and FAISS ID map both contain 3,397 unique IDs | “Indexed 3,397 scheme records” |
| 74% Top-3 / 84% Top-5 | 37/50 and 42/50 in the saved evaluation report | “Measured on 50 pooled, manually reviewed queries” |
| Hindi support | Whisper voice flow works; Hindi/Hinglish Top-3 is 55% | “Supports Hindi/Hinglish input,” not “highly accurate Hindi” |
| Reduced hallucinations | Context-only prompt, refusal, exact URLs, and state warnings | “Added controls to reduce hallucination risk,” not “eliminated hallucinations” |
| Full-stack RAG | Browser, three API routes, retrieval, LLM, and voice passed integration tests | “Built an end-to-end voice/text RAG assistant” |
| Official information | Every record has a myScheme-form URL; dataset is third-party | “Links users to myScheme,” not “uses an official government export” |

Suggested resume wording:

> Built SchemeSaathi, a Hindi/English voice-and-text RAG assistant over 3,397 Indian
> government-scheme records using Whisper, multilingual MiniLM, FAISS, FastAPI, and
> a configurable LLM, with grounded refusals and official verification links.

> Measured 74% Top-3 and 84% Top-5 retrieval on 50 pooled, manually reviewed queries;
> documented a 55% Hindi/Hinglish Top-3 weakness and rejected regressions rather than
> tuning the benchmark.

## 4. Why this approach

We did not present 74% as end-to-end answer accuracy. It measures exact-ID retrieval,
and pooled labels bias the benchmark toward MiniLM's candidates. We also did not claim
zero hallucinations because prompts reduce risk but cannot guarantee model behaviour.

We stopped retrieval tuning after controlled tests. The accepted MiniLM baseline was
74% Top-3. Short search text fell to 36%, E5-base to 30%, and IndicSBERT to 28%.
BGE-M3 was not tested because its RAM needs conflict with running Whisper on an 8 GB
laptop. Keeping a shippable measured baseline was better than selecting a large model
on reputation.

### Honest weakest part

Hindi/Hinglish retrieval is the weakest component: 55% Top-3 versus 85% for English.
The mixed Rajasthan crop-loss query missed PMFBY and state crop relief, retrieving
different-state schemes instead. The LLM cannot recover evidence it never receives.
The safety layer can only refuse and warn. Future work would add reliable state
metadata, hybrid BM25/vector retrieval, and a measured reranker without changing the
frozen benchmark.

## 5. Code walkthrough

The central function is `answer_query()` in `generation.py`:

1. It rejects an empty question.
2. It retrieves five schemes because measured Top-5 is higher than Top-3.
3. It loads the selected LLM provider without exposing the API key.
4. It builds context from only retrieved names, descriptions, eligibility, and URLs.
5. The system prompt prohibits invented schemes, amounts, rules, and websites.
6. It requires the answer language and script to follow the question.
7. It treats a stated state as a constraint and requires different-state warnings.
8. The OpenAI-compatible client sends the same message shape to the chosen provider.
9. Provider errors become clear application errors instead of raw tracebacks.
10. It returns the answer plus all five auditable scheme IDs, URLs, and scores.

## 6. How to run and test this phase

From the project root:

```bash
source .venv/bin/activate
python backend/scripts/build_index.py
python backend/eval/run_eval.py
```

Expected evidence is 3,397 vectors with dimension 384, followed by 38% Top-1, 74%
Top-3, and 84% Top-5.

Run the application in two terminals:

```bash
uvicorn backend.app.main:app --reload
python3 -m http.server 5500 --directory frontend
```

Open `http://127.0.0.1:5500`. Health should report the index, embedding model, STT
provider, and LLM configuration as ready. Test text, microphone permission, loading,
transcript, refusal, official links, and a query containing a conflicting state.

## 7. Interview questions

**Explain SchemeSaathi end to end.**  
I capture voice or text, transcribe voice, embed the query, retrieve five FAISS
records, ask an LLM to answer only from them, and return evidence with official URLs.

**What is your strongest engineering decision?**  
I evaluated retrieval separately and kept negative results. That let me choose a
model from measured accuracy and laptop RAM constraints instead of model popularity.

**What is the weakest part?**  
Hindi/Hinglish retrieval is 55% Top-3. A Rajasthan crop query missed the right
evidence, so I disclose that failure and make generation refuse cross-state claims.

**How did you reduce hallucination risk?**  
I limit context to five records, prohibit outside facts, require exact URLs, use
conditional eligibility language, detect state conflicts, and require refusal.

**What would you improve next?**  
I would add trustworthy state metadata first, then benchmark BM25 hybrid retrieval
and reranking on the unchanged test set, reporting both latency and before/after scores.

## 8. Problems I hit and how I fixed them

(fill this in as you go)
