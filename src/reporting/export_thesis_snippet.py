"""Fill Chapter 4 placeholder tables from metrics.json into a findings snippet file.

This does not invent data. It only formats pipeline outputs for pasting into the thesis.
"""

from __future__ import annotations

from pathlib import Path

from src.utils.io import ROOT, load_settings, read_json


def main() -> None:
    settings = load_settings()
    metrics_path = ROOT / settings["paths"]["reports"] / "metrics.json"
    if not metrics_path.exists():
        raise SystemExit("Run aggregate.py first so metrics.json exists.")

    metrics = read_json(metrics_path)
    totals = metrics.get("totals", {})
    lines = [
        "# Auto-generated findings snippet",
        "",
        "## Table 5 values",
        f"- Samples with findings: {totals.get('samples_with_findings', 'n/a')}",
        f"- Total findings: {totals.get('findings', 'n/a')}",
        f"- Unique CWEs: {totals.get('unique_cwes', 'n/a')}",
        f"- Unique OWASP: {totals.get('unique_owasp', 'n/a')}",
        "",
        "## by_cwe",
    ]
    for key, value in sorted(metrics.get("by_cwe", {}).items(), key=lambda kv: (-kv[1], kv[0])):
        lines.append(f"- {key}: {value}")
    lines.append("")
    lines.append("## by_prompt_variant")
    for key, value in metrics.get("by_prompt_variant", {}).items():
        lines.append(f"- {key}: {value}")
    lines.append("")
    lines.append("## by_language")
    for key, value in metrics.get("by_language", {}).items():
        lines.append(f"- {key}: {value}")
    lines.append("")
    lines.append("## by_model")
    for key, value in metrics.get("by_model", {}).items():
        lines.append(f"- {key}: {value}")

    out = ROOT / settings["paths"]["reports"] / "findings_snippet_for_thesis.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
