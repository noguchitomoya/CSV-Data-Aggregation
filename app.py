from __future__ import annotations

import os
import platform
import subprocess
from pathlib import Path
from typing import List

from flask import Flask, flash, jsonify, redirect, render_template, request, url_for
from googleapiclient.errors import HttpError

from src import data_processing
from src.google_clients import (
    build_drive_service,
    build_sheets_service,
    load_credentials,
)
from src.image_renderer import render_student_image
from src.pdf_exporter import export_sheet_to_pdf
from src.sheets_writer import upsert_student_sheet

DEFAULT_OUTPUT_DIR = Path.home() / "Downloads" / "LMS_PDF"

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY", "local-dev-secret")
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024  # 20MB


def list_spreadsheets(drive_service, page_size: int = 25):
    response = drive_service.files().list(
        q="mimeType='application/vnd.google-apps.spreadsheet' and trashed=false",
        orderBy="modifiedTime desc",
        pageSize=page_size,
        fields="files(id, name, modifiedTime)",
    ).execute()
    return response.get("files", [])


@app.route("/", methods=["GET"])
def index():
    spreadsheet_options: List[dict] = []
    try:
        creds = load_credentials()
        drive_service = build_drive_service(creds)
        spreadsheet_options = list_spreadsheets(drive_service)
    except FileNotFoundError as exc:
        flash(str(exc), "error")
    except HttpError as exc:
        flash(f"スプレッドシート一覧の取得に失敗しました: {exc}", "error")
    except Exception as exc:  # pylint: disable=broad-except
        flash(f"認証情報の検証に失敗しました: {exc}", "error")

    return render_template(
        "index.html",
        spreadsheet_options=spreadsheet_options,
        default_folder=str(DEFAULT_OUTPUT_DIR),
        is_macos=platform.system() == "Darwin",
    )


@app.post("/process")
def process_csv():
    spreadsheet_pick = request.form.get("spreadsheet_id", "")
    spreadsheet_manual = request.form.get("spreadsheet_id_manual", "").strip()
    spreadsheet_id = spreadsheet_manual or spreadsheet_pick
    output_folder = request.form.get("output_folder", "").strip()
    csv_file = request.files.get("csv_file")

    if not spreadsheet_id:
        flash("スプレッドシートを選択またはIDを入力してください。", "error")
        return redirect(url_for("index"))
    if not output_folder:
        flash("PDF保存先フォルダパスを入力してください。", "error")
        return redirect(url_for("index"))
    if not csv_file or csv_file.filename == "":
        flash("CSVファイルをアップロードしてください。", "error")
        return redirect(url_for("index"))

    output_dir = Path(output_folder).expanduser()
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        flash(f"フォルダを作成できません: {exc}", "error")
        return redirect(url_for("index"))

    try:
        creds = load_credentials()
    except FileNotFoundError:
        flash("プロジェクトの credentials/service_account.json を用意してください。", "error")
        return redirect(url_for("index"))
    except Exception as exc:  # pylint: disable=broad-except
        flash(f"認証情報の読み込みに失敗しました: {exc}", "error")
        return redirect(url_for("index"))

    try:
        csv_file.stream.seek(0)
        records = data_processing.load_csv(csv_file.stream)
    except Exception as exc:  # pylint: disable=broad-except
        flash(f"CSVの解析に失敗しました: {exc}", "error")
        return redirect(url_for("index"))

    if not records:
        flash("CSVにデータがありません。", "warning")
        return redirect(url_for("index"))

    sheets_service = build_sheets_service(creds)
    results = []
    try:
        for record in records.values():
            sheet_props = upsert_student_sheet(sheets_service, spreadsheet_id, record)
            pdf_path = export_sheet_to_pdf(creds, spreadsheet_id, sheet_props, output_dir)
            image_path = render_student_image(record, output_dir)
            results.append({"name": record.name, "pdf": pdf_path, "image": image_path})
    except Exception as exc:  # pylint: disable=broad-except
        flash(f"処理中にエラーが発生しました: {exc}", "error")
        return redirect(url_for("index"))

    return render_template(
        "result.html",
        results=results,
        spreadsheet_id=spreadsheet_id,
        output_folder=str(output_dir),
    )


@app.post("/pick-folder")
def pick_folder():
    if platform.system() != "Darwin":
        return jsonify({"error": "Finder のフォルダ選択は macOS でのみ利用できます。"}), 400

    script = 'set targetFolder to POSIX path of (choose folder with prompt "PDF/画像の保存フォルダを選択してください")'
    try:
        completed = subprocess.run(
            ["osascript", "-e", script],
            check=True,
            capture_output=True,
            text=True,
        )
        folder_path = completed.stdout.strip()
        if not folder_path:
            return jsonify({"error": "フォルダが選択されませんでした。"}), 400
        return jsonify({"path": folder_path})
    except subprocess.CalledProcessError as exc:
        return jsonify({"error": f"フォルダ選択に失敗しました: {exc.stderr or exc}"}), 500


if __name__ == "__main__":
    app.run(debug=True, port=8501)
