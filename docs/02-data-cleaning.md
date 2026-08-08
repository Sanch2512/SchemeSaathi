# Phase 2: Data cleaning

## 1. What we built in this phase

We converted the unchanged Phase 1 CSV into structured JSON for later retrieval.
The cleaner removes HTML, hidden Unicode marks, placeholders, and repeated whitespace.
It converts categories and document text into lists without inventing missing facts.
It drops records with empty names or descriptions and deduplicates by scheme ID.
It keeps state and ministry as `null` because the source has no reliable columns for them.
It adds the verified official URL using each scheme slug.
It creates focused `search_text` from name, categories, description, and eligibility.
The result contains 3,397 unique schemes in `backend/data/processed/schemes.json`.

## 2. Files created or changed

| File path | What it does | Why it exists |
|---|---|---|
| `backend/scripts/clean_schemes.py` | Loads, filters, deduplicates, writes, and summarizes | Keeps the Phase 2 workflow easy to follow |
| `backend/scripts/cleaning_utils.py` | Cleans text and builds one structured scheme | Keeps both Python files below 150 lines |
| `backend/scripts/experiments/step1_short_search_text.py` | Archives the rejected short-text recipe | Preserves a reproducible negative result without changing production data |
| `backend/data/processed/schemes.json` | Stores 3,397 clean scheme objects | Becomes the input for later embedding work |
| `docs/02-data-cleaning.md` | Explains the cleaning decisions and results | Makes the phase teachable and interview-ready |

## 3. The concept behind it

Data cleaning decides the quality of a RAG system because of **garbage in, garbage out**. Imagine a librarian making an index from books covered in torn labels, HTML fragments, and duplicate pages. Even a brilliant librarian will return the wrong book if the index itself is messy. An embedding model behaves similarly: it turns the text we provide into coordinates representing meaning, but it cannot know which noise we meant to ignore.

At retrieval time, a user question is compared with stored scheme embeddings. If `search_text` contains noisy field names, repeated whitespace, broken characters, long document lists, or unrelated application instructions, those words can pull the query toward the wrong scheme. Clean, focused text makes semantic similarity reflect the scheme's purpose and eligibility rather than formatting accidents.

We use a dedicated `search_text` instead of embedding the whole JSON object. JSON contains braces, key names, URLs, benefits, documents, and application steps. Those fields are useful when answering, but they can dilute retrieval. `search_text` acts like a library index card: it contains the name, categories, description, and eligibility needed to find the right record. The complete fields remain available after retrieval.

## 4. Why this approach

We used Python's standard `csv`, `json`, `html`, `re`, and `unicodedata` libraries instead of pandas or a large cleaning framework. The standard library is enough for 3,400 rows, needs no new dependency, and is easier to explain line by line.

We did not use an LLM to infer state, ministry, or document boundaries. That could produce convincing but false metadata. State and ministry remain `null`, and document text is split only at clear punctuation or bullet boundaries.

We also did not embed the complete JSON or description alone. Complete JSON is noisy, while description alone omits useful category and eligibility language.

## 5. Code walkthrough

The most important function is `build_clean_scheme()` in `cleaning_utils.py`:

1. It cleans `slug`, `scheme_name`, and `details` into the ID, name, and description.
2. It splits `schemeCategory` while protecting `Science, IT & Communications`, a real category containing the delimiter.
3. It cleans eligibility separately because eligibility is part of retrieval text.
4. It raises a clear error for an empty slug because deduplication and official URLs depend on it.
5. It creates `search_parts` from name, joined categories, description, and eligibility.
6. It joins only non-empty parts into one focused `search_text` string.
7. The returned dictionary uses the exact output field names required by the project.
8. `clean_level()` accepts only `Central` or `State`, preventing silent bad labels.
9. State and ministry are explicitly `None`, which becomes `null` in JSON.
10. Benefits and application process are cleaned but are not added to `search_text`.
11. Document text becomes a list using only clear separators.
12. The URL is constructed with the slug rule verified against three myScheme pages.

## 6. How to run and test this phase

First ensure Phase 1 produced the raw CSV, then run:

```bash
source .venv/bin/activate
python backend/scripts/clean_schemes.py
```

Expected summary:

```text
Total clean schemes: 3397
Dropped for empty name: 0
Dropped for empty description: 0
Dropped duplicate scheme_id: 3
Central schemes: 541
State schemes: 2856
Category counts:
  Agriculture,Rural & Environment: 479
  Banking,Financial Services and Insurance: 223
  Business & Entrepreneurship: 515
  Education & Learning: 833
  Health & Wellness: 218
  Housing & Shelter: 92
  Public Safety,Law & Justice: 10
  Science, IT & Communications: 69
  Skills & Employment: 265
  Social welfare & Empowerment: 1281
  Sports & Culture: 118
  Transport & Infrastructure: 54
  Travel & Tourism: 36
  Utility & Sanitation: 37
  Women and Child: 376
Average search_text length: 1532.06 characters
```

The category counts exceed 3,397 when added because one scheme can belong to multiple categories. If the raw file is missing, the script tells you to run `backend/scripts/load_dataset.py`. Successful output is written to `backend/data/processed/schemes.json`.

## 7. Interview questions

**Why is cleaning important for RAG?**  
I treat retrieval quality as a data-quality problem first. Noisy or duplicated source text creates noisy embeddings, so even a strong model can retrieve irrelevant schemes.

**Why did you create `search_text`?**  
I created a focused field containing name, categories, description, and eligibility. It gives the embedding model useful retrieval signals without JSON syntax, URLs, or long operational details.

**How did you handle duplicates?**  
I use the slug as `scheme_id`, keep the first occurrence, and skip later records with the same ID. This removed three duplicate occurrences and left 3,397 unique schemes.

**Why are state and ministry null?**  
I do not have reliable source columns for them. I prefer an honest null over inferred metadata that could mislead users about eligibility.

**How did you validate the result?**  
I checked the record and unique-ID counts, exact field structure, Central/State totals, URL rule, list types, empty names/descriptions, and the absence of HTML and hidden Unicode marks.

## 8. Problems I hit and how I fixed them

(fill this in as you go)
