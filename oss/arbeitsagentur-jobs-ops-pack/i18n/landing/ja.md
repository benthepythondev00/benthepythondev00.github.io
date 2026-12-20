# Arbeitsagentur求人データの正規化をPython 1コマンドで

> ドイツ連邦雇用庁（Arbeitsagentur）の求人CSV/JSONを正規化し、重複除外・異常値検知・Googleスプレッドシート用CSVとJSON監査レポートを出力する無料MITライセンスPython CLI。

- **メタタイトル:** Arbeitsagentur Jobs Ops Pack（n8n変更レビュー + 500行CSV）| $99
- **メタ説明:** 手動n8n変更レビューキット：非アクティブ3ノードワークフロー、500件の合成観測データ、期待フラグ、レビューシート、時間予算計算ツール、セットアップガイド。買い切り$99。
- **言語切替:** [English](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/) | [Deutsch](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/de.md) | [Español](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/es.md) | [Français](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/ja.md) | [한국어](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/ko.md)

ドイツ連邦雇用庁（Arbeitsagentur）の求人エクスポートを読み込み、異なる列名を統一スキーマへ変換。重複IDを除外し、不正な給与・日付・URL・真偽値を検知したうえで、Googleスプレッドシート用CSVとn8n/Webhook向けJSONを出力する無料CLIです。monitorコマンドは新規・変更求人だけを通知用に抽出します。

MITライセンス。Python 3.11以降対応。標準ライブラリのみ、APIキー不要、外部通信なし。

## job-ops でできること

job-ops は、ドイツ連邦雇用庁（Arbeitsagentur）の求人エクスポートを重複のない整ったデータへ変換するMITライセンスの無料Python CLIです。CSV/JSONを読み込み、一般的な列名エイリアスを標準フィールドへマッピングし、重複IDの除外と不正な給与・タイムスタンプ・日付・URL・真偽値の検知を行い、5つのファイルを出力します。`monitor` コマンドは監視IDごとのローカル状態ファイルにフィンガープリントを保存し、n8nの `onlyChanges` と `monitorId` パターンと同様に新規または変更された求人だけを出力します。

### 再現性の高いアラート運用向けに設計

同じ入力からは常にバイト単位で同一のファイルが生成されるため、日次エクスポートの差分比較やn8n・Googleスプレッドシート・Webhookへの連携を手作業なしで自動化できます。重複した求人IDは先頭行を採用し、後続行は `duplicates.csv` に記録します。

monitor のフィンガープリントは `captured_at` を除外するため、再取得による時刻変化だけで誤通知が発生しません。新規求人は `new`、内容変更は `changed` として出力され、状態ファイルは出力完了後にアトミック更新されます。

### 1回の実行で出力されるファイル

- `jobs.jsonl`: 正規化済みレコード（1行1件）
- `jobs_handoff.json`: Webhook / n8n 連携用JSON
- `sheets.csv`: Googleスプレッドシート用CSV
- `duplicates.csv`: 除外された重複行と理由
- `report.json`: 件数集計と警告一覧

## クイックスタート

### 公開リポジトリを取得する

Python 3.11以降があればすぐに実行できます。追加パッケージのインストールは不要です。

```bash
git clone https://github.com/benthepythondev00/benthepythondev00.github.io.git
cd benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack
```

### エクスポートを正規化する

CSV/JSONファイル、または標準入力 `-` と出力ディレクトリを指定します。

```bash
python3 job_ops.py normalize examples/sample_jobs.csv --out out
```

1行のJSONサマリーを表示し、5つの出力ファイルを生成します。

```json
{"accepted": 19, "duplicates": 1, "out": "out", "rows_read": 20, "warnings_count": 10}
```

### レポート確認後、差分監視またはローカルAPIを起動する

`out/report.json` と `out/duplicates.csv` で警告と重複を確認します。`out/sheets.csv` をGoogleスプレッドシートへ取り込むか、n8n通知の前段で `monitor` を実行して差分だけを抽出できます。`serve` を使うと読み取り専用のローカルJSON APIも起動可能です。警告や重複があれば終了コード1で止めたい場合は `--strict` を付けます。

```bash
python3 job_ops.py audit examples/sample_jobs.csv
python3 job_ops.py monitor examples/sample_jobs.csv \
  --state state/arbeitsagentur.json --out monitor-out --monitor-id arbeitsagentur-jobs
python3 job_ops.py serve examples/sample_jobs.csv --port 8765
python3 job_ops.py payback
```

## サンプル実行で検証できる内容

同梱の [sample_jobs.csv](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/examples/sample_jobs.csv) は20行で構成され、UTCオフセット変換、日付のみのタイムスタンプ、重複ID、不正な真偽値、非数値給与、負の給与、不正URL、不正タイムスタンプ、不正入社日、不正通貨コード、ID欠損、タイトル欠損を含みます。CLIは20行中19行を採用し、重複1件を除外して10件の警告を記録します。

- **20** 読込行数
- **19** 採用求人
- **1** 重複除外
- **10** 警告件数

### 警告コード別の件数（サンプル実行）

5列サンプルスキーマ（`id, entity_name, metric_value, currency, captured_at`）もエイリアス経由で直接マッピングされます（`id`→`job_id`、`entity_name`→`employer`、`metric_value`→`salary`）。[pack_schema_sample.csv](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/examples/pack_schema_sample.csv) の全5行は警告0件で通過します。

## コマンド一覧と出力

| コマンド | 出力ファイル・戻り値 |
| --- | --- |
| `normalize INPUT --out DIR` | `jobs.jsonl`、`jobs_handoff.json`、`sheets.csv`、`duplicates.csv`、`report.json` |
| `audit INPUT` | 同じ監査レポートをJSON出力（ファイル作成なし） |
| `monitor INPUT --state FILE --out DIR` | `new_jobs.jsonl`、`new_jobs.json`、`new_jobs.csv`、`duplicates.csv`、`report.json` および状態ファイルのアトミック更新 |
| `serve INPUT --port 8765` | 127.0.0.1 の読み取り専用ローカルJSON API（`/health`、`/schema`、`/summary`、`/jobs`、`/jobs/{job_id}`） |
| `payback` | 月間削減時間価値、月間効果、投資回収日数、初年度純効果を試算 |

`sheets.csv` の列名は `Job ID, Title, Occupation, Employer, City, Region, Remote, Remote Type, Full Time, Salary, Currency, Published At, Entry Date, URL` です。`monitor` 出力には `Change Type` 列が追加されます。

## 投資回収モデル

`python3 job_ops.py payback` の初期値は、週あたり削減4時間、時給$65、代替SaaS費$0/月、買い切りパック$99、年52週です。これらはユーザーが自由に変更できる試算条件であり、削減効果の保証ではありません。

| 指標 | 初期条件での試算 |
| --- | --- |
| 月間の削減時間価値 | $1,126.67 |
| 月間効果 | $1,126.67 |
| 投資回収期間 | 2.67日 |
| 初年度純効果（パック代控除後） | $13,421.04 |

`--hours-saved-weekly`、`--hourly-rate`、`--saas-monthly`、`--pack-price` で自社条件へ上書きできます。

## 無料CLIが行わないこと

- Bundesagentur für Arbeit や他の求人サイトのスクレイピング、メール送信、ATSやスプレッドシートAPIの呼び出しは行いません。
- クラウドへのデータ保存は行いません。ローカルファイルを読み込み、指定した `--out` と `--state` のみに書き出します。
- n8nワークフロー自体を置き換えるものではなく、きれいなJSON/CSV生成と反復実行時の差分判定を担います。
- 有料パックに含まれるn8nワークフロー、500行の合成観測データ、期待フラグ、レビューシート、時間予算計算ツール、セットアップガイドは同梱していません。

## よくある質問

### job-ops CLIは本当に無料ですか？

はい。公開GitHubリポジトリのCLIはMITライセンスで、アカウント登録・APIキー・利用上限・外部通信なしで動作します。別売の Arbeitsagentur Jobs Ops Pack（Gumroad、買い切り$99）には、非アクティブな3ノードn8n変更レビューワークフロー、500行の合成観測データ、期待フラグ、表計算ソフトまたはNotion用のレビューシート、時間予算計算ツール、セットアップガイドが含まれます。

### 対応している入力形式は何ですか？

UTF-8のCSVファイル、オブジェクト配列のJSON、または rows / jobs / items / data 配列を持つJSONオブジェクトに対応します。列名は大文字小文字や空白・ハイフン・アンダースコアを無視して自動マッピングされ、5列スキーマ（id, entity_name, metric_value, currency, captured_at）もそのまま処理できます。

### 重複した求人通知を防ぐ仕組みは？

monitorコマンドが監視IDごとのローカル状態ファイルに求人ID単位のフィンガープリントを保存します。captured_at は比較対象から外れるため、再取得時刻だけでは誤検知しません。未登録は new、内容変更は changed として出力し、未変更はスキップします。

### 不正な値を含む行はどう処理されますか？

処理は停止しません。不正な真偽値は false、不正URLは空文字、非数値給与は空、負の給与は値を残して警告、不正な日時・日付は空、不正通貨コードは値を残して警告として扱われ、すべての警告が行番号付きで report.json に記録されます。

### スクレイピングや外部送信は発生しますか？

いいえ。ローカルのCSVまたはJSONを読み込み、--out と --state に書き出すだけです。外部API呼び出しやメール送信、サーバー保存は一切行いません。

## Arbeitsagentur Jobs Ops Pack（買い切り $99）

有料パックでは、非アクティブな3ノードn8n変更レビューワークフロー、500行の合成求人観測データ、期待フラグ、表計算ソフトまたはNotion用のレビューシート、時間予算計算ツール、セットアップガイドを提供します。無料CLIはずっと無料で使えます。

- **$99 パックを入手する:** https://benthepythondev.gumroad.com/l/zepsx?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ja
- **購入ガイドを読む:** https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/
- **無料MITスターターリポジトリ:** https://github.com/benthepythondev00/oss-arbeitsagentur-jobs-ops-pack
- **ローカライズ版ドキュメントURL:** https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/ja.md
- **ストア説明:** https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/store-listings/ja.md

## リポジトリ構成ファイル

- [job_ops.py](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/job_ops.py)
- [README.md](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/README.md)
- [SKILL.md](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/SKILL.md)
- [llms.txt](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/llms.txt)
- [openapi-3.1.json](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/openapi-3.1.json)
- [postman_collection.json](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/postman_collection.json)
- [apis.json](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/apis.json)
- [context7.json](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/context7.json)
- [LICENSE](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/LICENSE)

2026-12-15 公開、2026-12-20 多言語対応（benthepythondev）。Arbeitsagentur Jobs Ops Pack 無料スターター。
