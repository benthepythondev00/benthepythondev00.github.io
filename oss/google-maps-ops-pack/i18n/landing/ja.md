# Google マップのビジネススナップショットを Python コマンド 1 つで監査

> n8n 手動変更レビューキット：非アクティブな 3 ノードワークフロー、合成観測 450 件、期待されるフラグ、レビュー用ワークシート、時間予算計算ツール、セットアップガイド。79 USD 買い切り。

- **メタタイトル:** Google Maps Ops Pack（n8n 変更レビュー + 450 行 CSV）| 79 USD
- **メタ説明:** n8n 手動変更レビューキット：非アクティブな 3 ノードワークフロー、合成観測 450 件、期待されるフラグ、レビュー用ワークシート、時間予算計算ツール、セットアップガイド。79 USD 買い切り。
- **言語:** [English](https://benthepythondev00.github.io/oss/google-maps-ops-pack/README.md) | [Deutsch](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/de.md) | [Español](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/es.md) | [Français](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/ja.md) | [한국어](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/ko.md)

MIT ライセンスの無料 CLI です。Google マップのビジネスエクスポートを読み込み、各行を検証し、プロフィール完全性を 0 から 100 で採点し、カテゴリ別・都市別の中央値とレビュー数・評価を比較し、機会スコアと次のアクションを設定して、拡張 CSV、Markdown サマリー、JSON を書き出します。n8n、Postman、スクリプト向けに、同じ採点済み行をローカルの読み取り専用 JSON API から提供します。

MIT ライセンス。Python 3.9 以上。標準ライブラリのみで、API キーもネットワーク呼び出しも不要です。

## mapsops が行うこと

`mapsops.py` は外部依存のない Python 3.9+ のコマンドラインツールで、Google マップのビジネススナップショット CSV を監査します。`place_id`、`name`、`city`、`category`、`rating`、`review_count` が必要で、連絡先、営業時間、座標、州、`captured_at` の任意列を受け付けます。重複する place ID と不正な数値は CSV の行番号付きで拒否し、追加列は拡張出力に保持します。各行に `profile_score`、`opportunity_score`、カテゴリ別・都市別の中央値、レビューと評価の差、レビュー層、フラグ、1 つの `next_action` を付与します。

### 繰り返し可能なローカル SEO トリアージ向け

同じ入力からは同じ採点ファイルが生成されます。不完全なプロフィールは補完されずフラグが付き、電話、ウェブサイト、住所、営業時間、座標、評価が欠けていれば空のままです。サンプル `examples/businesses.csv` には 4 都市・3 カテゴリの架空の企業 14 社が入り、出力で全種類のフラグが発生します。

ローカル API は `python3 mapsops.py serve examples/businesses.csv --port 8765` で起動します。ルートは `GET /businesses`、`GET /businesses/{place_id}`、`GET /summary`、`GET /schema`、`GET /health` です。OpenAPI 3.1、Postman v2.1、`SKILL.md` も同じリポジトリに含まれます。

### 実行ごとのファイル

- `reports/audit.csv`: 計算済みの全列を持つ拡張行
- `reports/summary.md`: 中央値、フラグ、上位の機会
- `reports/audit.json`: スクリプト向けの採点済み行とサマリー

## クイックスタート

### 公開リポジトリをクローン

Python 3.9 以上。インストールするものはありません。

```bash
git clone https://github.com/benthepythondev00/google-maps-ops-pack-starter.git
cd google-maps-ops-pack-starter
```

### スナップショット CSV を監査

自分のエクスポートまたは同梱の架空サンプルを渡し、出力パスを指定します。

```bash
python3 mapsops.py examples/businesses.csv --csv reports/audit.csv --md reports/summary.md --json reports/audit.json
```

コマンドは Markdown サマリーを出力します。同梱サンプルでは企業 14 社、都市 4 件、平均評価 4.47、総レビュー 1,294 件、中央値 58 件、平均プロフィールスコア 91.1、すべてのフラグ種別を報告します。

### 採点済み行をローカルで提供

n8n、Postman、スクリプト向けにループバックで読み取り専用 JSON API を起動します。API キーも外部リクエストも不要です。

```bash
python3 mapsops.py serve examples/businesses.csv --port 8765
curl -sS http://127.0.0.1:8765/summary
```

テストは `python3 -m unittest discover -s tests -v` で実行します。スターターには数式、検証、CLI 出力、HTTP ルートを確認する 37 件のテストが含まれます。

## サンプル実行の結果

同梱の [businesses.csv](https://benthepythondev00.github.io/oss/google-maps-ops-pack/examples/businesses.csv) には架空の企業 14 社が入っています。サマリーは都市 4 件、カテゴリ 3 件、平均評価 4.47、総レビュー 1,294 件、企業あたりのレビュー中央値 58 件、平均プロフィールスコア 91.1 を報告します。

- **14** 採点した企業
- **4** 対象都市
- **3** 対象カテゴリ
- **91.1** 平均プロフィールスコア
- **13** 発生したフラグ種別

### 14 行サンプルのフラグ

サンプルでは missing_phone (1)、missing_website (1)、missing_address (1)、missing_hours (2)、missing_coordinates (2)、missing_rating (2)、low_reviews (3)、no_reviews (2)、below_market_reviews (7)、rating_risk (2)、below_market_rating (5)、duplicate_phone (2)、duplicate_website (2) が発生します。フラグはスクリーニング用のヒューリスティックで、順位や評価ではありません。

## コマンドと出力

| コマンド | 書き出す内容または返す内容 |
| --- | --- |
| `python3 mapsops.py INPUT --csv audit.csv --md summary.md --json audit.json` | 採点済みスナップショットの拡張 CSV、Markdown サマリー、JSON |
| `python3 mapsops.py serve INPUT --port 8765` | 127.0.0.1 で動くローカル読み取り専用 JSON API（/businesses、/businesses/{place_id}、/summary、/schema、/health） |
| `--low-reviews N`（既定 10） | このレビュー数を下回る行に `low_reviews` を付ける |
| `--rating-risk N`（既定 4.0） | レビュー 5 件以上の行で評価がこれを下回ると `rating_risk` を付ける |

不正な数値があると CSV の行番号と終了コード 2 で停止し、出力ファイルは書きません。重複する `place_id` は拒否されます。OpenAPI 3.1 は `openapi-3.1.json`、Postman Collection v2.1 は `postman_collection.json` にあります。

## 無料 CLI が行わないこと

- リスティングの取得、Google マップのスクレイピング、データ API の呼び出し、データベースの読み込みは行いません。渡された CSV だけを計算します。
- フラグとスコアはスクリーニング用のヒューリスティックで、順位、査定、プロフィール変更による表示向上の約束ではありません。レビュー数が少ないのは新しい店舗や小さいカテゴリの可能性があります。
- サンプルの 14 行は架空です。フラグに基づいて行動する前に自分のエクスポートに置き換えてください。
- 有料の Google Maps Ops Pack は、経路リクエスト向けの別商品である手動 n8n 変更レビューキットです。ライブフィード、スクレイパー、ダウンローダー、定期同期、接続済み Google Sheets 統合は含まれません。

## よくある質問

### mapsops CLI は本当に無料ですか？

はい。CLI とローカル JSON API は MIT ライセンスで、アカウント、API キー、割り当て、ネットワーク呼び出しなしで動作します。Gumroad の任意の Google Maps Ops Pack は別の 79 USD 買い切り商品で、非アクティブな 3 ノード n8n 変更レビューワークフロー、合成観測 450 件、expected.csv、レビュー用ワークシート、時間予算計算ツール、セットアップガイドが含まれます。

### mapsops に必要な CSV 列は？

必須列は place_id、name、city、category、rating、review_count です。任意列は state、phone、website、address、has_hours、latitude、longitude、captured_at（YYYY-MM-DD）です。追加列は拡張 CSV に保持されます。

### スコアとフラグはどう計算されますか？

profile_score はカテゴリ 10、電話 15、ウェブサイト 15、住所 15、営業時間 10、座標 10、州 5、評価あり 10、レビュー 1 件以上 10 を加え、最大 100 です。opportunity_score は missing_phone 15、missing_website 15、missing_address 5、missing_hours 5、missing_coordinates 5、no_reviews 15、low_reviews 10、below_market_reviews 10、rating_risk 15、below_market_rating 5 を加え、100 で上限になります。中央値はカテゴリと都市ごとにグループ化します。

### mapsops は Google マップをスクレイピングしたりデータをアップロードしたりしますか？

いいえ。渡された CSV だけを読み、指定した出力パスにだけ書き、serve を実行したときだけループバック HTTP サーバーを起動します。Google、Apify、その他のサービスは呼び出しません。

### 79 USD の Google Maps Ops Pack には何が含まれますか？

現在の Gumroad リスティングには START-HERE ZIP が含まれ、START_HERE.md、review_workflow.json（非アクティブな 3 ノード n8n ワークフロー）、observations.csv（合成観測 450 件）、expected.csv（検証済みフラグ 2 件、+20% と -25%）、review_queue.csv（スプレッドシートや Notion 用ワークシート）、time_budget.csv（数式 =B2*B3/60*B4-B5）が入ります。元のアーカイブはフロー設定が空の状態で参照用に残ります。ライブフィード、スクレイパー、ダウンローダー、定期同期、接続済み Google Sheets 統合は含まれません。AI 支援で作成されました。

## Google Maps Ops Pack、79 USD 買い切り

有料パックには、経路リクエスト向けの非アクティブな 3 ノード n8n 変更レビューワークフロー、期待されるフラグ付きの合成観測 450 件、スプレッドシートや Notion 用のレビュー用ワークシート、時間予算計算ツール、セットアップガイドが追加されます。無料の MIT CLI とローカル JSON API は GitHub で無料のままです。

- **79 USD パックを入手:** https://benthepythondev.gumroad.com/l/boyksz?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ja
- **スターターリポジトリを読む:** https://benthepythondev00.github.io/oss/google-maps-ops-pack/README.md
- **無料 MIT スターターリポジトリ:** https://github.com/benthepythondev00/google-maps-ops-pack-starter
- **ローカライズ版ドキュメント URL:** https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/ja.md
- **ストア説明:** https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/store-listings/ja.md

## リポジトリのファイル

- [mapsops.py](https://benthepythondev00.github.io/oss/google-maps-ops-pack/mapsops.py)
- [README.md](https://benthepythondev00.github.io/oss/google-maps-ops-pack/README.md)
- [SKILL.md](https://benthepythondev00.github.io/oss/google-maps-ops-pack/SKILL.md)
- [llms.txt](https://benthepythondev00.github.io/oss/google-maps-ops-pack/llms.txt)
- [openapi-3.1.json](https://benthepythondev00.github.io/oss/google-maps-ops-pack/openapi-3.1.json)
- [postman_collection.json](https://benthepythondev00.github.io/oss/google-maps-ops-pack/postman_collection.json)
- [apis.json](https://benthepythondev00.github.io/oss/google-maps-ops-pack/apis.json)
- [context7.json](https://benthepythondev00.github.io/oss/google-maps-ops-pack/context7.json)
- [examples/businesses.csv](https://benthepythondev00.github.io/oss/google-maps-ops-pack/examples/businesses.csv)
- [tests/test_mapsops.py](https://benthepythondev00.github.io/oss/google-maps-ops-pack/tests/test_mapsops.py)
- [scripts/build_i18n_docs.py](https://benthepythondev00.github.io/oss/google-maps-ops-pack/scripts/build_i18n_docs.py)
- [LICENSE](https://benthepythondev00.github.io/oss/google-maps-ops-pack/LICENSE)

2026-12-20 に benthepythondev が公開。Google Maps Ops Pack の無料スターター。
