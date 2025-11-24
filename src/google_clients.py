"""Helpers for authenticating against Google Sheets/Drive APIs."""
from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROJECT_CREDENTIAL_FILE = PROJECT_ROOT / "credentials" / "service_account.json"

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
    "https://www.googleapis.com/auth/drive.file",
]
CONFIG_DIR = Path.home() / ".config" / "lms-score-tool"
CONFIG_DIR.mkdir(parents=True, exist_ok=True)
DEFAULT_CREDENTIAL_FILE = CONFIG_DIR / "service_account.json"


def load_credentials(explicit_path: Optional[str] = None) -> Credentials:
    """Load service-account credentials from disk or env."""
    candidates = [
        explicit_path,
        os.environ.get("GOOGLE_APPLICATION_CREDENTIALS"),
        PROJECT_CREDENTIAL_FILE,
        DEFAULT_CREDENTIAL_FILE,
    ]
    for path in candidates:
        if not path:
            continue
        candidate = Path(path).expanduser()
        if candidate.exists():
            return Credentials.from_service_account_file(str(candidate), scopes=SCOPES)
    raise FileNotFoundError(
        "GoogleサービスアカウントのJSONが見つかりません。"
        "プロジェクトの credentials/service_account.json に配置するか、"
        "GOOGLE_APPLICATION_CREDENTIALS を設定してください。"
    )


def build_sheets_service(credentials: Credentials):
    return build("sheets", "v4", credentials=credentials, cache_discovery=False)


def build_drive_service(credentials: Credentials):
    return build("drive", "v3", credentials=credentials, cache_discovery=False)
