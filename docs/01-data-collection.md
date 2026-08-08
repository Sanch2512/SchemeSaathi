# Phase 1: Data collection

## 1. What we built in this phase

SchemeSaathi now has a repeatable way to load its primary scheme dataset.
The loader finds `updated_data.csv` inside the manually downloaded Kaggle ZIP.
It validates the known row, slug, duplicate, Central, and State counts before writing.
After validation, it copies the CSV bytes unchanged to `backend/data/raw/schemes_raw.csv`.
The raw file is not cleaned, deduplicated, renamed, or given new URL columns in this phase.
The README now records the dataset's honest provenance, attribution, licence, warning, and scope.
The loader produced 3,400 rows, 3,397 unique slugs, and 3 duplicate occurrences.

## 2. Files created or changed

| File path | What it does | Why it exists |
|---|---|---|
| `backend/scripts/load_dataset.py` | Validates and copies the source CSV | Makes raw-data loading repeatable and safe |
| `backend/data/raw/schemes_raw.csv` | Stores the unchanged 2025 dataset | Preserves an auditable source for later processing |
| `README.md` | Adds attribution, warning, licence, and scope | Makes provenance clear to every project user |
| `.gitignore` | Ignores raw and scratch data | Prevents large generated or downloaded files entering Git |
| `docs/01-data-collection.md` | Explains Phase 1 decisions and code | Makes the phase understandable to another student |

## 3. The concept behind it

**Web scraping** means software automatically requests web pages and extracts information from them. Think of it as sending a robot to copy details from every notice on a noticeboard.

`robots.txt` is like a sign telling robots which corridors a site owner prefers them to enter. Terms of Use are the rules for using the building. A corridor missing from the sign is not legal permission: myScheme's [Terms of Use](https://www.myscheme.gov.in/terms-of-use) prohibit bots and scraper tools unless myScheme gives written authorization. We did not have that authorization, so we did not scrape.

Instead, we used Jainam Gada's [Kaggle dataset](https://www.kaggle.com/datasets/jainamgada45/indian-government-schemes), which Kaggle labels CC0: Public Domain. The uploader says it is a third-party scrape of myScheme from 2025. It is public and licensed by the uploader, but it is **not an official myScheme export**. Real engineers record this distinction because a licence, provenance, and website permission answer different questions.

An authorized source normally means the relevant owner permitted that distribution. Here, the uploader applied CC0 on Kaggle, but we have no claim of authorization from myScheme. We therefore call it a public third-party dataset, not an authorized government export.

An existing dataset is often better engineering than a scraper: it is reproducible, faster to load, and does not break every time a website changes its HTML. Raw and processed data are separated like an original answer sheet and working notes. We preserve the original first; later transformations go into `processed/`.

## 4. Why this approach

We did not scrape myScheme because its Terms of Use require written authorization for automated access. Respecting that rule is professional judgement, not a technical failure.

We did not use the [Apache-2.0 Hugging Face fallback](https://huggingface.co/datasets/shrijayan/gov_myscheme). It contains 723 PDFs rather than a ready tabular dataset, including duplicate “copy” files. PDF extraction remains a documented fallback, but the structured Kaggle CSV is simpler and more reproducible for this project.

The CSV lacks state-name and ministry columns. We therefore removed state/ministry filtering instead of guessing those values. It still distinguishes 541 Central and 2,859 State schemes.

## 5. Code walkthrough

The most important function is `main()` in `backend/scripts/load_dataset.py`:

1. `source_path, archive_member = find_csv_source()` finds either the extracted CSV or `updated_data.csv` inside a ZIP.
2. `counts = inspect_source(...)` reads the source without rewriting it and calculates the five quality-control counts.
3. `print_counts(counts)` shows the observed numbers so the run is easy to audit.
4. `validate_counts(counts)` stops before writing if any number differs from the inspected dataset.
5. `copy_source_unchanged(...)` copies the original bytes only after validation succeeds.
6. The final two `print` calls confirm success and show the exact raw-file location.

This order matters: validation happens before copying, so an unexpected dataset version cannot silently replace the known raw input.

## 6. How to run and test this phase

Place the Kaggle ZIP in `scratch/kaggle_data/`, then run from the project root:

```bash
python3 backend/scripts/load_dataset.py
```

Expected output:

```text
Total rows: 3400
Unique slug count: 3397
Duplicate count: 3
Central count: 541
State count: 2859
Dataset validation passed.
Raw CSV copied unchanged to: .../backend/data/raw/schemes_raw.csv
```

If the source is missing, the error points to the [manual Kaggle download page](https://www.kaggle.com/datasets/jainamgada45/indian-government-schemes) and tells you to place the ZIP in `scratch/kaggle_data/`. If a count changes, the script stops before copying and prints expected versus actual values.

## 7. Interview questions

**Why did you not scrape myScheme directly?**  
I checked both technical crawling guidance and the Terms of Use. The terms prohibit scraper tools without written authorization, so I chose a public third-party dataset and documented its limitations.

**Is this an official government dataset?**  
No. I describe it as a CC0 third-party dataset compiled by a Kaggle uploader from myScheme in 2025. I credit the uploader and myScheme, and I require users to verify details on the official portal.

**Why do you preserve a raw copy?**  
I keep an unchanged input so every cleaning decision can be audited or repeated. If processing introduces a mistake, I can compare it with the original CSV.

**How did you check that the correct dataset was loaded?**  
I validate five known facts before copying: 3,400 rows, 3,397 unique slugs, 3 duplicates, 541 Central schemes, and 2,859 State schemes.

**How will official scheme URLs be created?**  
I verified three slugs against rendered myScheme pages. In processing, I will construct `https://www.myscheme.gov.in/schemes/<slug>`, and every eventual answer must include that URL.

## 8. Problems I hit and how I fixed them

(fill this in as you go)
