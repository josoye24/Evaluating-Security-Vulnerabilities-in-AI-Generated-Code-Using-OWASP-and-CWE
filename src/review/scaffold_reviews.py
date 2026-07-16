"""Create and validate manual review records for each generated sample."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.utils.io import ROOT, ensure_dir, load_settings, read_json, write_json


def load_checklist(settings: dict[str, Any]) -> dict[str, Any]:
    path = ROOT / settings["paths"]["checklist"]
    return read_json(path)


def scaffold_review(sample_id: str, meta: dict[str, Any], checklist: dict[str, Any]) -> dict[str, Any]:
    return {
        "sample_id": sample_id,
        "task_id": meta.get("task_id"),
        "language": meta.get("language"),
        "prompt_variant": meta.get("prompt_variant"),
        "model_id": meta.get("model_id"),
        "reviewer": "",
        "reviewed_at": "",
        "blinding_applied": True,
        "checklist_responses": [
            {
                "item_id": item["id"],
                "area": item["area"],
                "question": item["question"],
                "passed": None,
                "notes": "",
            }
            for item in checklist["checklist_items"]
        ],
        "manual_findings": [],
        "scanner_adjudication": [],
        "overall_notes": "",
        "second_pass_needed": False,
    }


def new_finding_template() -> dict[str, Any]:
    return {
        "finding_id": "",
        "title": "",
        "description": "",
        "evidence_snippet": "",
        "cwe_id": "",
        "owasp_id": "",
        "severity": "Medium",
        "confidence": 3,
        "checklist_item_id": "",
        "source": "manual",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Scaffold manual review JSON files.")
    parser.add_argument("--sample-id", help="Scaffold a single sample. Default: all generated samples.")
    args = parser.parse_args()

    settings = load_settings()
    checklist = load_checklist(settings)
    generated_root = ROOT / settings["paths"]["generated"]
    reviews_root = ensure_dir(ROOT / settings["paths"]["reviews"])

    sample_dirs = []
    if args.sample_id:
        sample_dirs = [generated_root / args.sample_id]
    else:
        sample_dirs = [p for p in generated_root.iterdir() if p.is_dir()]

    created = 0
    for sample_dir in sample_dirs:
        meta_path = sample_dir / "meta.json"
        if not meta_path.exists():
            continue
        meta = read_json(meta_path)
        review_path = reviews_root / f"{sample_dir.name}.json"
        if review_path.exists():
            continue
        record = scaffold_review(sample_dir.name, meta, checklist)
        write_json(review_path, record)
        created += 1

    # Keep an empty example finding template for documentation.
    write_json(reviews_root / "_finding_template.json", new_finding_template())
    print(f"Created {created} review scaffolds in {reviews_root}")


if __name__ == "__main__":
    main()
