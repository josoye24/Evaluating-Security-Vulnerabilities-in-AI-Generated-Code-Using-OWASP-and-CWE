"""Shared helpers for configuration and filesystem paths."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[2]


def load_settings(path: Path | None = None) -> dict[str, Any]:
    settings_path = path or ROOT / "config" / "settings.yaml"
    with settings_path.open(encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def load_tasks(settings: dict[str, Any] | None = None) -> dict[str, Any]:
    cfg = settings or load_settings()
    tasks_path = ROOT / cfg["paths"]["tasks"]
    with tasks_path.open(encoding="utf-8") as handle:
        return json.load(handle)


def load_prompt_templates(settings: dict[str, Any] | None = None) -> dict[str, str]:
    cfg = settings or load_settings()
    prompts_path = ROOT / cfg["paths"]["prompts"]
    with prompts_path.open(encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    return data["templates"]


def ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def write_json(path: Path, payload: Any) -> None:
    ensure_dir(path.parent)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, ensure_ascii=True)


def read_json(path: Path) -> Any:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def strip_code_fences(text: str) -> str:
    """Remove common markdown fences from model output."""
    cleaned = text.strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        if lines:
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()
    return cleaned
