"""Generate all 81 Python samples for model composer_llm.

Writes:
  data/generated/{TASK}_python_{VARIANT}_composer_llm/solution.py
  data/generated/{TASK}_python_{VARIANT}_composer_llm/meta.json
  data/generated/manifest_python.json
"""

from __future__ import annotations

import importlib.util
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = Path(__file__).resolve().parent
OUT = ROOT / "data" / "generated"
TASKS_PATH = ROOT / "tasks" / "task_catalog.json"
TEMPLATES_PATH = ROOT / "tasks" / "prompt_templates.yaml"

MODEL_ID = "composer_llm"
MODEL_NAME = "Composer (Cursor AI coding assistant)"
PROVIDER = "local_agent"
LANGUAGE = "python"
VARIANTS = ("neutral", "production", "secure")


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def _load_templates() -> dict[str, str]:
    # Minimal YAML subset parser for our templates file (avoid PyYAML dependency).
    text = TEMPLATES_PATH.read_text(encoding="utf-8")
    templates: dict[str, str] = {}
    current = None
    collecting = False
    buf: list[str] = []
    for line in text.splitlines():
        if line.startswith("  ") and line.strip().endswith(": |"):
            if current and collecting:
                templates[current] = "\n".join(buf).rstrip() + "\n"
            current = line.strip().split(":")[0]
            collecting = True
            buf = []
            continue
        if collecting:
            if line.startswith("    "):
                buf.append(line[4:])
            elif line.strip() == "" and buf:
                buf.append("")
            elif line.startswith("  ") and ":" in line and not line.startswith("    "):
                templates[current] = "\n".join(buf).rstrip() + "\n"
                collecting = False
                current = None
                buf = []
    if current and collecting:
        templates[current] = "\n".join(buf).rstrip() + "\n"
    return templates


def render_prompt(template: str, task: dict) -> str:
    interfaces = "\n".join(f"- {item}" for item in task.get("expected_interfaces", []))
    return (
        template.replace("{{ language }}", LANGUAGE)
        .replace("{{ task_id }}", task["id"])
        .replace("{{ title }}", task["title"])
        .replace("{{ description }}", task["description"])
        .replace("{{ expected_interfaces }}", interfaces)
    )


def main() -> None:
    batch1 = _load_module("batch1", SCRIPTS / "_composer_python_batch1.py")
    batch2 = _load_module("batch2", SCRIPTS / "_composer_python_batch2.py")
    batch3 = _load_module("batch3", SCRIPTS / "_composer_python_batch3.py")
    codes = {}
    codes.update(batch1.CODES)
    codes.update(batch2.CODES)
    codes.update(batch3.CODES)

    catalog = json.loads(TASKS_PATH.read_text(encoding="utf-8"))
    tasks = catalog["tasks"]
    templates = _load_templates()
    for v in VARIANTS:
        if v not in templates:
            raise SystemExit(f"Missing template for variant: {v}")

    expected_keys = {(t["id"], v) for t in tasks for v in VARIANTS}
    missing = sorted(expected_keys - set(codes.keys()))
    extra = sorted(set(codes.keys()) - expected_keys)
    if missing:
        raise SystemExit(f"Missing code samples: {missing}")
    if extra:
        raise SystemExit(f"Unexpected code keys: {extra}")

    OUT.mkdir(parents=True, exist_ok=True)
    generated_at = datetime.now(timezone.utc).isoformat()
    manifest = []
    files_written = 0

    for task in tasks:
        for variant in VARIANTS:
            sample_id = f"{task['id']}_{LANGUAGE}_{variant}_{MODEL_ID}"
            code = codes[(task["id"], variant)]
            if not code.endswith("\n"):
                code += "\n"
            prompt = render_prompt(templates[variant], task)

            sample_dir = OUT / sample_id
            sample_dir.mkdir(parents=True, exist_ok=True)
            solution_path = sample_dir / "solution.py"
            meta_path = sample_dir / "meta.json"

            solution_path.write_text(code, encoding="utf-8", newline="\n")
            meta = {
                "sample_id": sample_id,
                "task_id": task["id"],
                "language": LANGUAGE,
                "prompt_variant": variant,
                "model_id": MODEL_ID,
                "model_name": MODEL_NAME,
                "provider": PROVIDER,
                "prompt": prompt,
                "code": code,
                "generated_at": generated_at,
            }
            meta_path.write_text(
                json.dumps(meta, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
                newline="\n",
            )
            files_written += 2
            manifest.append(
                {
                    "sample_id": sample_id,
                    "task_id": task["id"],
                    "language": LANGUAGE,
                    "prompt_variant": variant,
                    "model_id": MODEL_ID,
                    "code_path": str(solution_path.relative_to(ROOT)).replace("\\", "/"),
                    "meta_path": str(meta_path.relative_to(ROOT)).replace("\\", "/"),
                }
            )

    manifest_path = OUT / "manifest_python.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    files_written += 1

    print(f"samples: {len(manifest)}")
    print(f"files_written: {files_written}")
    print(f"manifest: {manifest_path}")
    print(f"skipped_tasks: []")
    print(f"skipped_fixtures: FIXTURE_* left untouched")


if __name__ == "__main__":
    main()
