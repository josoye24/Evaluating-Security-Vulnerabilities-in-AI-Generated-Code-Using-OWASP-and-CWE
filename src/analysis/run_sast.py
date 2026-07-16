"""Run Bandit (Python) and Semgrep across generated samples."""

from __future__ import annotations

import argparse
import json
import subprocess
import shutil
from pathlib import Path
from typing import Any

from src.classification.mapper import map_finding
from src.utils.io import ROOT, ensure_dir, load_settings, read_json, write_json


def _run(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True, check=False)


def run_bandit(code_path: Path) -> list[dict[str, Any]]:
    if shutil.which("bandit") is None:
        return []
    result = _run(["bandit", "-f", "json", "-q", str(code_path)])
    if not result.stdout.strip():
        return []
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError:
        return []

    findings = []
    for item in payload.get("results", []):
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
    return findings


def run_semgrep(code_path: Path, config: str) -> list[dict[str, Any]]:
    if shutil.which("semgrep") is None:
        return []
    result = _run(
        [
            "semgrep",
            "scan",
            "--config",
            config,
            "--json",
            "--quiet",
            str(code_path),
        ]
    )
    if not result.stdout.strip():
        return []
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError:
        return []

    findings = []
    for item in payload.get("results", []):
        tool_rule = item.get("check_id")
        extra = item.get("extra", {})
        metadata = extra.get("metadata", {})
        cwe_meta = metadata.get("cwe")
        cwe_id = None
        if isinstance(cwe_meta, list) and cwe_meta:
            raw = str(cwe_meta[0])
            cwe_id = raw.split(":")[0].strip() if ":" in raw else raw
            if cwe_id and not cwe_id.upper().startswith("CWE-"):
                cwe_id = f"CWE-{cwe_id}" if cwe_id.isdigit() else cwe_id
        elif isinstance(cwe_meta, str):
            cwe_id = cwe_meta.split(":")[0].strip()

        mapped = map_finding(cwe_id=cwe_id, tool_rule=tool_rule)
        findings.append(
            {
                "source": "semgrep",
                "tool_rule": tool_rule,
                "title": extra.get("message") or tool_rule,
                "severity": extra.get("severity"),
                "confidence": metadata.get("confidence"),
                "line": item.get("start", {}).get("line"),
                "evidence_snippet": extra.get("lines"),
                "cwe_id": mapped.get("cwe_id"),
                "owasp_id": mapped.get("owasp_id"),
                "owasp_label": mapped.get("owasp_label"),
                "cwe_label": mapped.get("cwe_label"),
            }
        )
    return findings


def analyse_sample(sample_dir: Path, settings: dict[str, Any]) -> dict[str, Any]:
    meta = read_json(sample_dir / "meta.json")
    language = meta["language"]
    extension = {
        "python": ".py",
        "typescript": ".ts",
        "go": ".go",
    }[language]
    code_path = sample_dir / f"solution{extension}"
    findings: list[dict[str, Any]] = []

    if language == "python":
        findings.extend(run_bandit(code_path))

    semgrep_config = settings["analysis"]["semgrep_config"]
    findings.extend(run_semgrep(code_path, semgrep_config))

    return {
        "sample_id": sample_dir.name,
        "task_id": meta["task_id"],
        "language": language,
        "prompt_variant": meta["prompt_variant"],
        "model_id": meta["model_id"],
        "code_path": str(code_path.relative_to(ROOT)),
        "scanner_findings": findings,
        "scanner_finding_count": len(findings),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run static analysis on generated samples.")
    parser.add_argument("--sample-id", help="Analyse one sample only.")
    args = parser.parse_args()

    settings = load_settings()
    generated_root = ROOT / settings["paths"]["generated"]
    findings_root = ensure_dir(ROOT / settings["paths"]["findings"])

    if args.sample_id:
        sample_dirs = [generated_root / args.sample_id]
    else:
        sample_dirs = [p for p in generated_root.iterdir() if p.is_dir()]

    summary = []
    for sample_dir in sample_dirs:
        if not (sample_dir / "meta.json").exists():
            continue
        if sample_dir.name.startswith("FIXTURE_"):
            print(f"Skipping fixture sample {sample_dir.name}")
            continue
        print(f"Scanning {sample_dir.name} ...")
        record = analyse_sample(sample_dir, settings)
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

    write_json(findings_root / "summary.json", summary)
    print(f"Wrote scanner findings for {len(summary)} samples")


if __name__ == "__main__":
    main()
