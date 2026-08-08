# SchemeSaathi interview preparation

## 1. Explain the project end to end.

I accept voice or text in a plain browser. Voice is transcribed, the query is embedded
with multilingual MiniLM, FAISS retrieves five scheme records, and an LLM answers only
from those records with official URLs. FastAPI connects the reusable services.

## 2. Why RAG and not fine-tuning?

I need changing factual scheme data, not only a different writing style. Fine-tuning
is expensive to refresh and is not a reliable database. RAG lets me update the JSON
and rebuild FAISS while keeping the LLM replaceable.

## 3. Why did you not scrape myScheme?

I checked both technical access and the Terms of Use. Permission was required, so I
used a third-party CC0 Kaggle dataset and disclosed that it is not an official export.
That was a professional licensing decision, not a scraping failure.

## 4. How did you measure accuracy?

I froze 50 realistic queries with manually reviewed expected scheme IDs. A Top-K hit
means any expected ID appeared in the first K results. MiniLM reproduced 19/50 Top-1,
37/50 Top-3, and 42/50 Top-5: 38%, 74%, and 84%.

## 5. What is pooled-label bias?

Some initial labels were incomplete, so I reviewed schemes surfaced in MiniLM's top
five and added 69 genuinely relevant IDs. This improves sparse labels but favours
what MiniLM retrieves. I call them pooled, manually reviewed labels—not blind labels.

## 6. What would you do if accuracy was low?

I would keep the same benchmark, change one variable, and record before and after.
My next tests would be better state metadata, BM25/vector hybrid retrieval, top-10
retrieval with reranking, and stronger models only if latency and RAM remain usable.

## 7. Why keep MiniLM when newer models exist?

On my frozen benchmark MiniLM scored 74% Top-3. E5-base scored 30% and IndicSBERT 28%.
MiniLM was also smaller and could share an 8 GB laptop with Whisper. I chose measured
accuracy and shippability rather than model reputation.

## 8. What happened in the shorter-search-text experiment?

I expected concise text to remove noise. Instead Top-3 fell from 74% to 36% because
the previews removed useful meaning. The original model already truncates input, and
the original leading text carried more signal. I restored it and kept the failure.

## 9. Why use a multilingual embedding model?

Users ask in English, Devanagari Hindi, and Roman Hinglish while source records are
mostly English. A multilingual model places related meanings across those forms in
one vector space. An English-only MiniLM would weaken that cross-language mapping.

## 10. Why normalize vectors before IndexFlatIP?

After L2 normalization every vector has length one. Their inner product then equals
cosine similarity, so direction represents meaning instead of text magnitude.
IndexFlatIP checks every vector, which is simple and exact at 3,397 records.

## 11. How does grounding reduce hallucinations?

I pass only five retrieved records, prohibit outside facts, require exact context
URLs, use conditional eligibility language, warn about state conflicts, and require
refusal when nothing fits. This reduces risk but does not mathematically guarantee it.

## 12. Why Whisper by default and Sarvam optional?

Whisper is free, offline, private, and fast enough on my M3 Air. Sarvam Saaras v3 is
designed for Indian and code-mixed speech but needs internet and paid credits. Both
return the same shape, so the rest of the application is provider-independent.

## 13. What is the weakest part?

Hindi/Hinglish retrieval is 55% Top-3 versus 85% for English. A Rajasthan crop-loss
query missed PMFBY and retrieved other states. The LLM correctly refused, but it
cannot use evidence retrieval never supplied.

## 14. What breaks at 10x scale?

At roughly 34,000 schemes, exact FAISS search is still possible but slower; concurrent
workers would duplicate MiniLM and Whisper RAM, synchronous LLM calls would queue, and
uploads need stricter limits. I would benchmark an approximate index, worker model,
async job flow, timeouts, and load tests before claiming scale.

## 15. What would you improve with two more weeks?

I would add trustworthy state metadata and rule-based eligibility checks first because
they affect user safety. Then I would benchmark BM25 hybrid retrieval and reranking on
the unchanged test set, and compare Whisper with Sarvam on labelled phone recordings.
