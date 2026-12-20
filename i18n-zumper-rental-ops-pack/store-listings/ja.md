# Zumper Rental Ops Pack：n8nで家賃改定レビュー、600件の観測データとセットアップガイド (ja)

- **ロケール:** `ja` (日本語)
- **商品URL:** https://benthepythondev.gumroad.com/l/qulzg?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ja
- **価格:** 99 USD（買い切り）
- **ローカライズ版ランディングコピー:** https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/ja.md
- **LLM向けリファレンス:** https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/llms/ja.txt
- **無料MITスターターCLI:** https://github.com/benthepythondev00/zumper-rental-ops-pack-starter
- **メタタイトル:** Zumper Rental Ops Pack（n8n家賃改定レビュー + 600行CSV）| 99 USD
- **メタ説明:** 手動n8n変更レビューキット：非アクティブなワークフロー、月額家賃の合成観測データ600件、期待フラグ2件、レビューシート、時間予算計算ツール、セットアップガイド。買い切り99 USD。

## サブタイトル

月額家賃の観測データ向け手動n8n変更レビューキット（合成データ600行、10%フラグ）、買い切り99 USD

## ストア説明

月額家賃の継続観測をIDと単位ごとに比較し、n8nで10%以上の変動をフラグして表計算ソフトやNotionでレビューする、物件管理者と賃貸チーム向けの手動運用キット。

### 99 USDのZIPに含まれるもの

- 月額家賃の連続観測をIDと単位ごとに比較し、どちら方向でも10%以上の変動をフラグする非アクティブなn8nワークフロー
- 月額家賃の合成観測データ600件を含むobservations.csvと、例示フラグ2件（+20%と-25%）を含むexpected.csv
- 表計算ソフトやNotionでトリアージするためのレビューシート（review_queue.csv）
- 節約時間と月間純節約額の実用的な数式を含む時間予算計算ツール（time_budget.csv）
- インポート、フィールド割り当て、制限を説明するセットアップガイド（START_HERE.md）。元のアーカイブは参照用としてZIP内に残ります
- 元のアーカイブは参照用として利用できます。そのワークフローは設定が空で、新しいガイドとワークフローを使用します

### 制限と範囲

ライブフィード、スクレイパー、ダウンローダー、定期同期、Google Sheetsとの接続は含まれません。権限のある自分の月額家賃エクスポートまたは600件の合成観測を使用してください。このキットは家賃改定の行をレビューするもので、Zumperから物件情報を取得せず、データAPIを呼び出さず、データベースも読みません。元のアーカイブは参照用としてZIP内に残り、そのワークフローは設定が空です。新しいガイドとワークフローを使用してください。Zumperとは提携しておらず、承認も受けていない独立キットです。AIの支援を受けて作成しました。

## 行動喚起

[Zumper Rental Ops Packを買い切り99 USDで入手](https://benthepythondev.gumroad.com/l/qulzg?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ja)

## 検索タグ

zumper n8n, 家賃改定, 月額家賃, n8n workflow, n8n template, 家賃レビュー, 観測600件, csvデータ, notionシート, 時間予算csv, 10%フラグ, 手動キット

## 購入者向けQ&A (ja)

### このパックはZumperのライブ物件情報を取得したり家賃データを取得したりしますか？

いいえ。権限のある自分の月額家賃エクスポート向けの手動n8n変更レビューキットです。ライブフィード、スクレイパー、ダウンローダー、定期同期、Google Sheetsとの接続は含まれません。組み込みの4件の観測は認証情報なしで実行でき、600行のサンプルは合成データです。

### 99 USDのキットには何が入っていますか？

START-HERE ZIPには、非アクティブなn8nワークフロー（review_workflow.json）、月額家賃の合成観測データ600件（observations.csv）、例示フラグ2件（+20%と-25%）を含むexpected.csv、表計算ソフトやNotion向けのレビューシート（review_queue.csv）、時間予算計算ツール（time_budget.csv）、セットアップガイド（START_HERE.md）が含まれます。元のアーカイブはワークフロー設定が空の状態で参照用として残ります。

### ワークフローは家賃の変動をどうフラグしますか？

IDと単位ごとに連続観測を比較し、どちら方向でも10%以上の変動をフラグします。組み込み例では、Harbor studio 1が1,800 USDから始まり、2,160 (+20%)に上昇し、横ばいの後、1,620 (-25%)に下落します。横ばいの観測はアラートを出さず、1件だけの観測には比較対象がありません。同じ時刻の矛盾する観測は実行を停止します。observations.csv全体では、600件の合成観測のうち300件がフラグを生成します。10%のしきい値はどちら方向でも境界を含みます。変更するにはFlag material changesのminimumPercentを編集してください。

### 自分の月額家賃エクスポートを使えますか？

はい。CSVリーダーを接続し、権限のある自分のエクスポートを同じ列に割り当てます。idは改定をまたいで安定させ、entity_nameは説明的に、monthly_rentは正の数値に、unitは統一（USD）し、captured_atはタイムゾーン付きのISOタイムスタンプにします。金額は先に同じ単位へ換算します。同じ単位と同じ賃貸期間で比較し、広告家賃と入居時の特典を分けて確認します。自分のデータの前に、600件の合成観測でインポートとフィールド割り当てを確認してください。

### パックの価格と購入方法を教えてください。

パックはGumroadでUSDの買い切り99 USDです。決済とデジタル配信は販売事業者としてGumroadが担当します。購入後はまずSTART-HERE ZIPを開き、review_workflow.jsonをn8nにインポートして認証情報なしで手動実行してください。
