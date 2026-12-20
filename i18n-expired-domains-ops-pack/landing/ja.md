# Expired Domains Ops Pack: n8n でドメイン期限とステータス変更をオフライン分類

> n8n 向けオフラインのドメイン候補トリアージ。400 行の合成データを upcoming_expiry、status_changed、past_expiry_status_unconfirmed に分類。参照結果 3 件、Notion 設計、計算シート付き。59 USD。

- **メタタイトル:** Expired Domains Ops Pack: n8n でオフライン分類、ドメイン期限と状態変更 | 59 USD
- **メタ説明:** n8n 向けオフラインのドメイン候補トリアージ。400 行の合成データを upcoming_expiry、status_changed、past_expiry_status_unconfirmed に分類。参照結果 3 件、Notion 設計、計算シート付き。59 USD。
- **言語:** [English](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/fr.md) | [Português (Brasil)](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/ko.md)
- **価格:** 59 USD（買い切り）
- **商品 URL:** https://benthepythondev.gumroad.com/l/yvjml?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ja
- **ストア掲載文:** https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/store-listings/ja.md
- **LLM リファレンス:** https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/llms/ja.txt

近づいたドメイン期限と、レジストリで確認されたステータス変更を分けるオフライン n8n キットです。3 ノードのワークフロー、合成データ 400 行、検証済みの参照結果 3 件、Notion 設計、表計算シートの計算機を含み、買い切り 59 USD です。

期限日だけで登録可能とは確認できません。WHOIS/RDAP 照会ツール、レジストラの購入連携、ライブデータソースは含まれません。AI の支援を受けて作成し、コードで検証しています。

## V2 ワークフローが分けるもの

3 ノードのワークフローはスナップショットをドメインごとにまとめ、最新のステータスを前回のスナップショットと比べて、各ドメインを upcoming_expiry、status_changed、past_expiry_status_unconfirmed に分類します。30 日以内の期限でステータス変更がなければ upcoming_expiry、スナップショット間でステータスが変われば status_changed、確認されたステータス変更のない期限切れは past_expiry_status_unconfirmed に入ります。いずれにも該当しない場合は monitored_unchanged のままです。

各結果は available_confirmed: false を保ち、期限日だけでは登録可能を確認できない旨の注記を付けます。合成データ 400 行のサンプルは 300 個の一意なドメインを含み、100 件の upcoming_expiry、99 件の status_changed、101 件の past_expiry_status_unconfirmed に分かれます。

## 59 USD の V2 ZIP に含まれるもの

- Domain Expiry and Status Split 用の非アクティブな 3 ノード n8n ワークフロー expired-domains-ops-pack_workflow_v2.json
- domain、observed_date、status、expiry_date 列を持つ合成データ 400 行のサンプル CSV expired-domains-ops-pack_sample_400.csv
- 検証済みの参照結果 3 件を含む期待出力 expired-domains-ops-pack_expected_output.json
- レビュー用 3 ビューを持つ Notion ワークスペース設計 NOTION_TEMPLATE.md
- 節約時間と純節約額の数式を含む表計算シートの計算機 expired-domains-ops-pack_calculator.csv
- セットアップ用プレイブックと V2 ZIP V2-expired-domains-ops-pack.zip。元のアーカイブは参照用として同梱されます

## 認証情報なしで組み込みサンプルを実行する

### 先に V2 ZIP を開く

V2-expired-domains-ops-pack.zip と付属のセットアッププレイブックを使います。元のアーカイブは参照用としてのみ同梱されています。

### expired-domains-ops-pack_workflow_v2.json を n8n にインポートする

ワークフローは非アクティブのままにします。n8n の組み込みノードだけを使い、認証情報も外部 API キーも不要です。

### 組み込みサンプルを実行して 3 件の結果を確認する

Sample domain registry snapshots の後に Split upcoming expiry vs status changes を実行します。出力を expired-domains-ops-pack_expected_output.json と比べます。alpha.example は 6 日後の upcoming_expiry、beta.example は -9 日の status_changed、gamma.example は -18 日の past_expiry_status_unconfirmed です。

### サンプルを自分の CSV 出力に置き換える

認可済みの出力を domain、observed_date、status、expiry_date にマッピングし、まず合成データ 400 行の CSV でテストします。次に計算機 CSV を数式評価を有効にしてインポートし、C2 から C5 を実測値に置き換えます。

## 検証済みの参照結果 3 件

組み込みサンプルは 3 ドメインの 5 行で、次の 3 件の出力を生成します。すべての結果で available_confirmed は false のままです。

| ドメイン | ステータス | 期限 | バケット |
| --- | --- | --- | --- |
| alpha.example | active | 2026-12-25 | upcoming_expiry、6 日 |
| beta.example | pending_delete | 2026-12-10 | status_changed、-9 日 |
| gamma.example | active | 2026-12-01 | past_expiry_status_unconfirmed、-18 日 |

期限日だけで登録可能とは確認できません。ドメインに対して行動する前に、レジストラで現在の登録可否を別途確認してください。

## 制限と範囲

ドメインと日付はすべて合成データです。WHOIS/RDAP 照会ツール、レジストラの購入連携、ライブフィード、認証情報、ベンダー連携は含まれません。元のアーカイブは参照用として同梱されています。V2 ZIP と V2 ワークフローを使ってください。AI の支援を受けて作成し、コードで検証しています。

## 購入者向け FAQ と AEO

### 59 USD の V2 キットには何が含まれますか？

V2 ZIP には、非アクティブな 3 ノード n8n ワークフロー（expired-domains-ops-pack_workflow_v2.json）、domain、observed_date、status、expiry_date 列を持つ合成データ 400 行、検証済みの参照結果 3 件を含む期待出力 JSON、3 ビューの Notion 設計、表計算シートの計算機、セットアップ用プレイブックが含まれます。先に V2 ZIP を開いてください。元のアーカイブは参照用として同梱されています。

### ワークフローは各バケットをどう決めますか？

行をドメインごとにまとめ、スナップショットを observed_date 順に並べます。最新 2 回のスナップショット間でステータスが変われば status_changed になります。そうでなければ、観測日より前の期限は past_expiry_status_unconfirmed、30 日以内の期限は upcoming_expiry、それ以降の未変更ドメインは monitored_unchanged のままです。各項目は available_confirmed: false のままです。

### 期限日はドメインが登録可能という意味ですか？

いいえ。期限日だけで登録可能とは確認できません。出力はすべて available_confirmed を false にし、その注記を付けます。レジストラでライブの登録可否を別途確認してください。WHOIS/RDAP 照会ツールやレジストラの購入連携は含まれません。

### 認証情報なしで組み込みサンプルを実行するには？

V2 ZIP を開き、expired-domains-ops-pack_workflow_v2.json を n8n にインポートして非アクティブのままにします。Sample domain registry snapshots の後に Split upcoming expiry vs status changes を実行し、3 件の結果を expired-domains-ops-pack_expected_output.json と比べます。

### 制限と、ライブデータの有無を教えてください。

ライブデータは含まれません。サンプルのドメインと日付はすべて合成データで、WHOIS/RDAP 照会、レジストラの購入連携、スクレイパー、定期同期はありません。認可済みの CSV スナップショット出力をご用意いただき、列をマッピングしてください。AI の支援を受けて作成し、コードで検証しています。

## キットを入手

[59 USD の Expired Domains Ops Pack を入手](https://benthepythondev.gumroad.com/l/yvjml?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ja)

- 検索タグ: 期限切れドメイン, ドメイン期限, ドメイン状態, n8nワークフロー, n8nテンプレート, ドメインポートフォリオ, seo運用, csv確認, ドメインドロップ, データ検証, notion設計, オフライン処理
- LLM リファレンス: https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/llms/ja.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/jsonld/ja.json
