"""Generate summary PNG images for each student."""
from __future__ import annotations

from pathlib import Path
from typing import Iterable

import matplotlib
import matplotlib.pyplot as plt
import pandas as pd

from src.data_processing import StudentRecord

matplotlib.use("Agg")


def _entries_to_dataframe(record: StudentRecord) -> pd.DataFrame:
    data = record.entries or []
    return pd.DataFrame(data, columns=["date", "subject", "score"])


def _metrics_to_dataframe(metrics: Iterable[Iterable]) -> pd.DataFrame:
    if not metrics:
        return pd.DataFrame()
    return pd.DataFrame(metrics, columns=["label", "value"])


def render_student_image(record: StudentRecord, output_dir: Path | str) -> Path:
    output_path = Path(output_dir).expanduser().resolve()
    output_path.mkdir(parents=True, exist_ok=True)
    df_entries = _entries_to_dataframe(record)
    metrics_df = _metrics_to_dataframe(record.metrics)

    rows = max(len(df_entries), 1)
    metric_rows = max(len(metrics_df), 1)
    fig_height = 2 + rows * 0.4 + metric_rows * 0.35
    fig, axes = plt.subplots(
        2,
        1,
        figsize=(8, fig_height),
        gridspec_kw={"height_ratios": [rows + 1, metric_rows + 1]},
    )

    fig.suptitle(f"{record.name} - テストサマリー", fontsize=16, fontweight="bold")
    axes[0].axis("off")
    axes[1].axis("off")

    if not df_entries.empty:
        axes[0].table(
            cellText=df_entries.values,
            colLabels=["日付", "科目", "スコア"],
            cellLoc="center",
            loc="center",
        ).scale(1, 1.2)
    else:
        axes[0].text(0.5, 0.5, "データがありません", ha="center", va="center", fontsize=12)

    if not metrics_df.empty:
        axes[1].table(
            cellText=metrics_df.values,
            colLabels=["項目", "値"],
            cellLoc="center",
            loc="center",
        ).scale(1, 1.2)
    else:
        axes[1].text(0.5, 0.5, "集計結果なし", ha="center", va="center", fontsize=12)

    plt.tight_layout()
    filename = output_path / f"{record.name}_summary.png"
    fig.savefig(filename, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return filename
