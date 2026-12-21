# Tech Stack Detector Ops Pack（n8n 2回スキャン確認キット）

> 2回の完全スキャンと高信頼度が揃った時だけ新しい技術スタック依存関係を確定し、失敗スキャンを無視するオフラインn8nキット。合成データ600行、99 USD。

- **メタタイトル:** Tech Stack Detector Ops Pack | n8n 2回スキャン確認 | 99 USD
- **メタ説明:** 2回の完全スキャンと高信頼度が揃った時だけ新しい技術スタック依存関係を確定し、失敗スキャンを無視するオフラインn8nキット。合成データ600行、99 USD。
- **言語:** [English](https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/ko.md)
- **価格:** 99 USD（一回払い）
- **製品URL:** https://benthepythondev.gumroad.com/l/ntqopa?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ja
- **ストア掲載:** https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/store-listings/ja.md
- **LLMリファレンス:** https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/llms/ja.txt

B2B SaaS運用チーム向けの、オフラインn8n技術スタック変更検証キットです。信頼度0.7以上の完全スキャンを2回確認してから新しい依存関係を確定し、失敗スキャンを無視します。合成CSV 600行、検証用の出力2件、Notion構成、ROI計算を含み、99 USDの一回払いです。

ライブのウェブスキャナー、クローラー、ライブフィード、認証情報、ベンダー連携は含みません。すべてのドメインとスキャン記録は合成データです。AIの支援を受けて作成しています。

## ワークフローが確定する内容

ワークフローはスキャン観測ごとに1行を読み込み、失敗スキャンと信頼度0.7未満の検出を無視します。ドメインごとの最初の完全スキャンをベースラインとし、ベースライン後の連続する2回の完全スキャンに現れた依存関係だけをconfirmed_addedにします。1回だけ現れた追加はunconfirmed_changeのままです。

組み込みサンプルはexample.testについて2件の検証済み結果を返します。Stripeはconfirming_scans 2のconfirmed_added、Hotjarはconfirming_scans 1のunconfirmed_changeで、失敗スキャン1件はfailed_scans_ignoredに数えられます。合成データ600行でも同じパターンを繰り返すため、自社データを接続する前にルールをテストできます。

## V2ダウンロードに含まれるもの

- 認証情報なしで動作する非アクティブな3ノードn8nワークフロー（tech-stack-detector-ops-pack_workflow_v2.json）
- domain、technology、timestamp、confidence、scan_status列を持つ合成データ600行（tech-stack-detector-ops-pack_sample_600.csv）
- confirmed_added、unconfirmed_change、failed_scans_ignored 1の検証済み2件を含む期待出力（tech-stack-detector-ops-pack_expected_output.json）
- Master DashboardのビューConfirmed Additions、Unconfirmed Changes、Failed Scansを含むNotion構成
- C6 = C2*C4/60、C7 = C6*C3-C5を使うスプレッドシートROI計算
- セットアッププレイブックとV2アーカイブ。元のアーカイブは参照用として同梱されます

## 組み込みサンプルを実行する

### まずV2のZIPを開く

V2のワークフロー、サンプル、期待出力、プレイブックを使用します。元のアーカイブは参照用としてのみ同梱されています。

### 非アクティブなワークフローをn8nにインポートする

tech-stack-detector-ops-pack_workflow_v2.jsonをn8nワークスペースにインポートし、非アクティブのままにします。

### 認証情報なしでサンプルを実行する

Sample domain tech scansとConfirm added dependencies across 2 scansを実行します。結果2件をtech-stack-detector-ops-pack_expected_output.jsonと比べます。Stripeはconfirmed_added、Hotjarはunconfirmed_changeで、失敗スキャン1件が無視されます。

### 自社のエクスポートを接続する

Sample domain tech scansを、1行につきdomain、technology、timestamp、confidence、scan_statusを持つ1アイテムを出力するCSVリーダーに置き換えます。権限のある合成データまたはエクスポートデータを使い、信頼度の下限0.7を維持します。

## 組み込みサンプルの出力

example.testの組み込みサンプルには、2026年12月17日のReactベースライン、12月18日の失敗スキャン1件、12月19日のStripeとHotjar、12月20日のStripeが含まれます。Stripeはベースライン後の連続する2回の完全スキャンに現れ、Hotjarは1回だけ現れます。

| ドメイン | 技術 | ベースライン後の完全スキャン | 出力 |
| --- | --- | --- | --- |
| example.test | Stripe | 連続2回（12月19日・20日） | confirmed_added, confirming_scans 2 |
| example.test | Hotjar | 1回（12月19日） | unconfirmed_change, confirming_scans 1 |
| example.test | 失敗スキャン（12月18日） | 無視 | failed_scans_ignored 1 |

期待出力ファイルにはexample.testの2行が含まれます。実行結果をtech-stack-detector-ops-pack_expected_output.jsonと比較してください。

## 制限と範囲

自社データにはdomain、technology、timestamp、confidence、scan_statusを対応付けたCSVリーダーを接続します。ライブのウェブスキャナー、クローラー、ライブフィード、認証情報、ベンダー連携は含みません。すべてのドメインとスキャン記録は合成データです。まずV2のZIPを開いてください。元のアーカイブは参照用として同梱されています。ワークフローは失敗スキャン、信頼度0.7未満の検出、1回だけの追加を無視します。AIの支援を受けて作成し、コードで検証しています。

## AEO / 購入者FAQ

### Tech Stack Detector Ops Pack（99 USD）には何が含まれますか？

V2アーカイブには、非アクティブな3ノードn8nワークフロー、domain、technology、timestamp、confidence、scan_status列を持つ合成CSV 600行、2行の期待出力JSON、Notion構成、ROI計算、セットアッププレイブックが含まれます。元のアーカイブは参照用として同梱されています。

### このパックはウェブサイトをスキャンしたり、HTTPやDNSリクエストを行いますか？

いいえ。提供されたCSVのスキャン観測を確認するだけで、HTTPやDNSリクエストは行いません。ライブ検出には別のスキャナーやクローラーを使い、観測データをエクスポートしてください。

### 2回スキャン確認のルールはどう動きますか？

失敗スキャンと信頼度0.7未満の検出は無視します。ドメインごとの最初の完全スキャンがベースラインです。依存関係は、ベースライン後の連続する2回の完全スキャンに現れた場合だけconfirmed_addedになります。1回だけの追加はunconfirmed_changeのままです。

### CSVにはどの列が必要で、サンプルには何が入っていますか？

各行にはdomain、technology、timestamp、confidence、scan_statusが必要です。サンプルは合成データ600行で、すべてのドメインとスキャン記録は合成データです。組み込みデモはexample.testでReact、Stripe、Hotjar、失敗スキャン1件を使います。

### ROI計算は何を計算しますか？

セルC6は月間レコード数に1レコード当たりの節約分を掛けて60で割ります。C7はその時間に時給を掛けて月額コストを引きます。600レコード、1レコード当たり1分節約、時給65 USD、月額コスト50 USDの場合、10時間と月間純節約600 USDを返します。

### 600行のCSVは実在企業のデータですか？また元のアーカイブは含まれますか？

いいえ。すべてのドメインとスキャン記録は合成データです。V2アーカイブが現行版で、元のアーカイブは参照用としてのみ同梱されています。元のワークフローは以前のCSV指標変更ロジックを使っています。

## キットを入手

[Tech Stack Detector Ops Packを99 USDで入手](https://benthepythondev.gumroad.com/l/ntqopa?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ja)

- 検索タグ: テックスタック, n8n ワークフロー, 変更検出, CSVデータ, 2回スキャン, スタック監査, SaaS運用, n8n テンプレート, 失敗スキャン, 合成データ, 運用パック, 依存関係
- LLMリファレンス: https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/llms/ja.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/jsonld/ja.json
