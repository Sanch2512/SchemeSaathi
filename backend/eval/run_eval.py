import json
import sys
from pathlib import Path


# The project root must be importable when this file is run as a script.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.services.retrieval import search_schemes
from backend.eval.eval_output import (
    REPORT_PATH,
    RESULTS_PATH,
    print_summary,
    save_results,
    write_report,
)


QUERIES_PATH = PROJECT_ROOT / "backend" / "eval" / "test_queries.json"
SCHEMES_PATH = PROJECT_ROOT / "backend" / "data" / "processed" / "schemes.json"


def load_json_file(file_path):
    if not file_path.exists():
        raise FileNotFoundError(f"Required file not found: {file_path}")

    try:
        with file_path.open("r", encoding="utf-8") as input_file:
            return json.load(input_file)
    except json.JSONDecodeError as error:
        raise ValueError(f"Invalid JSON in {file_path}: {error}") from error


def validate_queries(test_queries):
    if not isinstance(test_queries, list) or not test_queries:
        raise ValueError("test_queries.json must contain a non-empty list.")

    schemes_list = load_json_file(SCHEMES_PATH)
    available_scheme_ids = {scheme["scheme_id"] for scheme in schemes_list}

    for test_query in test_queries:
        required_fields = {"query_id", "query", "language", "expected_scheme_ids"}
        if set(test_query) != required_fields:
            raise ValueError(
                f"Query {test_query.get('query_id')} does not have the expected fields."
            )
        unknown_ids = set(test_query["expected_scheme_ids"]) - available_scheme_ids
        if unknown_ids:
            unknown_text = ", ".join(sorted(unknown_ids))
            raise ValueError(
                f"Query {test_query['query_id']} has unknown scheme IDs: {unknown_text}"
            )


def evaluate_queries(test_queries):
    labelled_queries = []
    for test_query in test_queries:
        if test_query["expected_scheme_ids"]:
            labelled_queries.append(test_query)

    unlabelled_count = len(test_queries) - len(labelled_queries)
    if unlabelled_count:
        print(f"WARNING: Skipping {unlabelled_count} unlabelled queries.")
    else:
        print("Unlabelled queries skipped: 0")

    if not labelled_queries:
        raise ValueError("No labelled queries found. Add expected_scheme_ids first.")

    evaluation_results = []
    for position, test_query in enumerate(labelled_queries, start=1):
        print(f"Evaluating {position}/{len(labelled_queries)}...")
        retrieved_schemes = search_schemes(test_query["query"], top_k=5)
        retrieved_ids = [scheme["scheme_id"] for scheme in retrieved_schemes]
        expected_ids = set(test_query["expected_scheme_ids"])

        top_1_hit = bool(expected_ids.intersection(retrieved_ids[:1]))
        top_3_hit = bool(expected_ids.intersection(retrieved_ids[:3]))
        top_5_hit = bool(expected_ids.intersection(retrieved_ids[:5]))

        compact_schemes = []
        for rank, scheme in enumerate(retrieved_schemes, start=1):
            compact_schemes.append(
                {
                    "rank": rank,
                    "scheme_id": scheme["scheme_id"],
                    "name": scheme["name"],
                    "similarity_score": scheme["similarity_score"],
                    "url": scheme["url"],
                }
            )

        evaluation_results.append(
            {
                "query_id": test_query["query_id"],
                "query": test_query["query"],
                "language": test_query["language"],
                "expected_scheme_ids": test_query["expected_scheme_ids"],
                "retrieved_schemes": compact_schemes,
                "top_1_hit": top_1_hit,
                "top_3_hit": top_3_hit,
                "top_5_hit": top_5_hit,
            }
        )

    return evaluation_results, unlabelled_count


def calculate_metrics(evaluation_results):
    total = len(evaluation_results)
    metrics = {}
    for top_k in (1, 3, 5):
        hits = sum(result[f"top_{top_k}_hit"] for result in evaluation_results)
        metrics[f"top_{top_k}"] = {
            "hits": hits,
            "total": total,
            "accuracy": round((hits / total) * 100, 2),
        }
    return metrics


def main():
    try:
        test_queries = load_json_file(QUERIES_PATH)
        validate_queries(test_queries)
        evaluation_results, unlabelled_count = evaluate_queries(test_queries)
        metrics = calculate_metrics(evaluation_results)
        print_summary(metrics)
        save_results(evaluation_results, metrics, unlabelled_count)
        write_report(evaluation_results, metrics)
        print(f"Detailed results saved to: {RESULTS_PATH}")
        print(f"Markdown report saved to: {REPORT_PATH}")
    except (FileNotFoundError, OSError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
