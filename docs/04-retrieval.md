# Phase 4: Retrieval service

## 1. What we built in this phase

We built the service that searches the FAISS index created in Phase 3.
It loads the index, ID map, processed schemes, and multilingual model on first use.
It keeps those resources in memory and reuses them for later searches in the same process.
It embeds and normalizes every query using the same steps as index building.
It returns complete retrieval records with an official scheme URL and similarity score.
It includes a CLI for testing English, Hindi, and Hinglish questions by hand.
We tested five queries and recorded both successful and weak results honestly.
This phase does not add an API route, LLM answer, or evaluation threshold.

## 2. Files created or changed

| File path | What it does | Why it exists |
|---|---|---|
| `backend/app/services/retrieval.py` | Loads retrieval resources once and searches schemes | Gives the future API one simple retrieval function |
| `docs/04-retrieval.md` | Explains retrieval behavior, code, and real test output | Makes the phase understandable and interview-ready |

## 3. The concept behind it

**Keyword search** looks for the written words in a query. Searching for `"farmer"` may miss a scheme that only says `"agricultural worker"`. It is like finding a book only when its title contains the exact word you typed.

**Semantic search** compares meaning. The embedding model converts the query into coordinates on the same meaning-map as the scheme text. FAISS then finds scheme vectors pointing in similar directions. This also makes Hindi-to-English matching possible when the multilingual model understands both languages.

The **similarity score** is cosine similarity because both query and scheme vectors are normalized. A larger score means the vectors point in more similar directions. It is not a probability, eligibility decision, or guarantee that the result is good. In these tests, clearly relevant results were around `0.54–0.67`, while nonsense results were around `0.21–0.27`, but a proper threshold cannot be chosen from five examples.

A vector search always returns something when asked for `top_k` results. Imagine asking for the five nearest houses even while standing alone in a desert: five houses are still mathematically nearest, although all may be far away. `IndexFlatIP` ranks every vector and returns the five largest scores; it does not understand `"none of these are relevant"`. The application must later evaluate scores or relevance before trusting a result.

The query must use the **same embedding model** as index building. Different models create different coordinate systems, like two maps that use different origins and axes. Comparing their coordinates has no meaning. A different model with the same 384 dimensions may not crash, which makes this an especially dangerous silent accuracy bug.

Loading the model for every request would repeatedly read model files, initialize neural-network weights, and consume memory and seconds of startup time. `loaded_resources` stores the objects after the first call. Later calls reuse them immediately. Each separate Python process loads one copy, which is expected for a future API worker.

## 4. Why this approach

We used one module-level dictionary instead of a class or dependency-injection system. It is enough to make loading lazy and reusable, and a student can follow the state change directly.

We did not add keyword search or combine BM25 with embeddings. Hybrid search can improve exact-name matching, but it adds ranking decisions that belong in a separately tested phase.

We did not add a similarity cutoff. Choosing a threshold from a few hand-picked queries would be misleading. The five tests show why a larger evaluation set is needed before deciding when the system should say that no reliable match was found.

## 5. Code walkthrough

The most important function is `search_schemes()` in `retrieval.py`:

1. It rejects an empty query because an empty search has no useful meaning.
2. It rejects a non-positive `top_k` because FAISS needs a valid result count.
3. `load_index()` returns the cached resources or loads them on the first call.
4. The function selects the exact multilingual model and FAISS index from those resources.
5. `model.encode([query])` creates one query vector using the Phase 3 model.
6. NumPy converts the vector to `float32`, which is the format FAISS expects.
7. `faiss.normalize_L2()` gives the query length 1, matching the stored vectors.
8. `min(top_k, index.ntotal)` prevents requesting more results than stored schemes.
9. `index.search()` returns similarity scores and numeric FAISS row numbers.
10. Each row number is converted to a scheme ID through `id_map`.
11. The scheme ID finds the complete processed record in `schemes_by_id`.
12. The function copies only the six requested fields into a result dictionary.
13. NumPy's score is converted to a normal Python float for later JSON responses.
14. The ordered list is returned with the closest result first.

## 6. How to run and test this phase

From the project root:

```bash
source .venv/bin/activate
python -m backend.app.services.retrieval "mai kisan hu, do bacche hai"
```

Use these commands to repeat all five checks:

```bash
python -m backend.app.services.retrieval "I am a farmer looking for financial support to buy seeds"
python -m backend.app.services.retrieval "I am a college student who needs a scholarship for higher education"
python -m backend.app.services.retrieval "मैं विधवा महिला हूं और मुझे आर्थिक सहायता चाहिए"
python -m backend.app.services.retrieval "mai kisan hu, do bacche hai"
python -m backend.app.services.retrieval "purple banana spaceship dances quantum toothpaste"
```

The model loads once per command because each command starts a new process. The five-query test produced this actual output:

```text
Query: I am a farmer looking for financial support to buy seeds
1. Production of Foundation Seeds | 0.5929
2. Feed The Seed | 0.5552
3. Quality Paddy Seed Distribution | 0.5527
4. Production Of Certified Seeds | 0.5458
5. Breed Multiplication Farm Entrepreneurship | 0.5400

Query: I am a college student who needs a scholarship for higher education
1. Integrated Scholarship Scheme | 0.6188
2. Scholarship Scheme For Disabled Students To Study Abroad For Higher Education | 0.6073
3. Scholarships for Meritorious Students to Study Abroad | 0.5916
4. State Technical Scholarship for ST Student | 0.5895
5. National Overseas Scholarship For Students With Disabilities | 0.5707

Query: मैं विधवा महिला हूं और मुझे आर्थिक सहायता चाहिए
1. RMEWF-Financial Assistance For Vocational Training Of Widows Of Ex-Servicemen | 0.6651
2. Destitute Widow Pension Scheme | 0.6532
3. Financial Assistance for Widow or Widower of Registered Construction Worker | 0.6493
4. Uttarakhand Widow Pension Scheme | 0.6345
5. Pension Scheme to Widow | 0.6321

Query: mai kisan hu, do bacche hai
1. Adivasi Sanskriti Evam Kala Kendra/Majhi Bhavan, Manki Munda Bhavan, Parha Bhavan, Pargana Bhavan, Dumkuria Bhavan Evam Gosade Nirman Tatha Majhi Than Shed Nirman Yojana | 0.4949
2. Shree Nanaji Deshmukh Awas Yojana (GBOCWWB) | 0.4922
3. Mukhyamantri Bagwani Mission: Kela Vikas Yojana | 0.4871
4. Mukhyamantri Bagwani Mission: Aam Vikas Yojana | 0.4658
5. Mukhyamantri Bagwani Mission: Papita Vikas Yojana | 0.4530

Query: purple banana spaceship dances quantum toothpaste
1. Mandahasam Scheme To Provide Artificial Dentures To Senior Citizens | 0.2727
2. Loan based Scheme for Pay and Use Community Toilets | 0.2274
3. Sanctioning of Daisy Players to Visually Challenged | 0.2268
4. Chief Ministergi Artistesinggi Tengbang: Support For Purchase Of Instruments / Equipment | 0.2169
5. Fruit Processing Centre | 0.2114
```

The two English queries and the Hindi widow query look correct. The Hinglish result is mixed: three horticulture schemes are relevant to farming, but the top two are weak and the children detail is missed. The nonsense results are unrelated and score much lower, but FAISS still returns them because it must rank the nearest five.

If an index file is missing, the CLI prints its path and tells you to run `python backend/scripts/build_index.py`. If the model has never been downloaded, the first run needs internet.

## 7. Interview questions

**Why do you load the model only once?**  
I keep the initialized model, index, ID map, and scheme lookup in memory. Reloading model weights and files for every request would add seconds of latency, waste memory, and severely reduce throughput.

**Why must query and index embeddings use the same model?**  
I need both vectors in the same coordinate system. Different models assign different meanings to vector positions, so their similarity scores would be meaningless even if their dimensions matched.

**What does the similarity score mean?**  
I use normalized vectors, so the inner-product score is cosine similarity. It measures vector direction similarity, not eligibility, confidence, or the probability that a scheme is correct.

**Why does nonsense still return results?**  
FAISS answers the mathematical question “which five are nearest?” There is always a nearest vector in a non-empty index, even when every option is poor, so I must not treat top-k membership as proof of relevance.

**How did multilingual retrieval perform?**  
The Devanagari Hindi widow query produced five strong widow-related results. Romanized Hinglish was less reliable, which I report as a limitation that needs systematic evaluation rather than claiming perfect Hindi support.

## 8. Problems I hit and how I fixed them

(fill this in as you go)
