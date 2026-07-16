"""Create charts from aggregated metrics for the dissertation findings chapter."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from src.utils.io import ROOT, ensure_dir, load_settings, read_json


def _bar_chart(data: dict, title: str, xlabel: str, out_path: Path) -> None:
    if not data:
        return
    labels = list(data.keys())
    values = list(data.values())
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(range(len(labels)), values, color="#2F5D50")
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels, rotation=35, ha="right")
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Count")
    fig.tight_layout()
    fig.savefig(out_path, dpi=160)
    plt.close(fig)


def main() -> None:
    settings = load_settings()
    reports_root = ensure_dir(ROOT / settings["paths"]["reports"])
    figures = ensure_dir(reports_root / "figures")
    metrics_path = reports_root / "metrics.json"
    if not metrics_path.exists():
        raise SystemExit("metrics.json not found. Run aggregate.py first.")

    metrics = read_json(metrics_path)
    _bar_chart(metrics.get("by_owasp", {}), "Findings by OWASP Top 10:2025", "OWASP category", figures / "by_owasp.png")
    _bar_chart(metrics.get("by_cwe", {}), "Findings by CWE", "CWE", figures / "by_cwe.png")
    _bar_chart(
        metrics.get("by_prompt_variant", {}),
        "Findings by prompt variant",
        "Prompt variant",
        figures / "by_prompt_variant.png",
    )
    _bar_chart(metrics.get("by_language", {}), "Findings by language", "Language", figures / "by_language.png")
    _bar_chart(metrics.get("by_model", {}), "Findings by model", "Model", figures / "by_model.png")
    _bar_chart(
        metrics.get("by_task_category", {}),
        "Findings by task category",
        "Task category",
        figures / "by_task_category.png",
    )

    csv_path = reports_root / "findings_table.csv"
    if csv_path.exists():
        df = pd.read_csv(csv_path)
        if not df.empty and {"prompt_variant", "owasp_id"}.issubset(df.columns):
            pivot = df.pivot_table(
                index="prompt_variant",
                columns="owasp_id",
                values="sample_id",
                aggfunc="count",
                fill_value=0,
            )
            fig, ax = plt.subplots(figsize=(11, 5))
            pivot.plot(kind="bar", ax=ax)
            ax.set_title("OWASP findings across prompt variants")
            ax.set_xlabel("Prompt variant")
            ax.set_ylabel("Count")
            fig.tight_layout()
            fig.savefig(figures / "prompt_x_owasp.png", dpi=160)
            plt.close(fig)

    print(f"Figures written to {figures}")


if __name__ == "__main__":
    main()
