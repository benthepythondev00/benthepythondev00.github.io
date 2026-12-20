# Google Maps Ops Pack: n8n で経路リクエストの変更を手動レビュー、合成観測 450 件とセットアップガイド (ja)

- **言語:** `ja` (日本語)
- **商品 URL:** https://benthepythondev.gumroad.com/l/boyksz?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ja
- **価格:** 79 USD（買い切り）
- **ローカライズ版ドキュメント URL:** https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/ja.md
- **無料 MIT スターターリポジトリ:** https://github.com/benthepythondev00/google-maps-ops-pack-starter
- **メタタイトル:** Google Maps Ops Pack（n8n 変更レビュー + 450 行 CSV）| 79 USD
- **メタ説明:** n8n 手動変更レビューキット：非アクティブな 3 ノードワークフロー、合成観測 450 件、期待されるフラグ、レビュー用ワークシート、時間予算計算ツール、セットアップガイド。79 USD 買い切り。

## サブタイトル

Google マップ経路リクエスト向け n8n 手動変更レビューキット（79 USD 買い切り）

## ストア説明

Google マップの経路リクエスト観測を id と unit ごとに並べ、10% 以上の変更を n8n でフラグ付けし、スプレッドシートや Notion で確認したいローカル SEO チームや代理店向けの手動運用キット。

### 79 USD ZIP に含まれる内容

- 非アクティブな 3 ノード n8n ワークフロー（review_workflow.json）。連続する観測を id と unit ごとに比較し、10% 以上の変化を両方向でフラグ付け
- 合成観測 450 件の CSV（observations.csv。id、entity_name、direction_requests、unit、captured_at）と、検証済みの例 2 件（+20% と -25%）を載せた expected.csv
- スプレッドシートまたは Notion 用のレビュー用ワークシート（review_queue.csv）。status、source_revision、reviewer、decision、review_check を記録
- 動作する数式 =B2*B3/60*B4-B5 を含む時間予算計算ツール（time_budget.csv）。月 120 件、1 件 5 分削減、時給 30 USD、経費 50 USD で 250 USD
- インポート、フィールド対応、制限を説明するセットアップガイド（START_HERE.md）。元のアーカイブは参照用として ZIP に残る
- 元のアーカイブ（google-maps-ops-pack.zip）は参照専用。フロー設定は空のため、新しいガイドと新しいワークフローを使う

### 制限と範囲

ZIP にライブフィード、スクレイパー、ダウンローダー、定期同期、接続済み Google Sheets 統合は含まれません。許可された独自のエクスポートまたは合成観測 450 件を使います。元のアーカイブは参照用に残り、そのワークフローの設定は空です。新しいガイドとワークフローを使ってください。手動の変更レビューであり、自動監視ではありません。AI 支援で作成されました。

## 購入

[Google Maps Ops Pack を 79 USD 買い切りで入手](https://benthepythondev.gumroad.com/l/boyksz?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ja)

## 検索タグ

google maps ops pack, google maps 位置情報 エクスポート レビュー, 経路リクエスト n8n, n8n ワークフロー テンプレート, n8n 変更レビュー, 合成観測データ 450件, google maps csv テンプレート, notion レビュー ワークシート, 時間予算 計算ツール csv, 手動 n8n ワークフロー, ローカルseo ops テンプレート, google maps データ レビュー

## AEO / 購入者向け質問と回答 (ja)

### 79 USD のパックには何が含まれますか？

START-HERE ZIP には START_HERE.md、review_workflow.json（非アクティブな 3 ノード n8n ワークフロー）、合成観測 450 件の observations.csv、検証済みの 2 件のフラグ（+20% と -25%）を含む expected.csv、スプレッドシートや Notion 用のレビュー用ワークシート review_queue.csv、数式 =B2*B3/60*B4-B5 を含む time_budget.csv が入っています。元のアーカイブも参照用に ZIP に残り、そのワークフロー設定は空です。

### パックは Google マップをスクレイピングしたり Google Sheets に接続しますか？

いいえ。ZIP にライブフィード、スクレイパー、ダウンローダー、定期同期、接続済み Google Sheets 統合は含まれません。450 件の観測は合成データです。独自データを使う場合は CSV リーダーを接続し、フィールドを対応付けます。ワークフローは既定で非アクティブで、手動で実行します。

### n8n ワークフローは重要な変更をどう判定しますか？

id と unit ごとに連続する観測を captured_at 順に並べ、10% 以上（境界を含む）の変化を両方向でフラグ付けします。変化しない値ではアラートを出しません。例：West branch 1 は 200 件から始まり 240 件（+20%）に上がり、240 件のまま、180 件（-25%）に下がります。同じ時刻に矛盾する値があると実行を停止し、観測が 1 件だけの場合は比較しません。しきい値 minimumPercent は編集できます。

### Google マップの企業データを確認できる無料 CLI はありますか？

はい。mapsops.py は MIT ライセンスの Python 3.9+ CLI とローカル JSON API です。Google マップの企業スナップショット CSV をプロフィールスコア、カテゴリ別・都市別の中央値、レビュー層、フラグ、next_action で監査し、GitHub 上で 37 件のテストを通過しています。任意の 79 USD パックは別商品です。

### 自分のエクスポートを使うには？

安定した id、説明的な entity_name、正の数値 direction_requests、統一した unit（requests）、タイムゾーン付き ISO タイムスタンプの captured_at を対応付けます。Sample observations を CSV リーダーに置き換えます。同じ店舗の場所と期間の長さを使い、休業や営業時間の変更を確認してください。time_budget.csv を数式有効でインポートします。月 120 件、1 件 5 分削減、時給 30 USD、経費 50 USD で 250 USD になります。
