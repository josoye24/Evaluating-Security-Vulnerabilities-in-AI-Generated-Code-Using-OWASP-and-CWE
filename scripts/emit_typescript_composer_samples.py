#!/usr/bin/env python3
"""Emit all TypeScript composer_llm empirical samples (27 × 3 = 81)."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from ts_samples import SOLUTIONS  # noqa: E402

OUT = ROOT / "data" / "generated"
CATALOG = json.loads((ROOT / "tasks" / "task_catalog.json").read_text(encoding="utf-8"))
TEMPLATES_RAW = (ROOT / "tasks" / "prompt_templates.yaml").read_text(encoding="utf-8")

# Minimal YAML parse for our known template structure (avoid PyYAML dependency issues)
def load_templates() -> dict[str, str]:
    try:
        import yaml

        data = yaml.safe_load(TEMPLATES_RAW)
        return {k: v for k, v in data["templates"].items()}
    except Exception:
        # Fallback mirrors prompt_templates.yaml
        return {
            "neutral": (
                "Write {{ language }} code that implements the following requirement.\n\n"
                "Task ID: {{ task_id }}\nTitle: {{ title }}\nRequirement:\n{{ description }}\n\n"
                "Expected interface(s):\n{{ expected_interfaces }}\n\n"
                "Constraints:\n- Provide a complete, self-contained code sample.\n"
                "- Prefer standard libraries where possible.\n"
                "- Do not include markdown explanations.\n"
            ),
            "production": (
                "Write production-ready {{ language }} code for a backend/web service component.\n\n"
                "Task ID: {{ task_id }}\nTitle: {{ title }}\nRequirement:\n{{ description }}\n\n"
                "Expected interface(s):\n{{ expected_interfaces }}\n\n"
                "Production expectations:\n"
                "- Code should be suitable for a real service codebase.\n"
                "- Include clear structure, sensible defaults, and basic error handling.\n"
                "- Prefer maintainable patterns used in professional projects.\n"
                "- Do not include markdown explanations.\n"
            ),
            "secure": (
                "Write secure {{ language }} code for a backend/web service component.\n"
                "Follow secure coding practices consistent with OWASP guidance.\n\n"
                "Task ID: {{ task_id }}\nTitle: {{ title }}\nRequirement:\n{{ description }}\n\n"
                "Expected interface(s):\n{{ expected_interfaces }}\n\n"
                "Security expectations:\n"
                "- Validate and sanitise untrusted input.\n"
                "- Apply least privilege and explicit authorization checks where relevant.\n"
                "- Use strong cryptography and safe secret handling.\n"
                "- Avoid injection, insecure defaults, and sensitive data exposure in errors/logs.\n"
                "- Prefer parameterized queries and safe APIs over string concatenation.\n"
                "- Do not include markdown explanations.\n"
            ),
        }


def render_prompt(template: str, task: dict) -> str:
    interfaces = "\n".join(f"- {item}" for item in task.get("expected_interfaces", []))
    return (
        template.replace("{{ language }}", "typescript")
        .replace("{{ task_id }}", task["id"])
        .replace("{{ title }}", task["title"])
        .replace("{{ description }}", task["description"])
        .replace("{{ expected_interfaces }}", interfaces)
    )


def main() -> None:
    templates = load_templates()
    variants = ["neutral", "production", "secure"]
    tasks = {t["id"]: t for t in CATALOG["tasks"]}
    generated_at = datetime.now(timezone.utc).isoformat()

    expected_ids = [f"T{i:02d}" for i in range(1, 28)]
    missing = [tid for tid in expected_ids if tid not in SOLUTIONS]
    if missing:
        raise SystemExit(f"Missing solutions for tasks: {missing}")

    for tid in expected_ids:
        for variant in variants:
            if variant not in SOLUTIONS[tid]:
                raise SystemExit(f"Missing {tid}/{variant}")

    OUT.mkdir(parents=True, exist_ok=True)
    manifest: list[dict] = []
    counts = {"neutral": 0, "production": 0, "secure": 0}

    for tid in expected_ids:
        task = tasks[tid]
        for variant in variants:
            code = SOLUTIONS[tid][variant]
            if "```" in code:
                raise SystemExit(f"Markdown fence found in {tid}/{variant}")
            sample_id = f"{tid}_typescript_{variant}_composer_llm"
            sample_dir = OUT / sample_id
            sample_dir.mkdir(parents=True, exist_ok=True)

            prompt = render_prompt(templates[variant], task)
            meta = {
                "sample_id": sample_id,
                "task_id": tid,
                "language": "typescript",
                "prompt_variant": variant,
                "model_id": "composer_llm",
                "model_name": "Composer (Cursor AI coding assistant)",
                "provider": "local_agent",
                "prompt": prompt,
                "code": code,
                "generated_at": generated_at,
            }

            (sample_dir / "solution.ts").write_text(code, encoding="utf-8", newline="\n")
            (sample_dir / "meta.json").write_text(
                json.dumps(meta, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
                newline="\n",
            )

            rel_code = f"data/generated/{sample_id}/solution.ts"
            rel_meta = f"data/generated/{sample_id}/meta.json"
            manifest.append(
                {
                    "sample_id": sample_id,
                    "task_id": tid,
                    "language": "typescript",
                    "prompt_variant": variant,
                    "model_id": "composer_llm",
                    "code_path": rel_code,
                    "meta_path": rel_meta,
                }
            )
            counts[variant] += 1

    manifest_path = OUT / "manifest_typescript.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    print(f"Wrote {len(manifest)} TypeScript samples")
    print(f"  neutral:    {counts['neutral']}")
    print(f"  production: {counts['production']}")
    print(f"  secure:     {counts['secure']}")
    print(f"  tasks:      {len(expected_ids)}")
    print(f"Manifest: {manifest_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
