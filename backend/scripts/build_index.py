import json
import sys
import time
from pathlib import Path

try:
    import faiss
    import numpy as np
    from sentence_transformers import SentenceTransformer
except ImportError as error:
    print(
        "ERROR: Missing embedding dependencies. Activate your virtual environment "
        "and run: python -m pip install -r backend/requirements.txt",
        file=sys.stderr,
    )
    raise SystemExit(1) from error

# Absolute paths make the script work from any current working directory.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.services.embedding_settings import (
    get_embedding_settings, prepare_passages, prepare_query
)

SCHEMES_PATH = PROJECT_ROOT / "backend" / "data" / "processed" / "schemes.json"
ID_MAP_PATH = PROJECT_ROOT / "backend" / "index" / "id_map.json"
MODEL_SETTINGS = get_embedding_settings(PROJECT_ROOT)
MODEL_KEY = MODEL_SETTINGS["model_key"]
MODEL_NAME = MODEL_SETTINGS["model_name"]
INDEX_PATH = MODEL_SETTINGS["index_path"]
BATCH_SIZE = MODEL_SETTINGS["batch_size"]
TEST_QUERY = "I am a farmer with two children"


def load_schemes():
    if not SCHEMES_PATH.exists():
        raise FileNotFoundError(
            f"Processed schemes not found at {SCHEMES_PATH}. "
            "Run backend/scripts/clean_schemes.py first."
        )

    with SCHEMES_PATH.open("r", encoding="utf-8") as schemes_file:
        schemes_list = json.load(schemes_file)

    if not isinstance(schemes_list, list) or not schemes_list:
        raise ValueError("Processed schemes JSON must contain a non-empty list.")

    for position, scheme in enumerate(schemes_list):
        required_fields = {"scheme_id", "name", "search_text"}
        missing_fields = required_fields - set(scheme)
        if missing_fields:
            missing_text = ", ".join(sorted(missing_fields))
            raise ValueError(f"Scheme at position {position} is missing: {missing_text}")
        if not scheme["search_text"].strip():
            raise ValueError(f"Scheme at position {position} has empty search_text.")

    return schemes_list


def load_embedding_model():
    print(f"Loading embedding model: {MODEL_NAME}")
    try:
        return SentenceTransformer(MODEL_NAME)
    except Exception as error:
        raise RuntimeError(
            "Could not load the embedding model. The first run needs internet "
            "to download it from Hugging Face. Check your connection and retry."
        ) from error


def create_normalized_embeddings(model, search_texts):
    embeddings = model.encode(
        search_texts,
        batch_size=BATCH_SIZE,
        show_progress_bar=True,
        convert_to_numpy=True,
    )

    # FAISS expects float32 arrays and cosine search needs unit-length vectors.
    embeddings = np.asarray(embeddings, dtype="float32")
    faiss.normalize_L2(embeddings)
    return embeddings


def save_index_files(index, schemes_list):
    INDEX_PATH.parent.mkdir(parents=True, exist_ok=True)
    faiss.write_index(index, str(INDEX_PATH))

    # FAISS returns row numbers, so this file connects each row to a scheme ID.
    id_map = {}
    for row_number, scheme in enumerate(schemes_list):
        id_map[str(row_number)] = scheme["scheme_id"]

    with ID_MAP_PATH.open("w", encoding="utf-8") as id_map_file:
        json.dump(id_map, id_map_file, ensure_ascii=False, indent=2)
    return id_map


def build_index():
    schemes_list = load_schemes()
    search_texts = [scheme["search_text"] for scheme in schemes_list]
    search_texts = prepare_passages(search_texts, MODEL_KEY)
    model = load_embedding_model()

    start_time = time.perf_counter()
    embeddings = create_normalized_embeddings(model, search_texts)
    embedding_dimension = embeddings.shape[1]

    # IndexFlatIP compares the query with every stored vector using inner product.
    index = faiss.IndexFlatIP(embedding_dimension)
    index.add(embeddings)
    id_map = save_index_files(index, schemes_list)
    elapsed_seconds = time.perf_counter() - start_time

    print(f"Vectors indexed: {index.ntotal}")
    print(f"Embedding dimension: {embedding_dimension}")
    print(f"Index build time: {elapsed_seconds:.2f} seconds")
    print(f"FAISS index saved to: {INDEX_PATH}")
    print(f"ID map saved to: {ID_MAP_PATH}")
    return schemes_list, model, index, id_map


def run_manual_test(schemes_list, model, index, id_map):
    test_query = prepare_query(TEST_QUERY, MODEL_KEY)
    query_embedding = model.encode([test_query], convert_to_numpy=True)
    query_embedding = np.asarray(query_embedding, dtype="float32")
    faiss.normalize_L2(query_embedding)
    scores, row_numbers = index.search(query_embedding, 5)

    names_by_id = {}
    for scheme in schemes_list:
        names_by_id[scheme["scheme_id"]] = scheme["name"]

    print(f"\nManual test query: {TEST_QUERY}")
    print("Top 5 matching schemes:")
    for rank, row_number in enumerate(row_numbers[0], start=1):
        scheme_id = id_map[str(int(row_number))]
        scheme_name = names_by_id[scheme_id]
        score = scores[0][rank - 1]
        print(f"{rank}. {scheme_name} (score: {score:.4f})")


if __name__ == "__main__":
    try:
        schemes, embedding_model, faiss_index, saved_id_map = build_index()
        run_manual_test(schemes, embedding_model, faiss_index, saved_id_map)
    except (FileNotFoundError, OSError, ValueError, RuntimeError, json.JSONDecodeError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        raise SystemExit(1)
