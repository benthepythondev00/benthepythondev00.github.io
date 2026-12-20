# ライブフィードなしで、n8nでInstagram動画の再生数変化をレビュー

> n8nでInstagram動画の再生数をIDと単位ごとに連続比較。合成観測データ400件、期待フラグ、レビューシート、時間予算計算ツール、セットアップガイドを買い切り59 USDで。

- **ロケール:** `ja` (日本語)
- **製品URL:** https://benthepythondev.gumroad.com/l/hngpcu?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ja
- **価格:** 59 USD（買い切り）
- **ローカライズ版ランディング:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/ja.md
- **英語版ランディング:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/en.md
- **ストア掲載文ドラフト:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/store-listings/ja.md
- **LLMリファレンス:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/llms/ja.txt
- **言語:** [English](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/de.md) | [Español](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/es.md) | [Français](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/ja.md) | [한국어](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/ko.md)

SNS・分析チーム向けの手動キットです。非アクティブな3ノードのn8nワークフローをインポートし、動画再生数の連続観測をIDと単位ごとに比較して10%以上の変化をフラグし、表計算ソフトやNotionでトリアージします。400行のサンプルは合成データです。実際のレビューには、権限のある自分のエクスポートを使ってください。

**Gumroadで買い切り59 USD。内蔵の4件の観測は、認証情報もInstagramログインもなしで実行できます。ライブフィード、スクレイパー、ダウンローダー、定期同期、接続済みのGoogleスプレッドシート連携は含まれません。**

## このキットでできること

この手動キットは、エクスポートしたInstagram動画の再生数データをレビューします。非アクティブなn8nワークフローが連続する観測をIDと単位ごとに比較し、どちらの方向でも10%以上の変化をフラグします。ZIPには400行の合成サンプル、期待フラグ2件、レビューシート、時間予算計算ツール、セットアップガイドが入っています。実際のエクスポートでは、自分のCSVリーダーを接続してフィールドをマッピングします。

### START-HERE ZIPのファイル

- 非アクティブな3ノードn8nワークフロー（review_workflow.json）。IDと単位ごとに連続観測を比較し、10%以上の増減を両方向でフラグ
- 合成観測データ400件のCSV（observations.csv; id, entity_name, video_plays, unit, captured_at）と、検証済みの例示フラグ2件（+20%と-25%）を示すexpected.csv
- 表計算ソフトまたはNotionでトリアージするためのレビューシート（review_queue.csv）
- 削減時間と月間純節約額の計算式入り時間予算計算シート（time_budget.csv）
- インポート、フィールドマッピング、制限をまとめたセットアップガイド（START_HERE.md）。元のアーカイブは参照用にZIPへ同梱
- 元のアーカイブは参照用に残ります。そのワークフローの設定は空で、代わりに新しいガイドとワークフローを使います

## 計算例：Studio reel 1

Studio reel 1は5,000再生から始まり、6,000再生（+20%）に上がり、横ばいの後に4,500再生（-25%）へ下がります。review_workflow.json内蔵の4件の観測がこの2つのフラグを出し、expected.csvにも比較用に同じ2つのフラグが記載されています。

400行の合成observations.csv全体では、各4件の観測を持つ100シリーズで200フラグが期待されます。実際の作業では自分のエクスポート済みインサイトを使い、等しい期間で比較し、プロモーション再生は分けてください。

## ワークフローをセットアップ

### START-HERE ZIPを開いてワークフローをインポート

まずSTART_HERE.mdを開きます。review_workflow.jsonをn8nにインポートし、非アクティブなワークフローを手動で実行します。内蔵の4件の観測は、認証情報、Instagramログイン、ネットワーク呼び出しなしで実行できます。

### 内蔵の2つのフラグを比較

ワークフローを実行し、Flag material changesノードを開きます。2つの出力項目をexpected.csvと比較します。Studio reel 1は+20%と-25%です。横ばいの観測ではアラートは出ず、しきい値は両方向とも10%を含みます。変更するにはCodeノードのminimumPercentを編集します。

### 400件の合成観測をすべてテスト

Sample observationsを、observations.csvの各行を1アイテムとして返すCSVリーダーに置き換えます。400件の観測はすべて合成データです。100シリーズが各4件で、各シリーズ2件ずつ、合計200フラグが期待されます。

### 自分のエクスポートをマッピング

CSVリーダーを接続し、フィールドをマッピングします。idは改訂間で安定、entity_nameは説明的、video_playsは正の数値、unitは一貫（plays）、captured_atはタイムゾーン付きISOタイムスタンプにします。先に値を同じ単位へ換算してください。単一の観測には比較対象がなく、同じ時刻に矛盾する観測があると実行が停止します。等しい期間で比較し、プロモーション再生は分けてください。

### シートと時間予算でトリアージ

review_queue.csvを表計算ソフトやNotionで使い、statusでグループ化してunreviewed changesを絞り込みます。対応前に元の改訂、レビュアー、判断を記録します。time_budget.csvを数式有効でインポートし、B2からB5を実測値に置き換えます。120件のレビュー、1件あたり5分短縮、時給30 USD、コスト50 USDなら250 USDになります。ワークフローはスプレッドシートに書き込みません。

## 制限と範囲

- ライブフィード、スクレイパー、ダウンローダー、定期同期、接続済みのGoogleスプレッドシート連携は含まれません。
- このキットはエクスポートした動画再生数をレビューします。Instagram動画のダウンロード、非公開アカウントの読み取り、アクセス制御の回避は行いません。
- 内蔵の4件の観測は認証情報なしで実行できます。自分のデータにはCSVリーダーを接続してフィールドをマッピングしてください。
- 元のアーカイブは参照用にZIPへ残り、そのワークフローの設定は空です。代わりに新しいガイドとワークフローを使ってください。
- 独立したキットであり、InstagramやMetaとの提携や承認はありません。AIの支援を受けて作成。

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

## キットを購入

Gumroadで買い切り59 USD。START-HERE ZIPには、非アクティブな3ノードn8nワークフロー、合成観測データ400件、期待フラグ、レビューシート、時間予算計算ツール、セットアップガイドが含まれます。決済とデジタル配信はGumroadがマーチャント・オブ・レコードとして処理します。

- **Gumroadで購入（買い切り59 USD）:** https://benthepythondev.gumroad.com/l/hngpcu?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ja
- **英語版を読む:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/en.md

価格とパックの内容は2026-12-20にGumroadのライブ一覧 https://benthepythondev.gumroad.com/l/hngpcu で確認しました。de、es、fr、pt-BR、ja、koのローカライズ版は、scripts/build_i18n_docs.pyがi18n/locales.jsonとi18n/store-listings.jsonから生成します。
