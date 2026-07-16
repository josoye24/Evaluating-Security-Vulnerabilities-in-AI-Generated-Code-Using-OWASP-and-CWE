"""OWASP Top 10:2025 and CWE mapping helpers."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from src.utils.io import ROOT, load_settings

MAPPINGS_PATH = ROOT / "src" / "classification" / "owasp_cwe_mappings.json"


def load_mappings() -> dict[str, Any]:
    with MAPPINGS_PATH.open(encoding="utf-8") as handle:
        return json.load(handle)


def _normalise_tool_rule(tool_rule: str | None) -> str | None:
    """Normalise Bandit/Semgrep rule ids for lookup (e.g. b404 -> B404)."""
    if not tool_rule:
        return None
    rule = str(tool_rule).strip()
    if len(rule) >= 2 and rule[0].upper() == "B" and rule[1:].isdigit():
        return f"B{rule[1:]}"
    return rule


def map_finding(
    *,
    cwe_id: str | None,
    owasp_hint: str | None = None,
    tool_rule: str | None = None,
    prefer_tool_rule: bool = False,
) -> dict[str, Any]:
    mappings = load_mappings()
    cwe_table = mappings["cwe_to_owasp"]
    rule_hints = mappings.get("tool_rule_hints", {})
    normalised_rule = _normalise_tool_rule(tool_rule)

    owasp = owasp_hint
    hint = rule_hints.get(normalised_rule or "", {}) if normalised_rule else {}
    if hint and (prefer_tool_rule or not owasp or not cwe_id):
        owasp = hint.get("owasp") or owasp
        cwe_id = hint.get("cwe") or cwe_id

    if not owasp and cwe_id and cwe_id in cwe_table:
        owasp = cwe_table[cwe_id]

    return {
        "cwe_id": cwe_id,
        "owasp_id": owasp,
        "owasp_label": mappings["owasp_labels"].get(owasp, owasp),
        "cwe_label": mappings["cwe_labels"].get(cwe_id, cwe_id),
    }


def enrich_with_task_defaults(task: dict[str, Any], finding: dict[str, Any]) -> dict[str, Any]:
    mapped = map_finding(
        cwe_id=finding.get("cwe_id") or (task.get("cwe_primary") or [None])[0],
        owasp_hint=finding.get("owasp_id") or task.get("owasp_primary"),
        tool_rule=finding.get("tool_rule"),
    )
    out = dict(finding)
    out.update(mapped)
    return out
