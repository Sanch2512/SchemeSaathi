import csv
import shutil
import sys
import zipfile
from io import TextIOWrapper
from pathlib import Path


# This path calculation keeps the script usable from any current working directory.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
SOURCE_FOLDER = PROJECT_ROOT / "scratch" / "kaggle_data"
RAW_CSV_PATH = PROJECT_ROOT / "backend" / "data" / "raw" / "schemes_raw.csv"
KAGGLE_URL = "https://www.kaggle.com/datasets/jainamgada45/indian-government-schemes"

EXPECTED_COUNTS = {
    "total_rows": 3400,
    "unique_slugs": 3397,
    "duplicate_count": 3,
    "central_count": 541,
    "state_count": 2859,
}


def missing_dataset_message():
    return (
        f"Dataset CSV not found in {SOURCE_FOLDER}.\n"
        f"Download the dataset manually from {KAGGLE_URL}.\n"
        f"Place the downloaded ZIP inside {SOURCE_FOLDER} and run this script again."
    )


def find_csv_source():
    if not SOURCE_FOLDER.exists():
        raise FileNotFoundError(missing_dataset_message())

    extracted_files = list(SOURCE_FOLDER.rglob("updated_data.csv"))
    if extracted_files:
        return extracted_files[0], None

    for zip_path in sorted(SOURCE_FOLDER.rglob("*.zip")):
        try:
            with zipfile.ZipFile(zip_path) as archive:
                for member_name in archive.namelist():
                    if Path(member_name).name == "updated_data.csv":
                        return zip_path, member_name
        except zipfile.BadZipFile:
            continue

    raise FileNotFoundError(missing_dataset_message())


def count_records(csv_file):
    reader = csv.DictReader(csv_file)
    required_columns = {"slug", "level"}
    actual_columns = set(reader.fieldnames or [])
    missing_columns = required_columns - actual_columns

    if missing_columns:
        missing_text = ", ".join(sorted(missing_columns))
        raise ValueError(f"Source CSV is missing required columns: {missing_text}")

    total_rows = 0
    unique_slugs = set()
    central_count = 0
    state_count = 0

    for row in reader:
        total_rows += 1
        unique_slugs.add(row["slug"].strip())
        level = row["level"].strip().casefold()

        if level == "central":
            central_count += 1
        elif level == "state":
            state_count += 1

    unique_slug_count = len(unique_slugs)
    return {
        "total_rows": total_rows,
        "unique_slugs": unique_slug_count,
        "duplicate_count": total_rows - unique_slug_count,
        "central_count": central_count,
        "state_count": state_count,
    }


def inspect_source(source_path, archive_member):
    if archive_member is None:
        with source_path.open("r", encoding="utf-8-sig", newline="") as csv_file:
            return count_records(csv_file)

    with zipfile.ZipFile(source_path) as archive:
        with archive.open(archive_member) as raw_file:
            with TextIOWrapper(raw_file, encoding="utf-8-sig", newline="") as csv_file:
                return count_records(csv_file)


def print_counts(counts):
    print(f"Total rows: {counts['total_rows']}")
    print(f"Unique slug count: {counts['unique_slugs']}")
    print(f"Duplicate count: {counts['duplicate_count']}")
    print(f"Central count: {counts['central_count']}")
    print(f"State count: {counts['state_count']}")


def validate_counts(counts):
    differences = []
    for count_name, expected_value in EXPECTED_COUNTS.items():
        actual_value = counts[count_name]
        if actual_value != expected_value:
            differences.append(
                f"{count_name}: expected {expected_value}, found {actual_value}"
            )

    if differences:
        difference_text = "\n".join(differences)
        raise ValueError(
            f"Count validation failed. No raw file was written.\n{difference_text}"
        )


def copy_source_unchanged(source_path, archive_member):
    RAW_CSV_PATH.parent.mkdir(parents=True, exist_ok=True)

    if archive_member is None:
        shutil.copyfile(source_path, RAW_CSV_PATH)
        return

    with zipfile.ZipFile(source_path) as archive:
        with archive.open(archive_member) as source_file:
            with RAW_CSV_PATH.open("wb") as destination_file:
                shutil.copyfileobj(source_file, destination_file)


def main():
    source_path, archive_member = find_csv_source()
    counts = inspect_source(source_path, archive_member)
    print_counts(counts)
    validate_counts(counts)
    copy_source_unchanged(source_path, archive_member)
    print("Dataset validation passed.")
    print(f"Raw CSV copied unchanged to: {RAW_CSV_PATH}")


if __name__ == "__main__":
    try:
        main()
    except (FileNotFoundError, OSError, ValueError, csv.Error) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        raise SystemExit(1)
