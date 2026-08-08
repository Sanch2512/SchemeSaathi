import json
import sys
from pathlib import Path
from backend.app.services.embedding_settings import get_embedding_settings, prepare_query
try:
    import numpy as np
    from sentence_transformers import SentenceTransformer
except ImportError as error:
    print(
        "ERROR: Missing retrieval dependencies. Activate your virtual environment "
        "and run: python -m pip install -r backend/requirements.txt",
        file=sys.stderr,
    )
    raise SystemExit(1) from error

# Absolute paths let imports work regardless of the current terminal folder.
PROJECT_ROOT = Path(__file__).resolve().parents[3]
ID_MAP_PATH = PROJECT_ROOT / "backend" / "index" / "id_map.json"
SCHEMES_PATH = PROJECT_ROOT / "backend" / "data" / "processed" / "schemes.json"
MODEL_SETTINGS = get_embedding_settings(PROJECT_ROOT)
MODEL_KEY = MODEL_SETTINGS["model_key"]
MODEL_NAME = MODEL_SETTINGS["model_name"]
INDEX_PATH = MODEL_SETTINGS["index_path"]
# The first call fills this dictionary; later calls reuse the same objects.
loaded_resources = None


def load_index():
    global loaded_resources
    if loaded_resources is not None:
        return loaded_resources
    required_paths = [INDEX_PATH, ID_MAP_PATH, SCHEMES_PATH]
    missing_paths = []
    for required_path in required_paths:
        if not required_path.exists():
            missing_paths.append(str(required_path))

    if missing_paths:
        missing_text = "\n".join(missing_paths)
        raise FileNotFoundError(
            f"Required retrieval files are missing:\n{missing_text}\n"
            "Run: python backend/scripts/build_index.py"
        )

    print(f"Loading embedding model: {MODEL_NAME}", flush=True)
    try:
        # Prefer the downloaded copy so an offline laptop skips network checks.
        embedding_model = SentenceTransformer(MODEL_NAME, local_files_only=True)
    except Exception:
        try:
            embedding_model = SentenceTransformer(MODEL_NAME)
        except Exception as error:
            raise RuntimeError(
                "Could not load the embedding model. The first run needs internet "
                "to download it from Hugging Face. Check your connection and retry."
            ) from error

    # Importing FAISS after MuRIL avoids a thread runtime conflict on macOS.
    import faiss
    try:
        index = faiss.read_index(str(INDEX_PATH))
        with ID_MAP_PATH.open("r", encoding="utf-8") as id_map_file:
            id_map = json.load(id_map_file)
        with SCHEMES_PATH.open("r", encoding="utf-8") as schemes_file:
            schemes_list = json.load(schemes_file)
    except (OSError, ValueError, json.JSONDecodeError) as error:
        raise RuntimeError(
            "Could not read the retrieval files. Rebuild them with: "
            "python backend/scripts/build_index.py"
        ) from error

    schemes_by_id = {}
    for scheme in schemes_list:
        schemes_by_id[scheme["scheme_id"]] = scheme
    if index.ntotal != len(id_map):
        raise ValueError(
            "The FAISS index and id_map.json have different sizes. "
            "Run: python backend/scripts/build_index.py"
        )

    if embedding_model.get_embedding_dimension() != index.d:
        raise ValueError(
            "The embedding model dimension does not match the FAISS index. "
            "Run: python backend/scripts/build_index.py"
        )

    loaded_resources = {
        "index": index,
        "id_map": id_map,
        "schemes_by_id": schemes_by_id,
        "embedding_model": embedding_model,
        "faiss": faiss,
    }
    return loaded_resources


def search_schemes(query: str, top_k: int = 5) -> list:
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query must be a non-empty string.")
    if not isinstance(top_k, int) or top_k < 1:
        raise ValueError("top_k must be a positive integer.")

    resources = load_index()
    embedding_model = resources["embedding_model"]
    index = resources["index"]
    prepared_query = prepare_query(query.strip(), MODEL_KEY)
    query_embedding = embedding_model.encode([prepared_query], convert_to_numpy=True)
    query_embedding = np.asarray(query_embedding, dtype="float32")

    # The index vectors were normalized, so the query must be normalized too.
    resources["faiss"].normalize_L2(query_embedding)
    result_count = min(top_k, index.ntotal)
    scores, row_numbers = index.search(query_embedding, result_count)

    search_results = []
    for result_position, row_number in enumerate(row_numbers[0]):
        scheme_id = resources["id_map"][str(int(row_number))]
        scheme = resources["schemes_by_id"][scheme_id]
        search_results.append(
            {
                "scheme_id": scheme_id,
                "name": scheme["name"],
                "description": scheme["description"],
                "eligibility_text": scheme["eligibility_text"],
                "url": scheme["url"],
                "similarity_score": float(scores[0][result_position]),
            }
        )
    return search_results

def main():
    if len(sys.argv) < 2:
        print(
            'Usage: python -m backend.app.services.retrieval "your question"',
            file=sys.stderr,
        )
        raise SystemExit(1)
    query = " ".join(sys.argv[1:]).strip()
    try:
        results = search_schemes(query)
    except (FileNotFoundError, RuntimeError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        raise SystemExit(1)
    print(f"\nQuery: {query}")
    print("Top 5 matching schemes:")
    for rank, result in enumerate(results, start=1):
        print(f"{rank}. {result['name']} (score: {result['similarity_score']:.4f})")

if __name__ == "__main__":
    main()
