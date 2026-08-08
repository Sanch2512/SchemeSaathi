# Resume claims verification

No current resume bullets were supplied, so this audits the strongest likely claims
and the common inflated versions to avoid.

| Resume claim | Where it is proven in this repo | Exact number/file |
|---|---|---|
| ✅ Built an end-to-end voice/text RAG assistant | Frontend recording in [`script.js`](../frontend/script.js); API in [`main.py`](../backend/app/main.py); RAG in [`generation.py`](../backend/app/services/generation.py) | Three API routes; browser flow tested end to end |
| ✅ Indexed 3,397 government-scheme records | Clean data and row map: [`schemes.json`](../backend/data/processed/schemes.json), [`id_map.json`](../backend/index/id_map.json) | 3,397 unique records and 3,397 mapped vectors |
| ✅ Measured 74% Top-3 and 84% Top-5 retrieval | Evaluator and saved report: [`run_eval.py`](../backend/eval/run_eval.py), [`eval_report.md`](../backend/eval/results/eval_report.md) | 37/50 Top-3; 42/50 Top-5; MiniLM |
| ✅ Evaluated realistic multilingual queries | Frozen inputs: [`test_queries.json`](../backend/eval/test_queries.json) | 50 queries: English, Hindi/Hinglish, and mixed |
| ✅ Supports Hindi/Hinglish voice and answers | Whisper/Sarvam service and same-language prompt: [`transcription.py`](../backend/app/services/transcription.py), [`generation.py`](../backend/app/services/generation.py) | Functional support; Hindi/Hinglish retrieval Top-3 is only 55% |
| ✅ Compared three embedding models | [`05-step-2-model-comparison.md`](05-step-2-model-comparison.md) | MiniLM 74%, E5-base 30%, IndicSBERT 28% Top-3 |
| ✅ Added controls to reduce hallucination risk | Context-only rules, refusals, exact URLs, and state warnings in [`generation.py`](../backend/app/services/generation.py) | Mars refusal and Rajasthan state-conflict tests in [`06-rag-generation.md`](06-rag-generation.md) |
| ⚠️ “Hand-labelled benchmark” | Label audit and limitations in [`05-evaluation.md`](05-evaluation.md) | Say “pooled, manually reviewed labels”; candidates were not judged blindly |
| ⚠️ “Sarvam improves Hindi accuracy” | Provider exists in [`sarvam_transcription.py`](../backend/app/services/sarvam_transcription.py) | Not measured head to head; say “optional India-focused provider” |
| ❌ “Eliminated hallucinations” | No hallucination-rate benchmark exists | Change to “added grounding controls to reduce hallucination risk” |
| ❌ “Official government dataset” or “full myScheme portal” | Provenance in root [`README.md`](../README.md) and [`01-data-collection.md`](01-data-collection.md) | Third-party CC0 2025 scrape; 3,397-record subset |
| ❌ “State/ministry eligibility filtering” | Missing fields documented in [`01-data-collection.md`](01-data-collection.md) | No filters; only prompt-level state-conflict warnings |
| ❌ “Production-ready at scale” | FAISS is exact and API work is synchronous | No load test, queue, persistent upload store, or multi-worker memory study |
| ❌ “Public GitHub project” today | Local Git has no remote and no commit history | Publish and verify a repository URL before adding it to the resume |

## Safe resume bullets

> Built SchemeSaathi, a Hindi/English voice-and-text RAG assistant over 3,397
> government-scheme records using Whisper, multilingual MiniLM, FAISS, FastAPI, and
> a configurable LLM, with grounded refusals and official verification links.

> Measured 74% Top-3 and 84% Top-5 retrieval on 50 pooled, manually reviewed queries;
> documented a 55% Hindi/Hinglish weakness and rejected model/text regressions.

## What to change if your resume currently overclaims

- Replace “90% accurate” with the exact Top-K result and benchmark description.
- Replace “official government data” with “third-party CC0 dataset sourced from myScheme.”
- Replace “prevents hallucinations” with “reduces hallucination risk through grounding.”
- Replace “state eligibility engine” with “state-conflict warning in the generation layer.”
- Do not link GitHub until the repository is committed, secrets checked, and pushed.
