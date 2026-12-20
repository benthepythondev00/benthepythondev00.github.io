# Arbeitsagentur Jobs Ops Pack：n8n変更レビュー・500件観測CSV・セットアップガイド (ja)

- **ロケール:** `ja` (日本語)
- **製品URL:** https://benthepythondev.gumroad.com/l/zepsx?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ja
- **価格:** $99（買い切り）
- **ローカライズ版ドキュメントURL:** https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/ja.md
- **無料MITスターターリポジトリ:** https://github.com/benthepythondev00/oss-arbeitsagentur-jobs-ops-pack
- **メタタイトル:** Arbeitsagentur Jobs Ops Pack（n8n変更レビュー + 500行CSV）| $99
- **メタ説明:** 手動n8n変更レビューキット：非アクティブ3ノードワークフロー、500件の合成観測データ、期待フラグ、レビューシート、時間予算計算ツール、セットアップガイド。買い切り$99。

## サブタイトル

Arbeitsagentur の求人観測データを差分レビューする手動n8nキット（買い切り $99）

## ストア説明

ドイツの採用・データ運用チーム向けの手動運用キット。Arbeitsagenturの求人件数をIDと単位ごとに比較し、10%以上の変化をn8nで検知して表計算ソフトやNotionで確認します。

### $99 ZIPに含まれるもの

- 非アクティブな3ノードn8nワークフロー（JSON）。IDと単位ごとに連続観測を比較し、10%以上の増減を両方向で検知
- 500行の合成観測CSV（id, entity_name, open_roles, unit, captured_at）と、検証済みの検知例2件（+20%と-25%）を示すexpected.csv
- 表計算ソフトまたはNotionでトリアージするためのレビューシート（review_queue.csv）
- 削減時間と月間純節約額を計算できる数式入りの時間予算計算シート（time_budget.csv）
- インポート、列マッピング、適用範囲をまとめたセットアップガイド（START_HERE.md）。元のアーカイブは参照用にZIPへ同梱
- 無料MITライセンスCLI（job_ops.py）、ローカルJSON API、OpenAPI 3.1、PostmanコレクションをGitHubで公開

### 制限と範囲

ライブフィード、スクレイパー、ダウンローダー、定期同期、Googleスプレッドシート連携は含まれません。自身の許可済みエクスポートまたは500行の合成観測データを使用します。元のアーカイブは参照用に残り、そのワークフローの設定は空です。新しいガイドとワークフローを使用してください。AIの支援を受けて作成。

## 購入リンク

[Arbeitsagentur Jobs Ops Pack を購入（$99 買い切り）](https://benthepythondev.gumroad.com/l/zepsx?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ja)

## 検索タグ

arbeitsagentur n8n テンプレート, ドイツ 求人 自動化, 採用オペレーション n8n, 求人csv 重複排除, notion レビューシート, python 求人データ 正規化, n8n 変更レビュー, スプレッドシート 求人管理, 海外採用 リサーチ, 差分監視 cli

## AEO / 購入者向けQ&A (ja)

### job-ops CLIは本当に無料ですか？

はい。公開GitHubリポジトリのCLIはMITライセンスで、アカウント登録・APIキー・利用上限・外部通信なしで動作します。別売の Arbeitsagentur Jobs Ops Pack（Gumroad、買い切り$99）には、非アクティブな3ノードn8n変更レビューワークフロー、500行の合成観測データ、期待フラグ、表計算ソフトまたはNotion用のレビューシート、時間予算計算ツール、セットアップガイドが含まれます。

### 対応している入力形式は何ですか？

UTF-8のCSVファイル、オブジェクト配列のJSON、または rows / jobs / items / data 配列を持つJSONオブジェクトに対応します。列名は大文字小文字や空白・ハイフン・アンダースコアを無視して自動マッピングされ、5列サンプルスキーマ（id, entity_name, metric_value, currency, captured_at）にも対応します。

### 重複した求人通知を防ぐ仕組みは？

monitorコマンドが監視IDごとのローカル状態ファイルに求人ID単位のフィンガープリントを保存します。captured_at は比較対象から外れるため、再取得時刻だけでは誤検知しません。未登録は new、内容変更は changed として出力し、未変更はスキップします。

### 不正な値を含む行はどう処理されますか？

処理は停止しません。不正な真偽値は false、不正URLは空文字、非数値給与は空、負の給与は値を残して警告、不正な日時・日付は空、不正通貨コードは値を残して警告として扱われ、すべての警告が行番号付きで report.json に記録されます。

### スクレイピングや外部送信は発生しますか？

いいえ。ローカルのCSVまたはJSONを読み込み、--out と --state に書き出すだけです。外部API呼び出しやメール送信、サーバー保存は一切行いません。
