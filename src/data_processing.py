"""CSV ingestion helpers."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

import pandas as pd

REQUIRED_COLUMNS = {"名前", "日付", "科目", "スコア"}


@dataclass
class StudentRecord:
    name: str
    entries: List[dict]

    @property
    def metrics(self) -> List[List]:
        scores = [entry["score"] for entry in self.entries]
        if not scores:
            return []
        return [
            ["合計点", sum(scores)],
            ["平均点", round(sum(scores) / len(scores), 2)],
            ["最高点", max(scores)],
            ["最低点", min(scores)],
        ]


def load_csv(uploaded_file) -> Dict[str, StudentRecord]:
    try:
        df = pd.read_csv(uploaded_file)
    except UnicodeDecodeError:
        uploaded_file.seek(0)
        df = pd.read_csv(uploaded_file, encoding="utf-8-sig")
    df.columns = [col.strip() for col in df.columns]
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"CSVに必要なカラムが不足しています: {', '.join(sorted(missing))}")

    df["日付"] = pd.to_datetime(df["日付"], errors="coerce").dt.strftime("%Y-%m-%d")
    if df["日付"].isna().any():
        raise ValueError("日付列に変換できない値があります")

    df["スコア"] = pd.to_numeric(df["スコア"], errors="coerce")
    if df["スコア"].isna().any():
        raise ValueError("スコア列に数値でない値があります")

    df = df.sort_values(by=["名前", "日付", "科目"], kind="stable")

    grouped: Dict[str, StudentRecord] = {}
    for row in df.to_dict("records"):
        entry = {"date": row["日付"], "subject": row["科目"], "score": float(row["スコア"])}
        grouped.setdefault(row["名前"], []).append(entry)

    return {name: StudentRecord(name=name, entries=entries) for name, entries in grouped.items()}
