# Phase 5 Step 2: Embedding model A/B comparison

## 1. What we built in this phase

We compared MiniLM, multilingual-E5-base, and IndicSBERT on the same 50 frozen queries.
All three used the restored long `search_text`, L2 normalization, FAISS `IndexFlatIP`, and `top_k=5`.
E5 scheme texts used `passage:` and user questions used `query:`, as required by that model.
IndicSBERT and MiniLM used their input text without prefixes.
Each candidate received a separate FAISS file, so neither replaced the working MiniLM index.
We recorded accuracy by language, index-build time, and warmed average query latency.
Both candidates scored below MiniLM, so MiniLM remains the active default until a later decision.

## 2. Files created or changed

| File path | What it does | Why it exists |
|---|---|---|
| `backend/app/services/embedding_settings.py` | Selects a model and applies E5 prefixes | Keeps the A/B interface correct and explicit |
| `backend/scripts/build_index.py` | Builds the selected model's index | Reuses one controlled indexing path |
| `backend/app/services/retrieval.py` | Loads and queries the matching model/index | Prevents model/index mismatches |
| `backend/eval/measure_latency.py` | Times 150 searches after warm-up | Makes CPU latency measurements comparable |
| `backend/index/experiments/e5_schemes.faiss` | Stores E5 vectors | Preserves the losing candidate experiment |
| `backend/index/experiments/indic_schemes.faiss` | Stores IndicSBERT vectors | Preserves the losing candidate experiment |
| `backend/eval/results/e5_results.json` | Stores every E5 prediction | Keeps auditable evidence |
| `backend/eval/results/indic_results.json` | Stores every IndicSBERT prediction | Keeps auditable evidence |

## 3. The concept behind it

A controlled A/B test is like trying different engines in the same car on the same road. If the tyres, route, and driver also change, we cannot credit the engine for the result. Here the model was the accuracy variable; text, labels, normalization, FAISS search, and `top_k` stayed fixed.

E5 is trained for asymmetric retrieval: a short question searches a longer passage. Its `query:` and `passage:` prefixes tell the model which role each text has. Omitting them would test the model incorrectly. IndicSBERT is trained for symmetric sentence similarity, so both sides use plain text without role prefixes.

Every model creates its own vector coordinate system. Therefore, a query embedded by E5 cannot search a MiniLM or IndicSBERT index. The selected query model and saved index must always match.

## 4. Why this approach

The consolidated measured results are below. Each language cell is `Top-1 / Top-3 / Top-5`.

| Model | Overall | English | Hindi/Hinglish | Mixed/vague | Build time | Avg query |
|---|---:|---:|---:|---:|---:|---:|
| MiniLM | 38% / **74%** / 84% | 55% / 85% / 90% | 15% / **55%** / 70% | 50% / 90% / 100% | 15.99 s | **6.82 ms** |
| E5-base | 22% / **30%** / 34% | 35% / 45% / 55% | 15% / **20%** / 20% | 10% / 20% / 20% | 151.77 s | 23.27 ms |
| IndicSBERT | 14% / **28%** / 32% | 5% / 25% / 30% | 15% / **20%** / 20% | 30% / 50% / 60% | 183.46 s | 19.65 ms |

MiniLM won the deciding Hindi Top-3 row by 35 percentage points. E5 was 3.41 times slower per query than MiniLM; IndicSBERT was 2.88 times slower. Indic language training alone did not make IndicSBERT a better long-passage retriever.

E5 fixed genuine miss 6 at Top-3. It did not fix 4, 21, 22, 26, 29, 39, or 40. IndicSBERT fixed none of the eight genuine misses.

Both candidates removed `asekkmbmtsny` and `cvsaakbamrsanklsay` from the top five for queries 21, 22, 33, and 35. However, all four queries still missed at Top-3 under both candidates. The named noise disappeared, but other wrong schemes replaced it.

MiniLM used batch 32 for its one-time index build. Both larger candidates used batch 8; E5 at batch 32 crashed before writing an index on this 8 GB Mac. Batch size changes throughput, not the model's retrieval objective or the query results. E5 and Indic used the same safe batch for their build-time comparison.

We did not test BGE-M3. It remains the long-context fallback, but changing to it before reviewing these cheap candidates would add much more CPU and memory cost. We also did not change labels after seeing these results.

The benchmark has a known pooled-label bias toward MiniLM because some correct IDs were added after inspecting MiniLM's top five. A different model may retrieve another correct but unlabelled scheme and receive a strict-ID miss. Therefore, these results are honest for the frozen benchmark but not an independent universal ranking of the models.

## 5. Code walkthrough

The key function is `prepare_query()` in `embedding_settings.py`:

1. It receives the citizen's original query and the selected model key.
2. It checks whether the model key is `e5`.
3. For E5, it returns the text with the required `query:` prefix.
4. For MiniLM or IndicSBERT, it returns the original query unchanged.

`prepare_passages()` applies the matching `passage:` prefix only while building E5's scheme index. Keeping these two small functions together makes the asymmetric E5 contract easy to explain and prevents an invalid comparison.

## 6. How to run and test this phase

From the project root:

```bash
source .venv/bin/activate

SCHEMESAATHI_MODEL=e5 python backend/scripts/build_index.py
SCHEMESAATHI_MODEL=e5 SCHEMESAATHI_RESULT_NAME=e5 python backend/eval/run_eval.py
SCHEMESAATHI_MODEL=e5 python backend/eval/measure_latency.py

SCHEMESAATHI_MODEL=indic python backend/scripts/build_index.py
SCHEMESAATHI_MODEL=indic SCHEMESAATHI_RESULT_NAME=indic python backend/eval/run_eval.py
SCHEMESAATHI_MODEL=indic python backend/eval/measure_latency.py
```

The first use needs internet to download model weights. Later runs can add `HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1`. Expected candidate summaries are E5 `11/15/17` and IndicSBERT `7/14/16` for Top-1/3/5.

Running without `SCHEMESAATHI_MODEL` must still produce MiniLM `19/37/42`. The frozen query file SHA-256 is `d7aea2c74ba07f2ada3843f36cfb9318b9e44a1d95d3ab496375a3e6e08e6843`.

## 7. Interview questions

**How did you keep the comparison controlled?**  
I froze the queries, labels, original search text, normalization, FAISS type, and top-k. I changed the model and used each model's documented input interface.

**Why does E5 need prefixes?**  
E5 learned different roles for questions and documents. I used `query:` for user input and `passage:` for scheme text, otherwise I would not be evaluating it as trained.

**Did the Indic model improve Hinglish retrieval?**  
No. Its Hindi Top-3 was 20%, below MiniLM's 55%. Language-specific pretraining did not overcome its mismatch with long asymmetric retrieval in this dataset.

**Did removing the two noisy schemes solve the misses?**  
No. Both candidates removed those IDs, but other incorrect schemes replaced them and the watched queries still failed. That shows the problem was broader than two records.

**Which model did you choose?**  
I kept MiniLM as the working default because it was both more accurate and faster on this benchmark. I preserved both losing experiments and disclosed the benchmark's pooled-label bias.

## 8. Problems I hit and how I fixed them

(fill this in as you go)
