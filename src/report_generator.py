from __future__ import annotations

from pathlib import Path

from evaluation.metrics import accuracy, error_counts


def write_markdown_report(output_dir: Path, experiment_id: str, events: list[object]) -> Path:
    path = output_dir / f"{experiment_id}_report.md"
    rows = [event.model_dump() if hasattr(event, "model_dump") else event for event in events]
    by_student = sorted({row.get("student_id") for row in rows if row.get("student_id")})

    lines = [
        f"# Experiment Report: {experiment_id}",
        "",
        "## Summary",
        "",
        f"- Total events: {len(rows)}",
        f"- Student answer accuracy: {accuracy(rows):.2%}",
        f"- Error counts: {error_counts(rows)}",
        "",
        "## Student Results",
        "",
    ]

    for student_id in by_student:
        student_rows = [row for row in rows if row.get("student_id") == student_id]
        lines.extend([
            f"### {student_id}",
            "",
            f"- Accuracy: {accuracy(student_rows):.2%}",
            f"- Errors: {error_counts(student_rows)}",
            "",
        ])

    path.write_text("\n".join(lines), encoding="utf-8")
    return path

