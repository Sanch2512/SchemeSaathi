import json
import sys
import time
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.services.embedding_settings import get_embedding_settings
from backend.app.services.retrieval import load_index, search_schemes

QUERIES_PATH = PROJECT_ROOT / "backend" / "eval" / "test_queries.json"
WARM_UP_COUNT = 5
REPEAT_COUNT = 3


def main():
    test_queries = json.loads(QUERIES_PATH.read_text(encoding="utf-8"))
    settings = get_embedding_settings(PROJECT_ROOT)

    load_start = time.perf_counter()
    load_index()
    load_seconds = time.perf_counter() - load_start

    # Warm-up queries prevent one-time CPU setup from distorting the comparison.
    for test_query in test_queries[:WARM_UP_COUNT]:
        search_schemes(test_query["query"], top_k=5)

    search_start = time.perf_counter()
    for repeat_number in range(REPEAT_COUNT):
        for test_query in test_queries:
            search_schemes(test_query["query"], top_k=5)
    search_seconds = time.perf_counter() - search_start
    measured_count = len(test_queries) * REPEAT_COUNT
    average_milliseconds = search_seconds * 1000 / measured_count

    print(f"Model key: {settings['model_key']}")
    print(f"Model load time: {load_seconds:.2f} seconds")
    print(f"Warm-up queries: {WARM_UP_COUNT}")
    print(f"Timed searches: {measured_count}")
    print(f"Average query latency: {average_milliseconds:.2f} ms")


if __name__ == "__main__":
    main()
