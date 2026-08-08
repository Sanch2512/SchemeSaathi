import json
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
QUERIES_PATH = PROJECT_ROOT / "backend" / "eval" / "test_queries.json"
RESULTS_PATH = PROJECT_ROOT / "backend" / "eval" / "results" / "results.json"
SCHEMES_PATH = PROJECT_ROOT / "backend" / "data" / "processed" / "schemes.json"
AUDIT_PATH = PROJECT_ROOT / "backend" / "eval" / "results" / "audit.md"


def load_json_file(file_path):
    if not file_path.exists():
        raise FileNotFoundError(f"Required file not found: {file_path}")

    try:
        with file_path.open("r", encoding="utf-8") as input_file:
            return json.load(input_file)
    except json.JSONDecodeError as error:
        raise ValueError(f"Invalid JSON in {file_path}: {error}") from error


def markdown_text(value):
    # Escaping pipes prevents scheme names from breaking Markdown formatting.
    return str(value).replace("|", "\\|").replace("\n", " ")


def build_expected_lines(expected_ids, schemes_by_id):
    expected_lines = []
    for scheme_id in expected_ids:
        if scheme_id not in schemes_by_id:
            raise ValueError(f"Unknown expected scheme ID: {scheme_id}")
        scheme_name = schemes_by_id[scheme_id]["name"]
        expected_lines.append(f"`{scheme_id}` — {markdown_text(scheme_name)}")
    return expected_lines


def build_returned_lines(retrieved_schemes):
    returned_lines = []
    for scheme in retrieved_schemes:
        returned_lines.append(
            f"{scheme['rank']}. `{scheme['scheme_id']}` — "
            f"{markdown_text(scheme['name'])} ({scheme['similarity_score']:.4f})"
        )
    return returned_lines


def write_audit(test_queries, saved_results, schemes_list):
    queries_by_id = {query["query_id"]: query for query in test_queries}
    schemes_by_id = {scheme["scheme_id"]: scheme for scheme in schemes_list}
    failed_results = [
        result for result in saved_results["queries"] if not result["top_3_hit"]
    ]

    audit_lines = [
        "# Phase 5 Top-3 Failure Audit",
        "",
        "This file displays the frozen labels and saved retrieval output.",
        "It does not change labels, recalculate scores, or judge relevance.",
        "",
        "For each query, mark **(a)** for a retrieval miss or **(b)** for a labeling gap.",
        "",
    ]

    for result in failed_results:
        query_id = result["query_id"]
        if query_id not in queries_by_id:
            raise ValueError(f"Result has unknown query ID: {query_id}")

        test_query = queries_by_id[query_id]
        if test_query["expected_scheme_ids"] != result["expected_scheme_ids"]:
            raise ValueError(
                f"Expected IDs differ between query and results for query {query_id}."
            )

        expected_lines = build_expected_lines(
            test_query["expected_scheme_ids"], schemes_by_id
        )
        returned_lines = build_returned_lines(result["retrieved_schemes"])

        print(f"\nQuery {query_id} | Language: {test_query['language']}")
        print(test_query["query"])
        print("Expected schemes:")
        for expected_line in expected_lines:
            print(f"  {expected_line}")
        print("Actual top 5:")
        for returned_line in returned_lines:
            print(f"  {returned_line}")

        expected_markdown = "<br>".join(expected_lines)
        returned_markdown = "<br>".join(returned_lines)
        audit_lines.append(f"## Query {query_id}")
        audit_lines.append(
            f"**Language:** {test_query['language']}<br>"
            f"**Query:** {markdown_text(test_query['query'])}<br>"
            f"**Expected labels:**<br>{expected_markdown}<br>"
            f"**Actual top 5:**<br>{returned_markdown}<br>"
            "**Verdict:** ☐ (a) retrieval miss &nbsp; ☐ (b) labeling gap<br>"
            "**Notes:**"
        )
        audit_lines.append("")

    AUDIT_PATH.parent.mkdir(parents=True, exist_ok=True)
    AUDIT_PATH.write_text("\n".join(audit_lines), encoding="utf-8")
    print(f"\nAudit written to: {AUDIT_PATH}")


def main():
    try:
        test_queries = load_json_file(QUERIES_PATH)
        saved_results = load_json_file(RESULTS_PATH)
        schemes_list = load_json_file(SCHEMES_PATH)
        write_audit(test_queries, saved_results, schemes_list)
    except (FileNotFoundError, OSError, TypeError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
