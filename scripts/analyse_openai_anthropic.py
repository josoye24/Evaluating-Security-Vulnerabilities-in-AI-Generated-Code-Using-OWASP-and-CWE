"""Analyse only proposal models: OpenAI GPT-4o + Anthropic Claude Sonnet.

Excludes composer_llm from dissertation metrics while leaving those files on disk.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.classification.mapper import map_finding  # noqa: E402
from src.reporting.aggregate import main as aggregate_main  # noqa: E402
from src.review.run_manual_review import main as review_main  # noqa: E402
from src.utils.io import ensure_dir, load_settings, read_json, write_json  # noqa: E402

KEEP_MODELS = {"openai_gpt4o", "anthropic_sonnet"}


def bandit_for_models() -> None:
    settings = load_settings()
    generated = ROOT / settings["paths"]["generated"]
    findings_root = ensure_dir(ROOT / settings["paths"]["findings"])
    py_files = [
        p / "solution.py"
        for p in generated.iterdir()
        if p.is_dir()
        and any(m in p.name for m in KEEP_MODELS)
        and (p / "solution.py").exists()
    ]
    print(f"Bandit on {len(py_files)} Python files (OpenAI+Anthropic)...")
    by: dict[str, list] = {}
    if py_files:
        cmd = [sys.executable, "-m", "bandit", "-f", "json", "-q", *[str(x) for x in py_files]]
        result = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if result.stdout.strip():
            payload = json.loads(result.stdout)
            for item in payload.get("results", []):
                sid = Path(item["filename"]).parent.name
                by.setdefault(sid, []).append(item)

    for sample_dir in generated.iterdir():
        if not sample_dir.is_dir() or sample_dir.name.startswith("FIXTURE_"):
            continue
        meta_path = sample_dir / "meta.json"
        if not meta_path.exists():
            continue
        meta = read_json(meta_path)
        if meta.get("model_id") not in KEEP_MODELS:
            continue
        findings = []
        for item in by.get(sample_dir.name, []):
            mapped = map_finding(cwe_id=None, tool_rule=item.get("test_id"))
            findings.append(
                {
                    "source": "bandit",
                    "tool_rule": item.get("test_id"),
                    "title": item.get("issue_text"),
                    "severity": item.get("issue_severity"),
                    "confidence": item.get("issue_confidence"),
                    "line": item.get("line_number"),
                    "evidence_snippet": item.get("code"),
                    "cwe_id": mapped.get("cwe_id"),
                    "owasp_id": mapped.get("owasp_id"),
                    "owasp_label": mapped.get("owasp_label"),
                    "cwe_label": mapped.get("cwe_label"),
                }
            )
        ext = {"python": ".py", "typescript": ".ts", "go": ".go"}[meta["language"]]
        write_json(
            findings_root / f"{sample_dir.name}.json",
            {
                "sample_id": sample_dir.name,
                "task_id": meta["task_id"],
                "language": meta["language"],
                "prompt_variant": meta["prompt_variant"],
                "model_id": meta["model_id"],
                "code_path": str((sample_dir / f"solution{ext}").relative_to(ROOT)),
                "scanner_findings": findings,
                "scanner_finding_count": len(findings),
            },
        )


def main() -> None:
    print("Manual review (all samples; analysis will filter models)...")
    review_main()
    bandit_for_models()
    print("Aggregating primary experiment models (settings.yaml experiment.model_ids)...")
    aggregate_main()
    from src.reporting.visualize import main as viz_main
    from src.reporting.export_thesis_snippet import main as snippet_main

    viz_main()
    snippet_main()
    print("Done.")


if __name__ == "__main__":
    main()
