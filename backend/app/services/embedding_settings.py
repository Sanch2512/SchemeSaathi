import os


MODEL_OPTIONS = {
    "minilm": {
        "model_name": "paraphrase-multilingual-MiniLM-L12-v2",
        "batch_size": 32,
    },
    "e5": {
        "model_name": "intfloat/multilingual-e5-base",
        "batch_size": 8,
    },
    "indic": {
        "model_name": "l3cube-pune/indic-sentence-similarity-sbert",
        "batch_size": 8,
    },
}


def get_embedding_settings(project_root):
    model_key = os.environ.get("SCHEMESAATHI_MODEL", "minilm").strip().lower()
    if model_key not in MODEL_OPTIONS:
        valid_keys = ", ".join(MODEL_OPTIONS)
        raise ValueError(
            f"Unknown SCHEMESAATHI_MODEL '{model_key}'. Use: {valid_keys}."
        )

    settings = MODEL_OPTIONS[model_key].copy()
    settings["model_key"] = model_key
    if model_key == "minilm":
        index_path = project_root / "backend" / "index" / "schemes.faiss"
    else:
        filename = f"{model_key}_schemes.faiss"
        index_path = project_root / "backend" / "index" / "experiments" / filename
    settings["index_path"] = index_path
    return settings


def prepare_passages(search_texts, model_key):
    if model_key == "e5":
        return [f"passage: {search_text}" for search_text in search_texts]
    return search_texts


def prepare_query(query, model_key):
    if model_key == "e5":
        return f"query: {query}"
    return query
