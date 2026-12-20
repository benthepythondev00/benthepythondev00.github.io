# Instagram Video Downloader Ops Pack：n8nで動画再生数の変化をレビュー、400件の観測データとセットアップガイド (ja)

- **ロケール:** `ja` (日本語)
- **製品URL:** https://benthepythondev.gumroad.com/l/hngpcu?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ja
- **価格:** 59 USD（買い切り）
- **ローカライズ版ランディング:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/ja.md
- **LLMリファレンス:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/llms/ja.txt
- **英語版ランディング:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/en.md
- **メタタイトル:** Instagram Video Downloader Ops Pack（n8n動画インサイトレビュー + 400行CSV）| 59 USD
- **メタ説明:** 手動n8n変更レビューキット：非アクティブ3ノードワークフロー、Instagram動画再生数の合成観測データ400件、期待フラグ2件、レビューシート、時間予算計算ツール、セットアップガイド。買い切り59 USD。

## サブタイトル

Instagram動画の再生数観測をレビューする手動n8nキット（合成400行、10%フラグ）、買い切り59 USD

## ストア説明

SNS・分析チーム向けの手動運用キット。定期的なInstagram動画再生数の観測をIDと単位ごとに比較し、10%以上の変化をn8nでフラグして、表計算ソフトやNotionで確認します。

### 59 USD ZIPに含まれるもの

- 非アクティブな3ノードn8nワークフロー（review_workflow.json）。IDと単位ごとに連続観測を比較し、10%以上の増減を両方向でフラグ
- 合成観測データ400件のCSV（observations.csv; id, entity_name, video_plays, unit, captured_at）と、検証済みの例示フラグ2件（+20%と-25%）を示すexpected.csv
- 表計算ソフトまたはNotionでトリアージするためのレビューシート（review_queue.csv）
- 削減時間と月間純節約額の計算式入り時間予算計算シート（time_budget.csv）
- インポート、フィールドマッピング、制限をまとめたセットアップガイド（START_HERE.md）。元のアーカイブは参照用にZIPへ同梱
- 元のアーカイブは参照用に残ります。そのワークフローの設定は空で、代わりに新しいガイドとワークフローを使います

### 制限と範囲

ライブフィード、スクレイパー、ダウンローダー、定期同期、接続済みのGoogleスプレッドシート連携は含まれません。自分のエクスポート済みインサイトまたは合成観測データ400件を使用します。このキットは動画再生数をレビューするもので、Instagram動画のダウンロードや非公開アカウントの読み取りは行いません。元のアーカイブは参照用にZIPへ残り、そのワークフローの設定は空です。新しいガイドとワークフローを使ってください。独立したキットであり、InstagramやMetaとの提携や承認はありません。AIの支援を受けて作成。

## 購入リンク

[Instagram Video Downloader Ops Packを買い切り59 USDで購入](https://benthepythondev.gumroad.com/l/hngpcu?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ja)

## 検索タグ

instagram n8n, 動画インサイト, n8n ワークフロー, n8n テンプレート, instagram reels, 変化レビュー, 400件 観測, csv データ, notion シート, 時間予算 計算, 10% フラグ, 手動キット

## 購入者向けQ&A (ja)

### このパックはInstagram動画をダウンロードしたり、ライブデータを収集したりしますか？

いいえ。自分でエクスポートしたInstagram動画の再生数インサイトをレビューする手動n8nキットです。ライブフィード、スクレイパー、ダウンローダー、定期同期、接続済みのGoogleスプレッドシート連携は含まれません。内蔵の4件の観測は認証情報なしで実行でき、400行のサンプルは合成データです。

### 59 USDのキットには何が入っていますか？

START-HERE ZIPには、非アクティブな3ノードn8nワークフロー（review_workflow.json）、合成観測データ400件（observations.csv）、例示フラグ2件（+20%と-25%）入りのexpected.csv、レビューシート（review_queue.csv）、時間予算計算ツール（time_budget.csv）、セットアップガイド（START_HERE.md）が入っています。元のアーカイブは空のワークフロー設定のまま参照用に残ります。

### ワークフローはどのように変化をフラグしますか？

IDと単位ごとに連続する観測を比較し、どちらの方向でも10%以上の変化をフラグします。内蔵例では、Studio reel 1は5,000再生から始まり6,000再生（+20%）に上がり、横ばいの後に4,500再生（-25%）へ下がります。横ばいの観測ではアラートは出ず、単一の観測には比較対象がありません。同じ時刻の矛盾する観測は実行を停止します。しきい値を変えるにはFlag material changesノードのminimumPercentを編集します。

### 自分のInstagram動画インサイトのエクスポートを使えますか？

はい。CSVリーダーを接続し、フィールドをid、entity_name、video_plays、unit、captured_atへマッピングします。idは改訂間で安定、entity_nameは説明的、video_playsは正の数値、unitは一貫（plays）、captured_atはタイムゾーン付きISOタイムスタンプにします。等しい期間で比較し、プロモーション再生は分けてください。400行の合成テスト全体では200フラグが期待されます。時間予算計算ツールは120件のレビュー、0分短縮、時給30 USD、経費0 USDで始まり、式は=B2*B3/60*B4-B5です。5分短縮と50 USDのコストでは250 USDになります。

### パックの価格はいくらで、どこで買えますか？

Gumroadで買い切り59 USDです。決済とデジタル配信はGumroadがマーチャント・オブ・レコードとして処理します。購入後はまずSTART-HERE ZIPを開き、review_workflow.jsonをn8nにインポートして認証情報なしで手動実行してください。
