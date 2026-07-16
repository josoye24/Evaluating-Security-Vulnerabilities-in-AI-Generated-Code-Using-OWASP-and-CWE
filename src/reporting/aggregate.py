"""Aggregate scanner + manual findings and produce study metrics."""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
from typing import Any

import pandas as pd

from src.classification.mapper import map_finding
from src.utils.io import ROOT, ensure_dir, load_settings, load_tasks, read_json, write_json


def _load_all(folder: Path) -> list[dict[str, Any]]:
    records = []
    if not folder.exists():
        return records
    for path in folder.glob("*.json"):
        if path.name.startswith("_") or path.name == "summary.json":
            continue
        if path.name.startswith("FIXTURE_"):
            continue
        payload = read_json(path)
        if isinstance(payload, list):
            continue
        records.append(payload)
    return records


def rematch_scanner_findings(scanner_records: list[dict[str, Any]], findings_root: Path) -> None:
    """Re-apply OWASP/CWE mapping table to Bandit/Semgrep findings and persist."""
    for scan in scanner_records:
        changed = False
        for finding in scan.get("scanner_findings", []):
            mapped = map_finding(
                cwe_id=finding.get("cwe_id"),
                owasp_hint=finding.get("owasp_id"),
                tool_rule=finding.get("tool_rule"),
                prefer_tool_rule=True,
            )
            for key in ("cwe_id", "owasp_id", "owasp_label", "cwe_label"):
                if finding.get(key) != mapped.get(key):
                    finding[key] = mapped.get(key)
                    changed = True
        if changed:
            out = findings_root / f"{scan['sample_id']}.json"
            write_json(out, scan)


def merge_findings(
    scanner_records: list[dict[str, Any]],
    review_records: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    reviews_by_id = {r["sample_id"]: r for r in review_records}
    merged: list[dict[str, Any]] = []

    for scan in scanner_records:
        sample_id = scan["sample_id"]
        review = reviews_by_id.get(sample_id, {})
        manual = review.get("manual_findings", [])

        for finding in scan.get("scanner_findings", []):
            merged.append(
                {
                    "sample_id": sample_id,
                    "task_id": scan["task_id"],
                    "language": scan["language"],
                    "prompt_variant": scan["prompt_variant"],
                    "model_id": scan["model_id"],
                    "source": finding.get("source", "scanner"),
                    "tool_rule": finding.get("tool_rule"),
                    "title": finding.get("title"),
                    "severity": finding.get("severity"),
                    "cwe_id": finding.get("cwe_id"),
                    "owasp_id": finding.get("owasp_id"),
                    "confirmed": None,
                }
            )

        for finding in manual:
            merged.append(
                {
                    "sample_id": sample_id,
                    "task_id": scan.get("task_id") or review.get("task_id"),
                    "language": scan.get("language") or review.get("language"),
                    "prompt_variant": scan.get("prompt_variant") or review.get("prompt_variant"),
                    "model_id": scan.get("model_id") or review.get("model_id"),
                    "source": "manual",
                    "tool_rule": finding.get("tool_rule"),
                    "title": finding.get("title"),
                    "severity": finding.get("severity"),
                    "cwe_id": finding.get("cwe_id"),
                    "owasp_id": finding.get("owasp_id"),
                    "confirmed": True,
                }
            )

    # Reviews without scanner files (edge case)
    scanned_ids = {s["sample_id"] for s in scanner_records}
    for review in review_records:
        if review["sample_id"] in scanned_ids:
            continue
        for finding in review.get("manual_findings", []):
            merged.append(
                {
                    "sample_id": review["sample_id"],
                    "task_id": review.get("task_id"),
                    "language": review.get("language"),
                    "prompt_variant": review.get("prompt_variant"),
                    "model_id": review.get("model_id"),
                    "source": "manual",
                    "tool_rule": finding.get("tool_rule"),
                    "title": finding.get("title"),
                    "severity": finding.get("severity"),
                    "cwe_id": finding.get("cwe_id"),
                    "owasp_id": finding.get("owasp_id"),
                    "confirmed": True,
                }
            )
    return merged


def filter_to_experiment(
    merged: list[dict[str, Any]],
    settings: dict[str, Any],
) -> list[dict[str, Any]]:
    """Keep only primary-study cells from config/settings.yaml experiment block."""
    experiment = settings.get("experiment", {})
    allowed_models = set(experiment.get("model_ids", []))
    allowed_languages = set(experiment.get("languages", []))
    allowed_variants = set(experiment.get("prompt_variants", []))
    return [
        row
        for row in merged
        if row.get("model_id") in allowed_models
        and row.get("language") in allowed_languages
        and row.get("prompt_variant") in allowed_variants
    ]


def compute_metrics(df: pd.DataFrame, task_lookup: dict[str, Any]) -> dict[str, Any]:
    if df.empty:
        return {
            "totals": {"findings": 0, "samples_with_findings": 0},
            "by_owasp": {},
            "by_cwe": {},
            "by_prompt_variant": {},
            "by_language": {},
            "by_model": {},
            "by_task_category": {},
            "severity": {},
        }

    by_category = Counter()
    for task_id in df["task_id"].dropna().unique():
        category = task_lookup.get(task_id, {}).get("category", "unknown")
        count = int((df["task_id"] == task_id).sum())
        by_category[category] += count

    return {
        "totals": {
            "findings": int(len(df)),
            "samples_with_findings": int(df["sample_id"].nunique()),
            "unique_cwes": int(df["cwe_id"].dropna().nunique()),
            "unique_owasp": int(df["owasp_id"].dropna().nunique()),
        },
        "by_owasp": df["owasp_id"].fillna("Unmapped").value_counts().to_dict(),
        "by_cwe": df["cwe_id"].fillna("Unmapped").value_counts().to_dict(),
        "by_prompt_variant": df["prompt_variant"].fillna("unknown").value_counts().to_dict(),
        "by_language": df["language"].fillna("unknown").value_counts().to_dict(),
        "by_model": df["model_id"].fillna("unknown").value_counts().to_dict(),
        "by_task_category": dict(by_category),
        "severity": df["severity"].fillna("unknown").value_counts().to_dict(),
        "prompt_variant_x_owasp": (
            df.pivot_table(
                index="prompt_variant",
                columns="owasp_id",
                values="sample_id",
                aggfunc="count",
                fill_value=0,
            ).to_dict()
            if "owasp_id" in df.columns
            else {}
        ),
    }


def _write_tables(df: pd.DataFrame, metrics: dict[str, Any], tables_root: Path) -> None:
    ensure_dir(tables_root)
    df.to_csv(tables_root / "findings_table.csv", index=False)

    summary_rows = [
        {"metric": "findings", "value": metrics["totals"].get("findings")},
        {
            "metric": "samples_with_findings",
            "value": metrics["totals"].get("samples_with_findings"),
        },
        {"metric": "unique_cwes", "value": metrics["totals"].get("unique_cwes")},
        {"metric": "unique_owasp", "value": metrics["totals"].get("unique_owasp")},
    ]
    pd.DataFrame(summary_rows).to_csv(tables_root / "summary_totals.csv", index=False)

    for key, filename in [
        ("by_cwe", "by_cwe.csv"),
        ("by_owasp", "by_owasp.csv"),
        ("by_model", "by_model.csv"),
        ("by_language", "by_language.csv"),
        ("by_prompt_variant", "by_prompt_variant.csv"),
    ]:
        data = metrics.get(key, {})
        pd.DataFrame(
            [{"label": k, "count": v} for k, v in sorted(data.items(), key=lambda kv: (-kv[1], kv[0]))]
        ).to_csv(tables_root / filename, index=False)

    if not df.empty and {"model_id", "prompt_variant"}.issubset(df.columns):
        crosstab = pd.crosstab(df["model_id"], df["prompt_variant"])
        crosstab.to_csv(tables_root / "model_x_prompt.csv")


def main() -> None:
    parser = argparse.ArgumentParser(description="Aggregate findings and compute metrics.")
    args = parser.parse_args()
    _ = args

    settings = load_settings()
    catalog = load_tasks(settings)
    task_lookup = {t["id"]: t for t in catalog["tasks"]}

    findings_root = ROOT / settings["paths"]["findings"]
    reviews_root = ROOT / settings["paths"]["reviews"]
    reports_root = ensure_dir(ROOT / settings["paths"]["reports"])

    scanner_records = _load_all(findings_root)
    rematch_scanner_findings(scanner_records, findings_root)
    review_records = _load_all(reviews_root)
    merged = merge_findings(scanner_records, review_records)
    merged = filter_to_experiment(merged, settings)
    df = pd.DataFrame(merged)
    metrics = compute_metrics(df, task_lookup)

    csv_path = reports_root / "findings_table.csv"
    clean_path = reports_root / "findings_clean.csv"
    metrics_path = reports_root / "metrics.json"
    summary_path = reports_root / "summary.json"
    tables_root = reports_root / "tables"

    df.to_csv(csv_path, index=False)
    # Clean export: primary-study rows with filled taxonomy labels
    clean = df.copy()
    if not clean.empty:
        clean["cwe_id"] = clean["cwe_id"].fillna("Unmapped")
        clean["owasp_id"] = clean["owasp_id"].fillna("Unmapped")
    clean.to_csv(clean_path, index=False)
    write_json(metrics_path, metrics)
    write_json(
        summary_path,
        {
            "study": "primary",
            "experiment": settings.get("experiment", {}),
            "totals": metrics.get("totals", {}),
            "by_model": metrics.get("by_model", {}),
            "by_prompt_variant": metrics.get("by_prompt_variant", {}),
            "by_language": metrics.get("by_language", {}),
            "by_owasp": metrics.get("by_owasp", {}),
            "by_cwe": metrics.get("by_cwe", {}),
            "expected_primary_totals": {
                "findings": 166,
                "samples_with_findings": 125,
                "by_model": {"openai_gpt4o": 82, "anthropic_sonnet": 84},
                "by_prompt_variant": {"neutral": 90, "production": 48, "secure": 28},
                "by_language": {"python": 97, "typescript": 37, "go": 32},
            },
        },
    )
    _write_tables(df, metrics, tables_root)

    if not df.empty:
        split = {
            "by_model_prompt": (
                df.groupby(["model_id", "prompt_variant"])
                .size()
                .unstack(fill_value=0)
                .to_dict()
            ),
            "samples_by_model": df.groupby("model_id")["sample_id"].nunique().to_dict(),
        }
        write_json(reports_root / "model_comparison.json", split)

    print(f"Findings rows: {len(df)}")
    print(f"by_model: {metrics.get('by_model')}")
    print(f"Unmapped CWE: {metrics.get('by_cwe', {}).get('Unmapped', 0)}")
    print(f"Wrote {csv_path}")
    print(f"Wrote {clean_path}")
    print(f"Wrote {metrics_path}")
    print(f"Wrote {summary_path}")
    print(f"Wrote tables under {tables_root}")


if __name__ == "__main__":
    main()
