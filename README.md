# LMS テスト結果集計フルスタックツール

Python (Flask) + Google Sheets API を用いて、LMS からダウンロードした CSV を自動集計し、
生徒ごとのシート更新・PDF 化・PNG 画像化までをブラウザ操作だけで完結させるローカル Web ツールです。

## 実行環境・成果物

- ブラウザ上で動作する Flask アプリ (HTML + CSS)
- Google Sheets / Drive API を利用したスプレッドシート更新
- Finder 任意フォルダへの PDF 自動保存
- Matplotlib を使った生徒別サマリー画像 (PNG) の自動生成

## フローと機能

1. LMS でオンラインテスト → 結果が専用スプレッドシートへ自動反映
2. 先生が結果シートを CSV でダウンロード
3. Flask アプリ (ローカル) にアクセスし、以下を実行
   - 取り込みたいスプレッドシートを選択 or ID を入力
   - PDF / 画像の保存フォルダを指定
   - CSV をアップロード
4. 各生徒名でシートを作成/更新し、科目点数と `合計 / 平均 / 最高 / 最低` を表形式で記入
5. 生成した表を Google Sheets から PDF にエクスポートし、指定フォルダへ保存
6. 同じ内容を PNG 画像として作成し、同フォルダへ保存（画像要件に対応）

## 主要技術

- Python 3.10+
- Flask + Jinja2 (HTML/CSS UI)
- Google Sheets API / Google Drive API
- pandas / numpy (CSV 整形)
- Matplotlib (PNG 画像生成)

## セットアップ

```bash
cd /Users/shimizutomoya/210_プラグミング/practice/AI講座/4-1-2/データ処理（CSVファイルの集計）の実践
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Google Cloud 側では以下を事前に完了させます。

1. プロジェクトで **Google Sheets API** と **Google Drive API** を有効化
2. サービスアカウントを作成し、JSON キーをダウンロード
3. 集計対象のスプレッドシートをサービスアカウントのメールアドレスへ **編集権限** で共有

### 認証情報の配置（ユーザー操作不要で読み込まれる）

- ダウンロードした JSON をプロジェクト直下の `credentials/service_account.json` に配置するだけで OK です。
- もしくは `GOOGLE_APPLICATION_CREDENTIALS` 環境変数に JSON のパスをセットしても読み込まれます。
- UI でのアップロード操作は不要で、アプリ起動時に自動検出されます。

## 起動方法

```bash
# (仮想環境が有効な状態で)
python app.py
# または
FLASK_APP=app.py flask run --port 8501
```

ブラウザで `http://localhost:8501` を開いて操作します。

## 使い方

1. **ダッシュボード (トップ画面)**
   - 画面上部に認証ステータスが表示され、`credentials/service_account.json` が正しく配置されていれば「READY」になります。
2. **スプレッドシート / CSV 指定**
   - 「最近のスプレッドシート」ドロップダウンから選択、または Spreadsheet ID を直接入力
   - CSV（名前 / 日付 / 科目 / スコア）をアップロード
3. **Finder で保存フォルダを選択**
   - macOS の場合、「Finder で選択」ボタンからダイアログを開いて保存先フォルダを指定できます（自動でパス入力欄に反映）。
   - 任意のパスを直接入力することも可能で、存在しない場合は自動作成されます。
4. **実行**
   - 「スプレッドシート更新 & PDF / PNG 出力」を押すと生徒ごとの処理が始まります。
   - 完了後、結果画面に各生徒の PDF / PNG ファイルパスが一覧表示され、Finder 上でも即確認できます。

## CSV 仕様 (必須カラム)

| カラム | 型         | 例         |
| ------ | ---------- | ---------- |
| 名前   | 文字列     | 野口智哉   |
| 日付   | YYYY-MM-DD | 2024-09-01 |
| 科目   | 文字列     | 数学       |
| スコア | 数値       | 80         |

- 同一の「名前」が複数行ある場合は同一人物として扱い、日付 → 科目の順で安定ソートした上で同じシートに追記します。
- 日付がパースできない、スコアが数値でない場合はエラー表示します。

## 出力仕様

- **Google スプレッドシート**: 生徒名シートを自動生成し、`日付 / 科目 / スコア` の明細行と `合計 / 平均 / 最高 / 最低` の集計表を記入。
- **PDF**: Google Drive Export API で該当シートを A4 PDF に変換し、指定フォルダに `<生徒名>.pdf` として保存。
- **PNG 画像**: Matplotlib で表を描画したサマリー画像を `<生徒名>_summary.png` で保存。資料貼り付けやメール送付にも流用できます。

## トラブルシューティング

- **ModuleNotFoundError: googleapiclient** → `pip install -r requirements.txt` を再実行してください。
- **権限エラー** → スプレッドシートをサービスアカウントへ共有済みか確認。
- **CSV 解析エラー** → ヘッダー名・日付形式・スコアが仕様通りか確認。
- **フォルダ作成失敗** → 入力パスに書き込み権限があるか、存在しないドライブを指定していないか確認。
- **Finder ダイアログが開かない** → macOS 専用機能です。その他 OS ではテキスト入力欄に直接パスを貼り付けてください。

## 今後の拡張案

- Google Apps Script を併用した Drive への直接保存やメール送信
- 生徒ごとの推移グラフやクラス平均との比較チャート追加
- 学期別 / 科目別ピボットシートの自動生成
# CSV-Data-Aggregation
# CSV-Data-Aggregation
# CSV-Data-Aggregation
# CSV-Data-Aggregation
# CSV-Data-Aggregation
