# Phase 5: Retrieval evaluation

## 1. What we built in this phase

We created a fixed set of 50 realistic English, Hindi, Hinglish, mixed, and vague queries.
The queries cover ten personas and include difficult multi-detail wording.
We built a repeatable evaluator for Top-1, Top-3, and Top-5 accuracy.
It saves every prediction and creates a Markdown table of Top-3 failures.
The original sparse-label baseline scored 10% Top-1, 18% Top-3, and 20% Top-5.
The corrected pooled-label baseline scored 38% Top-1, 74% Top-3, and 84% Top-5.
The shorter-`search_text` experiment regressed to 16%, 36%, and 50%.
We restored it, reproduced 74%, then measured E5 at 30% and IndicSBERT at 28% Top-3.

## 2. Files created or changed

| File path | What it does | Why it exists |
|---|---|---|
| `backend/eval/test_queries.json` | Stores 50 queries and their frozen expected IDs | Provides a repeatable benchmark |
| `backend/eval/run_eval.py` | Validates labels, searches, and calculates Top-K hits | Keeps evaluation logic separate from the app |
| `backend/eval/eval_output.py` | Prints and saves JSON and Markdown output | Keeps both Python files below 150 lines |
| `backend/eval/results/results.json` | Stores all five predictions and hit flags per query | Preserves evidence behind every metric |
| `backend/eval/results/eval_report.md` | Summarizes metrics and Top-3 failures | Makes weak queries easy to inspect |
| `backend/scripts/cleaning_utils.py` | Uses the restored original search-text builder | Keeps the accepted baseline as the working pipeline |
| `backend/scripts/experiments/step1_short_search_text.py` | Stores the rejected 450-character recipe | Preserves the negative experiment without affecting the index |
| `docs/05-evaluation.md` | Explains the method, baseline, and limitations | Makes the work interview-ready |

## 3. The concept behind it

Evaluation exists because a retrieval system can look convincing in a demo while failing on ordinary questions. Testing only `"farmer scheme"` is like judging a student from one easy practice question. A fixed benchmark asks the same varied questions every time, so a change can be measured instead of praised based on intuition.

**Top-K accuracy** asks whether at least one expected scheme appears in the first K results. Suppose the expected IDs are `["pmfby", "jrfry"]` and retrieval returns `["other", "pmfby", "third", "fourth", "fifth"]`. Top-1 is a miss because position 1 is not expected. Top-3 and Top-5 are hits because `pmfby` appears at position 2. With 50 queries, 9 Top-3 hits means `9 ÷ 50 × 100 = 18%`.

A manually judged test set is more credible than asking an LLM to generate both questions and answers. Auto-generated labels may repeat familiar scheme names, copy wording from the source, or agree with the same model assumptions being tested. Manual judgment is slower but can decide whether a scheme genuinely answers the citizen's need.

The final pooled labels were manually reviewed and approved by me from scheme text. They are not blind independent human labels because some candidates came from this model's top five. The original sparse-label baseline remains recorded so the annotation correction is visible.

Most student projects skip evaluation because labeling takes time and the first score may be uncomfortable. Without it, however, claims such as `"accurate multilingual RAG"` are opinions. The low result here reveals a real problem that a five-result demo did not expose.

One important limitation is **strict ID matching**. The original labels omitted many relevant state schemes, so 18% measured exact-ID retrieval against sparse labels rather than pure retrieval quality. The pooled review reduces this problem, but cannot prove that every relevant scheme is now labelled.

## 4. Why this approach

We used the requested hit-at-K metric because it is simple to explain and appropriate when any one correct scheme is useful. We did not add precision, mean reciprocal rank, or NDCG yet because they answer different questions and were not needed for the first baseline.

We did not automatically accept retrieved IDs. We inspected the failed results, checked candidate scheme text, and approved 69 additions while keeping eight genuine misses unchanged. This is pooled relevance judgment: a valid way to improve sparse labels, but it creates the bias explained below.

Because Top-3 is below 80%, legitimate improvements should be tested in this order:

1. Improve `search_text`: tested alone; the 450-character field-balanced recipe reduced Top-3 from 74% to 36%, so it was not accepted as an improvement.
2. Benchmark a stronger multilingual embedding model: it may handle Devanagari, romanized Hindi, and cross-language meaning better, but the entire index and all queries must use it.
3. Retrieve 10 candidates and re-rank them: a second model can compare the complete query and candidate more carefully before selecting five.
4. Add BM25 hybrid search: keyword scores can recover exact terms, abbreviations, and names that semantic vectors miss, then combine both rankings.

The corrected pooled queries and labels must now remain unchanged during retrieval experiments. Each change needs its own index and recorded run so an improvement cannot be confused with another label edit.

## 5. Code walkthrough

The most important function is `evaluate_queries()` in `run_eval.py`:

1. It copies only entries with non-empty `expected_scheme_ids` into `labelled_queries`.
2. It counts the remaining entries and prints a warning when any are skipped.
3. It stops if no labeled query exists, preventing a meaningless zero-query score.
4. It processes the frozen queries one at a time and prints visible progress.
5. `search_schemes(..., top_k=5)` runs the real retrieval path.
6. It compares the five ranked IDs with the expected-ID set.
7. Top-1, Top-3, and Top-5 check progressively larger ranking slices.
8. Each result saves rank, ID, name, score, URL, and the three hit flags.
9. `calculate_metrics()` divides hits by the number actually evaluated.
10. `eval_output.py` saves JSON evidence and a readable failure report.

## 6. How to run and test this phase

From the project root:

```bash
source .venv/bin/activate
python backend/eval/run_eval.py
```

The embedding model loads once for all 50 searches. The restored working output is:

```text
Unlabelled queries skipped: 0
Evaluating 1/50...
...
Evaluating 50/50...

Evaluation summary
+--------+---------+----------+
| Metric | Hits    | Accuracy |
+--------+---------+----------+
| Top-1  | 19/50   |   38.00% |
| Top-3  | 37/50   |   74.00% |
| Top-5  | 42/50   |   84.00% |
+--------+---------+----------+
```

Before/after language breakdown:

| Run | Language | Top-1 | Top-3 | Top-5 |
|---|---|---:|---:|---:|
| Corrected baseline | English | 55% | 85% | 90% |
| Corrected baseline | Hindi/Hinglish | 15% | 55% | 70% |
| Corrected baseline | Mixed/vague | 50% | 90% | 100% |
| Step 1 | English | 15% | 40% | 60% |
| Step 1 | Hindi/Hinglish | 10% | 20% | 35% |
| Step 1 | Mixed/vague | 30% | 60% | 60% |

Real before/after tracking:

| Run | Change | Top-1 | Top-3 | Top-5 |
|---|---|---:|---:|---:|
| Original sparse-label baseline | Initial expected IDs | 10% | 18% | 20% |
| Corrected pooled-label baseline | 69 manually approved label additions; retrieval unchanged | 38% | 74% | 84% |
| Step 1 experiment | Short labelled previews; same model and frozen labels | 16% | 36% | 50% |
| Step 2 E5-base | Original text; E5 prefixes; frozen labels | 22% | 30% | 34% |
| Step 2 IndicSBERT | Original text; no prefixes; frozen labels | 14% | 28% | 32% |

Step 1 removed `asekkmbmtsny` from the four inspected top-five lists but another Romanized-title scheme became noisy. All eight genuine misses remained misses. The result suggests that aggressive first-word previews discarded too much meaning, so this experiment must not be presented as an improvement.

## Retrieval: final decision

The final retrieval baseline is locked at 74% Top-3 and 84% Top-5. We tested three embedding models and two `search_text` recipes on the frozen benchmark; every alternative underperformed. MiniLM was kept for both accuracy and shippability because it can share an 8 GB laptop with Whisper, while BGE-M3 was rejected without testing due to its RAM cost. The pooled labels lean toward MiniLM, so this is a benchmark-specific decision rather than a universal model ranking.

### Concrete Hindi/Hinglish limitation

**Query:** `मैं राजस्थान का किसान हूं। मेरी उम्र पैंतालीस साल है और बारिश से मेरी फसल खराब हो गई। मुझे crop insurance या financial help की कोई सरकारी scheme बताइए।`
The browser voice-transcript run produced roughly 0.40 matches, including unrelated Uttarakhand and Gujarat schemes. A typed rerun on the same frozen index scored 0.5777-0.6304 but returned Madhya Pradesh, Bihar, and Meghalaya schemes. Neither run retrieved PMFBY or Rajasthan crop relief. This is a genuine retrieval miss; generation correctly refused to pretend that the different-state results applied.

## Methodology limitations

Some expected IDs were added **after** seeing this system's top-five output. This pooled relevance judgment biases the benchmark toward schemes this model retrieves. A future model could surface a different-but-correct scheme and be unfairly scored as a miss if that scheme was never added to the pool. The eight verdict-`a` queries—4, 6, 21, 22, 26, 29, 39, and 40—remain genuine unfixed misses. The labels are described as **manually reviewed and approved by me from scheme text**, not as blind independent human labels.

## 7. Interview questions

**Why did you evaluate retrieval separately from the LLM?**  
I need to know whether the correct evidence was found before judging answer writing. If retrieval misses the scheme, even a strong LLM cannot produce a reliably grounded answer from it.

**What does Top-3 accuracy mean in your project?**  
I count a query as a Top-3 hit when any expected scheme ID appears in the first three results. The original sparse labels gave 9 out of 50, or 18%. After pooled manual review, the corrected baseline gave 37 out of 50, or 74%.

**Why is your baseline so low?**  
The accepted Top-3 baseline is 74%, but Hindi/Hinglish is only 55%. My first text-shortening experiment made it worse by cutting useful context along with noise, which shows why every reasonable-looking change must be measured.

**Did you change labels after seeing the output?**  
Yes. I kept the queries fixed but used pooled relevance judgment: I reviewed retrieved schemes against their text and added only genuinely relevant IDs. I preserved the original 18% result and disclose that the corrected 74% baseline is biased toward this model's candidate pool.

**Can you call this a human-labelled benchmark?**  
I describe the labels precisely as manually reviewed and approved by me from scheme text. I do not call them blind independent human labels because some candidates were selected from this model's top-five output.

## 8. Problems I hit and how I fixed them

(fill this in as you go)
