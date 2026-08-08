import csv
import json
import sys
from collections import Counter
from pathlib import Path

from cleaning_utils import build_clean_scheme


# Absolute project paths let the script work no matter where it is launched from.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_CSV_PATH = PROJECT_ROOT / "backend" / "data" / "raw" / "schemes_raw.csv"
PROCESSED_JSON_PATH = (
    PROJECT_ROOT / "backend" / "data" / "processed" / "schemes.json"
)

REQUIRED_COLUMNS = {
    "scheme_name",
    "slug",
    "details",
    "benefits",
    "eligibility",
    "application",
    "documents",
    "level",
    "schemeCategory",
}


def load_and_clean_schemes():
    if not RAW_CSV_PATH.exists():
        raise FileNotFoundError(
            f"Raw CSV not found at {RAW_CSV_PATH}. "
            "Run backend/scripts/load_dataset.py first."
        )

    schemes_list = []
    seen_scheme_ids = set()
    dropped_counts = Counter()

    with RAW_CSV_PATH.open("r", encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        missing_columns = REQUIRED_COLUMNS - set(reader.fieldnames or [])
        if missing_columns:
            missing_text = ", ".join(sorted(missing_columns))
            raise ValueError(f"Raw CSV is missing columns: {missing_text}")

        for row_number, raw_scheme in enumerate(reader, start=2):
            clean_scheme = build_clean_scheme(raw_scheme, row_number)
            if not clean_scheme["name"]:
                dropped_counts["empty name"] += 1
                continue
            if not clean_scheme["description"]:
                dropped_counts["empty description"] += 1
                continue
            if clean_scheme["scheme_id"] in seen_scheme_ids:
                dropped_counts["duplicate scheme_id"] += 1
                continue

            seen_scheme_ids.add(clean_scheme["scheme_id"])
            schemes_list.append(clean_scheme)

    return schemes_list, dropped_counts


def print_summary(schemes_list, dropped_counts):
    level_counts = Counter(scheme["level"] for scheme in schemes_list)
    category_counts = Counter()
    for scheme in schemes_list:
        category_counts.update(scheme["categories"])

    total_search_length = sum(len(scheme["search_text"]) for scheme in schemes_list)
    average_search_length = total_search_length / len(schemes_list)

    print(f"Total clean schemes: {len(schemes_list)}")
    print(f"Dropped for empty name: {dropped_counts['empty name']}")
    print(f"Dropped for empty description: {dropped_counts['empty description']}")
    print(f"Dropped duplicate scheme_id: {dropped_counts['duplicate scheme_id']}")
    print(f"Central schemes: {level_counts['Central']}")
    print(f"State schemes: {level_counts['State']}")
    print("Category counts:")
    for category, count in sorted(category_counts.items()):
        print(f"  {category}: {count}")
    print(f"Average search_text length: {average_search_length:.2f} characters")


def write_processed_json(schemes_list):
    PROCESSED_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    with PROCESSED_JSON_PATH.open("w", encoding="utf-8") as json_file:
        json.dump(schemes_list, json_file, ensure_ascii=False, indent=2)


def main():
    schemes_list, dropped_counts = load_and_clean_schemes()
    write_processed_json(schemes_list)
    print_summary(schemes_list, dropped_counts)
    print(f"Processed JSON written to: {PROCESSED_JSON_PATH}")


if __name__ == "__main__":
    try:
        main()
    except (FileNotFoundError, OSError, ValueError, csv.Error) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        raise SystemExit(1)
