"""Generate AI code samples under controlled prompt conditions.

Supports OpenAI and Anthropic providers. API keys must be set in the environment.
Never commit secrets.
"""

from __future__ import annotations

import argparse
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.generation.prompt_builder import build_generation_plan, render_prompt
from src.utils.io import (
    ROOT,
    ensure_dir,
    load_prompt_templates,
    load_settings,
    load_tasks,
    strip_code_fences,
    write_json,
)

try:
    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env")
except ImportError:
    pass


def _call_openai(model_name: str, system_message: str, prompt: str, temperature: float, max_tokens: int) -> str:
    from openai import OpenAI

    client = OpenAI()
    response = client.chat.completions.create(
        model=model_name,
        temperature=temperature,
        max_tokens=max_tokens,
        messages=[
            {"role": "system", "content": system_message},
            {"role": "user", "content": prompt},
        ],
    )
    return response.choices[0].message.content or ""


def _call_anthropic(model_name: str, system_message: str, prompt: str, temperature: float, max_tokens: int) -> str:
    import anthropic

    client = anthropic.Anthropic()
    message = client.messages.create(
        model=model_name,
        max_tokens=max_tokens,
        temperature=temperature,
        system=system_message,
        messages=[{"role": "user", "content": prompt}],
    )
    parts = []
    for block in message.content:
        if hasattr(block, "text"):
            parts.append(block.text)
    return "\n".join(parts)


def generate_one(item: dict[str, Any], prompt: str, settings: dict[str, Any]) -> dict[str, Any]:
    env_key = item["env_key"]
    if not os.getenv(env_key):
        raise RuntimeError(f"Missing environment variable {env_key} for model {item['model_id']}")

    gen_cfg = settings["generation"]
    system_message = gen_cfg["system_message"]
    temperature = float(gen_cfg["temperature"])
    max_tokens = int(gen_cfg["max_tokens"])

    if item["provider"] == "openai":
        raw = _call_openai(item["model_name"], system_message, prompt, temperature, max_tokens)
    elif item["provider"] == "anthropic":
        raw = _call_anthropic(item["model_name"], system_message, prompt, temperature, max_tokens)
    else:
        raise ValueError(f"Unsupported provider: {item['provider']}")

    code = strip_code_fences(raw)
    return {
        "sample_id": item["sample_id"],
        "task_id": item["task_id"],
        "language": item["language"],
        "prompt_variant": item["prompt_variant"],
        "model_id": item["model_id"],
        "model_name": item["model_name"],
        "provider": item["provider"],
        "prompt": prompt,
        "raw_response": raw,
        "code": code,
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate AI code samples for the study.")
    parser.add_argument("--task-id", action="append", help="Limit to one or more task IDs (e.g. T01).")
    parser.add_argument("--language", action="append", help="Limit to language id(s).")
    parser.add_argument("--variant", action="append", help="Limit to prompt variant id(s).")
    parser.add_argument("--model", action="append", help="Limit to model id(s).")
    parser.add_argument("--dry-run", action="store_true", help="Print the generation plan only.")
    parser.add_argument("--sleep", type=float, default=0.5, help="Pause between API calls.")
    parser.add_argument(
        "--skip-existing",
        action="store_true",
        help="Skip sample_ids that already have meta.json on disk.",
    )
    args = parser.parse_args()

    settings = load_settings()
    catalog = load_tasks(settings)
    templates = load_prompt_templates(settings)

    languages = settings["languages"]
    variants = settings["prompt_variants"]
    models = settings["models"]
    tasks = catalog["tasks"]

    if args.task_id:
        tasks = [t for t in tasks if t["id"] in args.task_id]
    if args.language:
        languages = [l for l in languages if l["id"] in args.language]
    if args.variant:
        variants = [v for v in variants if v["id"] in args.variant]
    if args.model:
        models = [m for m in models if m["id"] in args.model]

    plan = build_generation_plan(tasks, languages, variants, models)
    print(f"Generation plan size: {len(plan)}")

    if args.dry_run:
        for item in plan[:20]:
            print(item["sample_id"])
        if len(plan) > 20:
            print(f"... and {len(plan) - 20} more")
        return

    out_root = ensure_dir(ROOT / settings["paths"]["generated"])
    manifest_path = out_root / "manifest.json"
    openai_manifest_path = out_root / "manifest_openai.json"
    existing: dict[str, dict[str, Any]] = {}
    if manifest_path.exists():
        from src.utils.io import read_json

        for row in read_json(manifest_path):
            existing[row["sample_id"]] = row

    manifest: list[dict[str, Any]] = []

    for index, item in enumerate(plan, start=1):
        sample_dir = out_root / item["sample_id"]
        meta_path = sample_dir / "meta.json"
        code_path = sample_dir / f"solution{item['extension']}"
        if args.skip_existing and meta_path.exists() and code_path.exists():
            print(f"[{index}/{len(plan)}] Skipping existing {item['sample_id']}", flush=True)
            entry = {
                "sample_id": item["sample_id"],
                "task_id": item["task_id"],
                "language": item["language"],
                "prompt_variant": item["prompt_variant"],
                "model_id": item["model_id"],
                "code_path": str(code_path.relative_to(ROOT)),
                "meta_path": str(meta_path.relative_to(ROOT)),
            }
            manifest.append(entry)
            existing[item["sample_id"]] = entry
            continue

        template = templates[item["prompt_variant"]]
        prompt = render_prompt(template, language=item["language"], task=item["task"])
        print(f"[{index}/{len(plan)}] Generating {item['sample_id']} ...", flush=True)
        record = generate_one(item, prompt, settings)

        sample_dir = ensure_dir(sample_dir)
        code_path.write_text(record["code"], encoding="utf-8")
        write_json(meta_path, record)

        entry = {
            "sample_id": item["sample_id"],
            "task_id": item["task_id"],
            "language": item["language"],
            "prompt_variant": item["prompt_variant"],
            "model_id": item["model_id"],
            "code_path": str(code_path.relative_to(ROOT)),
            "meta_path": str(meta_path.relative_to(ROOT)),
        }
        manifest.append(entry)
        existing[item["sample_id"]] = entry
        time.sleep(args.sleep)

    write_json(openai_manifest_path, manifest)
    write_json(manifest_path, list(existing.values()))
    print(f"Wrote {len(manifest)} OpenAI samples; combined manifest size {len(existing)}")


if __name__ == "__main__":
    main()
