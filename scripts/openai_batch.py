"""Generate the next N missing OpenAI samples, then exit (for resumable batches)."""

from __future__ import annotations

import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

from dotenv import load_dotenv

load_dotenv(ROOT / ".env")

from src.generation.generate_code import generate_one  # noqa: E402
from src.generation.prompt_builder import build_generation_plan, render_prompt  # noqa: E402
from src.utils.io import ensure_dir, load_prompt_templates, load_settings, load_tasks, read_json, write_json  # noqa: E402


def main() -> None:
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    settings = load_settings()
    catalog = load_tasks(settings)
    templates = load_prompt_templates(settings)
    models = [m for m in settings["models"] if m["id"] == "openai_gpt4o"]
    plan = build_generation_plan(catalog["tasks"], settings["languages"], settings["prompt_variants"], models)

    out_root = ensure_dir(ROOT / settings["paths"]["generated"])
    manifest_path = out_root / "manifest.json"
    existing = {}
    if manifest_path.exists():
        for row in read_json(manifest_path):
            existing[row["sample_id"]] = row

    pending = []
    for item in plan:
        meta = out_root / item["sample_id"] / "meta.json"
        code = out_root / item["sample_id"] / f"solution{item['extension']}"
        if not (meta.exists() and code.exists()):
            pending.append(item)

    print(f"Pending OpenAI samples: {len(pending)}; generating up to {limit}", flush=True)
    done = 0
    openai_rows = []
    for item in pending[:limit]:
        prompt = render_prompt(templates[item["prompt_variant"]], language=item["language"], task=item["task"])
        print(f"Generating {item['sample_id']} ...", flush=True)
        record = generate_one(item, prompt, settings)
        sample_dir = ensure_dir(out_root / item["sample_id"])
        code_path = sample_dir / f"solution{item['extension']}"
        meta_path = sample_dir / "meta.json"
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
        existing[item["sample_id"]] = entry
        openai_rows.append(entry)
        done += 1
        time.sleep(0.2)

    write_json(manifest_path, list(existing.values()))
    openai_manifest = out_root / "manifest_openai.json"
    prev = read_json(openai_manifest) if openai_manifest.exists() else []
    by_id = {r["sample_id"]: r for r in prev}
    for row in openai_rows:
        by_id[row["sample_id"]] = row
    write_json(openai_manifest, list(by_id.values()))
    print(f"Batch complete: {done} new; openai total {len(by_id)}; still pending {max(0, len(pending) - done)}", flush=True)


if __name__ == "__main__":
    main()
