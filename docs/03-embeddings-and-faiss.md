# Phase 3: Embeddings and FAISS

## 1. What we built in this phase

We turned the `search_text` of every clean scheme into a numerical embedding.
We used a multilingual Sentence Transformers model so Hindi and English meanings can be compared.
We normalized every vector and stored all 3,397 vectors in an exact FAISS index.
We saved a separate map connecting each FAISS row number to its scheme ID.
We added a manual query that prints the five closest scheme names and similarity scores.
The finished index has 384 dimensions and took 16.96 seconds to build on the test machine.
This phase only builds and checks the index; it does not add the API or answer-generation logic.

## 2. Files created or changed

| File path | What it does | Why it exists |
|---|---|---|
| `backend/scripts/build_index.py` | Embeds scheme text, builds the FAISS index, and runs one manual query | Provides a repeatable index-building command |
| `backend/index/schemes.faiss` | Stores the 3,397 normalized embedding vectors | Lets FAISS search scheme meanings efficiently |
| `backend/index/id_map.json` | Maps each FAISS row number to a `scheme_id` | Connects numeric search results back to scheme records |
| `docs/03-embeddings-and-faiss.md` | Explains the code, choices, test, and results | Makes Phase 3 understandable and interview-ready |

## 3. The concept behind it

An **embedding** is a list of numbers that represents meaning. Imagine a large map where every sentence is given coordinates. Sentences about farming are placed near other farming sentences, while education and housing sentences occupy different areas. The coordinates are not latitude and longitude; in this model each sentence has 384 numerical coordinates.

The [multilingual MiniLM model](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2) was trained to place similar meanings from 50 languages in the same space. This matters because a user may ask in Hindi while the dataset is mainly English. The commonly used `all-MiniLM-L6-v2` is a good small English model, but it does not support SchemeSaathi's cross-language retrieval claim as directly.

A **vector index** is like a librarian who knows those coordinates. Given the query's coordinates, FAISS finds the stored vectors pointing in the most similar direction. Plain keyword search or Ctrl+F only matches written words. It can miss `"खेती के लिए सहायता"` when the scheme says `"support for farmers"`, or even English synonyms such as `"student grant"` and `"education scholarship"`.

We L2-normalize each vector so its length becomes 1. For unit vectors, inner product and cosine similarity have the same value. For example, vectors `A = (1, 0)` and `B = (0.8, 0.6)` both have length 1. Their inner product is `1×0.8 + 0×0.6 = 0.8`, and their cosine similarity is also `0.8`. A vector `C = (0, 1)` scores `0` against A, so FAISS ranks B closer to A.

`IndexFlatIP` describes the search method. **Flat** means FAISS checks every stored vector, so the result is exact. **IP** means inner product. Exact checking is simple and fast enough for 3,397 schemes. With hundreds of thousands or millions of vectors, a student might choose IVF, HNSW, or product quantization to reduce search time or memory, accepting extra complexity and sometimes approximate results.

FAISS stores vectors by numeric row and returns numbers such as `0`, `57`, and `102`; it does not know our scheme names or IDs. `id_map.json` is like a cloakroom ticket list: row `57` tells us which `scheme_id` owns vector 57. We then use that ID to find the complete scheme record and its official URL.

## 4. Why this approach

We did not use `all-MiniLM-L6-v2`. It is popular and smaller, but the chosen multilingual model is the honest match for Hindi-to-English semantic search. Both stored scheme text and each query must be encoded by the same model so their coordinates are comparable.

We did not use an approximate FAISS index such as IVF or HNSW. For only 3,397 vectors, `IndexFlatIP` gives exact results with much simpler code. We also did not use a hosted vector database because a local FAISS file is enough for this college-scale dataset.

The model reads a limited number of tokens from each `search_text`, so very long records can be truncated. This phase deliberately follows the requested one-vector-per-scheme design; retrieval evaluation must reveal whether that limitation materially affects results.

## 5. Code walkthrough

The most important function is `build_index()` in `build_index.py`:

1. `schemes_list = load_schemes()` reads the processed JSON and checks required fields.
2. `search_texts = ...` collects only the focused text prepared in Phase 2.
3. `model = load_embedding_model()` loads the multilingual model and gives a clear internet error.
4. `start_time = time.perf_counter()` starts accurate elapsed-time measurement after model loading.
5. `create_normalized_embeddings(...)` encodes texts in batches and displays a progress bar.
6. That helper converts the result to `float32`, the numeric format expected by FAISS.
7. It L2-normalizes all vectors so inner-product scores behave as cosine similarity.
8. `embedding_dimension = embeddings.shape[1]` reads the model's 384-number output size.
9. `faiss.IndexFlatIP(...)` creates an exact inner-product index for that dimension.
10. `index.add(embeddings)` adds vectors in the same order as `schemes_list`.
11. `save_index_files(...)` writes the binary index and the row-to-scheme-ID mapping.
12. The function prints the vector count, dimension, elapsed time, and both output paths.
13. It returns the loaded objects so the manual query can test the exact index just saved.

## 6. How to run and test this phase

From the project root, create and activate the environment if needed:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements.txt
```

Build and test the index:

```bash
python backend/scripts/build_index.py
```

The first run downloads the public model and therefore needs internet. It may take several minutes. Later runs use the downloaded copy. Expected final output is:

```text
Vectors indexed: 3397
Embedding dimension: 384
Index build time: 16.96 seconds
FAISS index saved to: .../backend/index/schemes.faiss
ID map saved to: .../backend/index/id_map.json

Manual test query: I am a farmer with two children
Top 5 matching schemes:
1. Gopinath Munde Shetkari Apghat Suraksha Sanugrah Audhan Yojana (score: 0.4682)
2. Krishak Durghatna Kalyan Yojana (score: 0.4446)
3. Training to Farmers (score: 0.4310)
4. Farmers Training (score: 0.4290)
5. Breed Multiplication Farm Entrepreneurship (score: 0.4165)
```

The time and exact ranking can vary by machine or library version. The result is a basic sanity check: all five matches are farmer-related, although the children detail is not strongly represented. If the processed JSON is missing, run `python backend/scripts/clean_schemes.py`. If the model cannot load, check the internet connection and retry.

## 7. Interview questions

**What is an embedding?**  
I use an embedding to represent a piece of text as numerical coordinates. Texts with similar meanings receive nearby or similarly directed vectors, which lets me search by meaning instead of exact words.

**Why did you choose a multilingual model?**  
I expect users to ask questions in Hindi while much of my scheme data is English. The multilingual model maps supported languages into a shared semantic space, so cross-language matching is a defensible feature rather than an assumption.

**Why normalize vectors before using `IndexFlatIP`?**  
I normalize both stored vectors and query vectors to length 1. Their inner product then equals cosine similarity, so the score measures direction, or meaning, without vector length distorting it.

**Why is `id_map.json` necessary?**  
FAISS returns numeric row positions, not my application IDs. I preserve the insertion order in `id_map.json`, which lets me turn every returned row into the correct `scheme_id` and then the full scheme record.

**Why use an exact flat index?**  
I have only 3,397 vectors, so comparing against every vector is simple and fast. Approximate indexes are useful at much larger scale, but here they would add training and tuning complexity without a meaningful benefit.

## 8. Problems I hit and how I fixed them

(fill this in as you go)
