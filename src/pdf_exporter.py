"""Export each student's sheet as PDF."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Dict

from google.auth.transport.requests import AuthorizedSession


def sanitize_filename(name: str) -> str:
    cleaned = re.sub(r"[\\/:*?\"<>|]", "_", name)
    return cleaned.strip() or "student"


def export_sheet_to_pdf(credentials, spreadsheet_id: str, sheet_props: Dict, output_dir: str) -> Path:
    output_path = Path(output_dir).expanduser().resolve()
    output_path.mkdir(parents=True, exist_ok=True)

    session = AuthorizedSession(credentials)
    export_url = f"https://docs.google.com/spreadsheets/d/{spreadsheet_id}/export"
    params = {
        "format": "pdf",
        "portrait": "true",
        "size": "A4",
        "scale": "2",
        "sheetnames": "false",
        "printtitle": "false",
        "pagenum": "CENTER",
        "gridlines": "true",
        "gid": sheet_props["sheetId"],
    }
    response = session.get(export_url, params=params)
    if response.status_code >= 400:
        raise RuntimeError(f"PDF出力に失敗しました: {response.text[:200]}")

    filename = sanitize_filename(sheet_props["title"])
    pdf_file = output_path / f"{filename}.pdf"
    pdf_file.write_bytes(response.content)
    return pdf_file
