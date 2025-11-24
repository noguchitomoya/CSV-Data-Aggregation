"""Write aggregated data into Google Sheets."""
from __future__ import annotations

from typing import Dict

from googleapiclient.errors import HttpError

from src.data_processing import StudentRecord


def fetch_sheet_map(service, spreadsheet_id) -> Dict[str, dict]:
    metadata = service.spreadsheets().get(spreadsheetId=spreadsheet_id).execute()
    return {sheet["properties"]["title"]: sheet["properties"] for sheet in metadata.get("sheets", [])}


def ensure_sheet(service, spreadsheet_id: str, sheet_title: str) -> dict:
    sheet_map = fetch_sheet_map(service, spreadsheet_id)
    if sheet_title in sheet_map:
        return sheet_map[sheet_title]

    body = {
        "requests": [
            {
                "addSheet": {
                    "properties": {
                        "title": sheet_title[:99],
                    }
                }
            }
        ]
    }
    try:
        response = service.spreadsheets().batchUpdate(spreadsheetId=spreadsheet_id, body=body).execute()
    except HttpError as exc:
        raise RuntimeError(f"シート {sheet_title} の作成に失敗しました: {exc}") from exc
    added = response["replies"][0]["addSheet"]["properties"]
    return added


def upsert_student_sheet(service, spreadsheet_id: str, record: StudentRecord) -> dict:
    sheet_props = ensure_sheet(service, spreadsheet_id, record.name)
    sheet_title = sheet_props["title"]

    # Clear previous data
    service.spreadsheets().values().clear(
        spreadsheetId=spreadsheet_id,
        range=f"'{sheet_title}'!A:Z",
    ).execute()

    headers = [["日付", "科目", "スコア"]]
    body = {
        "valueInputOption": "USER_ENTERED",
        "data": [
            {"range": f"'{sheet_title}'!A1", "values": [["生徒名", sheet_title]]},
            {"range": f"'{sheet_title}'!A3:C3", "values": headers},
            {"range": f"'{sheet_title}'!A4", "values": [[entry["date"], entry["subject"], entry["score"]] for entry in record.entries]},
            {"range": f"'{sheet_title}'!E3:F6", "values": record.metrics},
        ],
    }
    service.spreadsheets().values().batchUpdate(
        spreadsheetId=spreadsheet_id,
        body=body,
    ).execute()
    return sheet_props
