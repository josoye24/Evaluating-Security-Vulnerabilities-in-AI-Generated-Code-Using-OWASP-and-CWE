"""End-to-end orchestration helpers for the study pipeline."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run_step(label: str, module: str, extra: list[str] | None = None) -> None:
    cmd = [sys.executable, "-m", module]
    if extra:
        cmd.extend(extra)
    print(f"\n=== {label} ===")
    print(" ".join(cmd))
    completed = subprocess.run(cmd, cwd=ROOT, check=False)
    if completed.returncode != 0:
        raise SystemExit(f"Step failed: {label} (exit {completed.returncode})")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run pipeline stages for the dissertation study.")
    parser.add_argument(
        "--stage",
        choices=["plan", "generate", "sast", "reviews", "aggregate", "visualize", "all-offline"],
        required=True,
        help="Pipeline stage to run. Use all-offline to skip API generation.",
    )
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    if args.stage == "plan":
        extra = ["--dry-run"] if True else []
        run_step("Generation plan", "src.generation.generate_code", extra)
    elif args.stage == "generate":
        extra = ["--dry-run"] if args.dry_run else []
        run_step("Generate samples", "src.generation.generate_code", extra)
    elif args.stage == "sast":
        run_step("Static analysis", "src.analysis.run_sast")
    elif args.stage == "reviews":
        run_step("Scaffold reviews", "src.review.scaffold_reviews")
    elif args.stage == "aggregate":
        run_step("Aggregate metrics", "src.reporting.aggregate")
    elif args.stage == "visualize":
        run_step("Visualize metrics", "src.reporting.visualize")
    elif args.stage == "all-offline":
        run_step("Static analysis", "src.analysis.run_sast")
        run_step("Scaffold reviews", "src.review.scaffold_reviews")
        run_step("Aggregate metrics", "src.reporting.aggregate")
        run_step("Visualize metrics", "src.reporting.visualize")


if __name__ == "__main__":
    main()
