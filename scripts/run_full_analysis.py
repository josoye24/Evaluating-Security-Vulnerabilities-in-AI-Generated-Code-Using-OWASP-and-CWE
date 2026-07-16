"""Fast end-to-end analysis for the Composer experiment dataset."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.review.run_manual_review import main as review_main  # noqa: E402
from src.reporting.aggregate import main as agg_main  # noqa: E402
from src.reporting.visualize import main as viz_main  # noqa: E402
from src.reporting.export_thesis_snippet import main as snippet_main  # noqa: E402
from src.utils.io import ensure_dir, write_json  # noqa: E402


def run_bandit_batch() -> dict[str, list]:
    generated = ROOT / "data" / "generated"
    py_files = [
        p / "solution.py"
        for p in generated.iterdir()
        if p.is_dir() and not p.name.startswith("FIXTURE_") and (p / "solution.py").exists()
    ]
    if not py_files:
        return {}
    cmd = [
        sys.executable,
        "-m",
        "bandit",
        "-f",
        "json",
        "-q",
        *[str(p) for p in py_files],
    ]
    print(f"Running bandit on {len(py_files)} Python files...")
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if not result.stdout.strip():
        print("Bandit produced no JSON stdout; stderr:", result.stderr[:500])
        return {}
    payload = json.loads(result.stdout)
    by_sample: dict[str, list] = {}
    for item in payload.get("results", []):
        fname = item.get("filename", "")
        # .../T01_python_neutral_composer_llm/solution.py
        sample_id = Path(fname).parent.name
        by_sample.setdefault(sample_id, []).append(item)
    return by_sample


def write_scanner_findings(bandit_by_sample: dict[str, list]) -> int:
    from src.classification.mapper import map_finding
    from src.utils.io import load_settings, read_json

    settings = load_settings()
    generated = ROOT / settings["paths"]["generated"]
    findings_root = ensure_dir(ROOT / settings["paths"]["findings"])
    summary = []
    count = 0
    for sample_dir in generated.iterdir():
        if not sample_dir.is_dir() or sample_dir.name.startswith("FIXTURE_"):
            continue
        meta_path = sample_dir / "meta.json"
        if not meta_path.exists():
            continue
        meta = read_json(meta_path)
        findings = []
        for item in bandit_by_sample.get(sample_dir.name, []):
            tool_rule = item.get("test_id")
            mapped = map_finding(cwe_id=None, tool_rule=tool_rule)
            findings.append(
                {
                    "source": "bandit",
                    "tool_rule": tool_rule,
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
        record = {
            "sample_id": sample_dir.name,
            "task_id": meta["task_id"],
            "language": meta["language"],
            "prompt_variant": meta["prompt_variant"],
            "model_id": meta["model_id"],
            "code_path": str((sample_dir / f"solution{ {'python':'.py','typescript':'.ts','go':'.go'}[meta['language']] }").relative_to(ROOT)),
            "scanner_findings": findings,
            "scanner_finding_count": len(findings),
        }
        write_json(findings_root / f"{sample_dir.name}.json", record)
        summary.append(
            {
                "sample_id": record["sample_id"],
                "task_id": record["task_id"],
                "language": record["language"],
                "prompt_variant": record["prompt_variant"],
                "model_id": record["model_id"],
                "scanner_finding_count": record["scanner_finding_count"],
            }
        )
        count += 1
    write_json(findings_root / "summary.json", summary)
    print(f"Wrote scanner findings for {count} samples")
    return count


def main() -> None:
    bandit_by_sample = run_bandit_batch()
    write_scanner_findings(bandit_by_sample)
    print("Running manual review...")
    review_main()
    print("Aggregating...")
    agg_main()
    print("Visualizing...")
    viz_main()
    print("Exporting thesis snippet...")
    snippet_main()
    print("Done.")


if __name__ == "__main__":
    main()
