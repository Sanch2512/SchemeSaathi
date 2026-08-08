import json
import os
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
RESULTS_DIR = PROJECT_ROOT / "backend" / "eval" / "results"
RESULT_NAME = os.environ.get("SCHEMESAATHI_RESULT_NAME", "").strip()
if RESULT_NAME:
    RESULTS_PATH = RESULTS_DIR / f"{RESULT_NAME}_results.json"
    REPORT_PATH = RESULTS_DIR / f"{RESULT_NAME}_report.md"
else:
    RESULTS_PATH = RESULTS_DIR / "results.json"
    REPORT_PATH = RESULTS_DIR / "eval_report.md"


def print_summary(metrics):
    print("\nEvaluation summary")
    print("+--------+---------+----------+")
    print("| Metric | Hits    | Accuracy |")
    print("+--------+---------+----------+")
    for label in ("top_1", "top_3", "top_5"):
        values = metrics[label]
        metric_name = label.replace("_", "-").title()
        hits_text = f"{values['hits']}/{values['total']}"
        print(f"| {metric_name:<6} | {hits_text:<7} | {values['accuracy']:>7.2f}% |")
    print("+--------+---------+----------+")


def save_results(evaluation_results, metrics, unlabelled_count):
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    # One query per line keeps this generated data file below the project line limit.
    with RESULTS_PATH.open("w", encoding="utf-8") as results_file:
        results_file.write("{\n")
        results_file.write(f'  "evaluated_queries": {len(evaluation_results)},\n')
        results_file.write(f'  "unlabelled_queries": {unlabelled_count},\n')
        results_file.write(f'  "metrics": {json.dumps(metrics)},\n')
        results_file.write('  "queries": [\n')
        for position, result in enumerate(evaluation_results):
            comma = "," if position < len(evaluation_results) - 1 else ""
            result_text = json.dumps(result, ensure_ascii=False)
            results_file.write(f"    {result_text}{comma}\n")
        results_file.write("  ]\n}\n")


def write_report(evaluation_results, metrics):
    report_lines = ["# SchemeSaathi Evaluation Report", "", "## Summary", ""]
    report_lines.extend(["| Metric | Hits | Accuracy |", "|---|---:|---:|"])
    for label in ("top_1", "top_3", "top_5"):
        values = metrics[label]
        name = label.replace("_", "-").title()
        report_lines.append(
            f"| {name} | {values['hits']}/{values['total']} "
            f"| {values['accuracy']:.2f}% |"
        )

    report_lines.extend(
        [
            "",
            "## Failed queries",
            "",
            "A failure below means no expected scheme appeared in the top 3.",
            "",
            "| ID | Language | Query | Expected IDs | Retrieved top-3 IDs | Top-5 hit |",
            "|---:|---|---|---|---|---|",
        ]
    )
    failed_results = [result for result in evaluation_results if not result["top_3_hit"]]
    for result in failed_results:
        expected = ", ".join(result["expected_scheme_ids"])
        retrieved = ", ".join(
            scheme["scheme_id"] for scheme in result["retrieved_schemes"][:3]
        )
        report_lines.append(
            f"| {result['query_id']} | {result['language']} | {result['query']} "
            f"| {expected} | {retrieved} | {result['top_5_hit']} |"
        )

    REPORT_PATH.write_text("\n".join(report_lines) + "\n", encoding="utf-8")
