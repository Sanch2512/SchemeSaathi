import html
import re
import unicodedata


SCHEME_URL_PREFIX = "https://www.myscheme.gov.in/schemes/"
EMPTY_VALUES = {"", "-", "na", "n/a", "nan", "none", "not available", "null"}
SCIENCE_CATEGORY = "Science, IT & Communications"
SCIENCE_PLACEHOLDER = "__SCIENCE_AND_IT_CATEGORY__"


def clean_text(value):
    text = "" if value is None else str(value)
    text = html.unescape(text)

    # The source contains a small amount of HTML that should not reach retrieval.
    text = re.sub(r"<[^>]+>", " ", text)

    # NFKC makes visually equivalent Unicode characters use a consistent form.
    text = unicodedata.normalize("NFKC", text)
    text = text.replace("\ufeff", " ")
    text = text.replace("\u200b", " ")
    text = re.sub(r"\s+", " ", text).strip()

    if text.casefold() in EMPTY_VALUES:
        return ""
    return text


def split_categories(category_text):
    cleaned_category_text = clean_text(category_text)
    if not cleaned_category_text:
        return []

    # This known category contains the same comma-space used between categories.
    protected_text = cleaned_category_text.replace(
        SCIENCE_CATEGORY,
        SCIENCE_PLACEHOLDER,
    )
    category_parts = protected_text.split(", ")
    unique_categories = []
    for category in category_parts:
        restored_category = category.replace(SCIENCE_PLACEHOLDER, SCIENCE_CATEGORY)
        if restored_category not in unique_categories:
            unique_categories.append(restored_category)
    return unique_categories


def split_documents(documents_text):
    cleaned_documents = clean_text(documents_text)
    if not cleaned_documents:
        return []

    # We split only on clear boundaries because many rows are unstructured prose.
    parts = re.split(r"(?:\.\s+|;\s*|[•●▪]\s*|\n+)", cleaned_documents)
    documents = []
    for part in parts:
        cleaned_part = clean_text(part).rstrip(".")
        if cleaned_part:
            documents.append(cleaned_part)
    return documents


def clean_level(level_text, row_number):
    level = clean_text(level_text).title()
    if level not in {"Central", "State"}:
        raise ValueError(
            f"Row {row_number} has unexpected level '{level_text}'. "
            "Expected Central or State."
        )
    return level


def build_clean_scheme(raw_scheme, row_number):
    scheme_id = clean_text(raw_scheme["slug"])
    name = clean_text(raw_scheme["scheme_name"])
    description = clean_text(raw_scheme["details"])
    categories = split_categories(raw_scheme["schemeCategory"])
    eligibility_text = clean_text(raw_scheme["eligibility"])
    benefits_text = clean_text(raw_scheme["benefits"])

    if not scheme_id:
        raise ValueError(f"Row {row_number} has an empty slug.")

    search_parts = [name, " ".join(categories), description, eligibility_text]
    search_text = " ".join(part for part in search_parts if part)

    return {
        "scheme_id": scheme_id,
        "name": name,
        "level": clean_level(raw_scheme["level"], row_number),
        "state": None,
        "ministry": None,
        "categories": categories,
        "description": description,
        "eligibility_text": eligibility_text,
        "benefits_text": benefits_text,
        "application_process": clean_text(raw_scheme["application"]),
        "documents_required": split_documents(raw_scheme["documents"]),
        "url": f"{SCHEME_URL_PREFIX}{scheme_id}",
        "search_text": search_text,
    }
