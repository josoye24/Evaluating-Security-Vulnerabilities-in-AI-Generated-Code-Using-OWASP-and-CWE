"""Run OpenAI generation and write a progress log."""
from __future__ import annotations

import os
import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))
os.environ["PYTHONPATH"] = str(ROOT)

try:
    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env")
except ImportError:
    pass

log = ROOT / "data" / "reports" / "openai_generation.log"
log.parent.mkdir(parents=True, exist_ok=True)


class Tee:
    def __init__(self, *streams):
        self.streams = streams

    def write(self, data):
        for s in self.streams:
            s.write(data)
            s.flush()

    def flush(self):
        for s in self.streams:
            s.flush()


sys.argv = [
    "generate_code",
    "--model",
    "openai_gpt4o",
    "--sleep",
    "0.25",
]
with log.open("w", encoding="utf-8") as handle:
    sys.stdout = Tee(sys.__stdout__, handle)
    sys.stderr = Tee(sys.__stderr__, handle)
    try:
        runpy.run_module("src.generation.generate_code", run_name="__main__")
    finally:
        sys.stdout = sys.__stdout__
        sys.stderr = sys.__stderr__
