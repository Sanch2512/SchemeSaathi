import re


# Archived negative experiment: the working cleaning pipeline does not import this.
SEARCH_TEXT_CHAR_LIMIT = 450


def shorten_search_field(text, word_limit):
    # Links and click-through instructions describe a webpage, not a citizen's need.
    text = re.sub(r"https?://\S+", " ", text, flags=re.IGNORECASE)
    noise_pattern = r"\b(click here|read more|visit (the )?(official )?website)\b"
    text = re.sub(noise_pattern, " ", text, flags=re.IGNORECASE)
    text = re.sub(r"\s+", " ", text).strip()

    words = text.split()
    return " ".join(words[:word_limit]).rstrip(" ,.;:-")


def build_search_text(name, categories, description, eligibility, benefits):
    # The source often repeats the long title, which wastes the model's token limit.
    description = re.sub(
        re.escape(name),
        "this scheme",
        description,
        flags=re.IGNORECASE,
    )
    description = re.sub(
        r"\bthe\s+[\"']this scheme[\"']",
        "This scheme",
        description,
        flags=re.IGNORECASE,
    )

    # Some records list agency rules before the rules for the actual beneficiary.
    beneficiary_heading = re.search(
        r"eligibility of (the )?beneficiaries",
        eligibility,
        flags=re.IGNORECASE,
    )
    if beneficiary_heading:
        eligibility = eligibility[beneficiary_heading.end():]

    search_parts = [
        f"Scheme: {shorten_search_field(name, 10)}",
        f"Category: {shorten_search_field(' '.join(categories), 6)}",
        f"Purpose: {shorten_search_field(description, 16)}",
        f"Eligibility: {shorten_search_field(eligibility, 16)}",
        f"Benefits: {shorten_search_field(benefits, 10)}",
    ]
    search_text = ". ".join(part for part in search_parts if not part.endswith(": "))

    # A final cap stops unusual punctuation from creating an oversized text.
    search_text = search_text.rstrip(" ,.;:-")
    if len(search_text) >= SEARCH_TEXT_CHAR_LIMIT:
        search_text = search_text[:SEARCH_TEXT_CHAR_LIMIT - 1].rsplit(" ", 1)[0]
    return search_text + "."
