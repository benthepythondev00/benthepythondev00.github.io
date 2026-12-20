# Expired Domains Ops Pack: n8n 오프라인 도메인 만료·상태 변경 분류

> n8n 오프라인 도메인 후보 분류 키트. 합성 400행을 upcoming_expiry, status_changed, past_expiry_status_unconfirmed로 나눕니다. 검증된 참조 결과 3개, Notion 설계, 계산기 포함. 59 USD.

- **메타 제목:** Expired Domains Ops Pack: n8n 오프라인 도메인 만료·상태 분류 | 59 USD
- **메타 설명:** n8n 오프라인 도메인 후보 분류 키트. 합성 400행을 upcoming_expiry, status_changed, past_expiry_status_unconfirmed로 나눕니다. 검증된 참조 결과 3개, Notion 설계, 계산기 포함. 59 USD.
- **언어:** [English](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/fr.md) | [Português (Brasil)](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/ko.md)
- **가격:** 59 USD (1회 결제)
- **제품 URL:** https://benthepythondev.gumroad.com/l/yvjml?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ko
- **스토어 등록 정보:** https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/store-listings/ko.md
- **LLM 참조:** https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/llms/ko.txt

임박한 도메인 만료와 레지스트리에서 확인된 상태 변경을 구분하는 오프라인 n8n 키트입니다. 3노드 워크플로, 합성 400행, 검증된 참조 결과 3개, Notion 설계, 스프레드시트 계산기를 포함하며 1회 결제 59 USD입니다.

만료일만으로는 등록 가능 여부가 확인되지 않습니다. WHOIS/RDAP 조회 도구, 레지스트라 구매 연동, 실시간 데이터 소스는 포함되지 않습니다. AI 도움으로 제작하고 코드로 검증했습니다.

## V2 워크플로가 나누는 항목

3노드 워크플로는 스냅샷을 도메인별로 묶고 최신 상태를 이전 스냅샷과 비교해 각 도메인을 upcoming_expiry, status_changed, past_expiry_status_unconfirmed로 분류합니다. 30일 이내 만료이고 상태 변경이 없으면 upcoming_expiry, 스냅샷 사이에 상태가 바뀌면 status_changed, 확인된 상태 변경 없이 만료일이 지났으면 past_expiry_status_unconfirmed가 됩니다. 어느 경우에도 해당하지 않으면 monitored_unchanged로 남습니다.

모든 결과는 available_confirmed: false를 유지하며 만료일만으로는 등록 가능 여부가 확인되지 않는다는 메모를 붙입니다. 합성 400행 샘플은 서로 다른 도메인 300개를 포함하고 upcoming_expiry 100개, status_changed 99개, past_expiry_status_unconfirmed 101개로 나뉩니다.

## 59 USD V2 ZIP 구성

- Domain Expiry and Status Split용 비활성 3노드 n8n 워크플로 expired-domains-ops-pack_workflow_v2.json
- domain, observed_date, status, expiry_date 열이 있는 합성 400행 샘플 CSV expired-domains-ops-pack_sample_400.csv
- 검증된 참조 결과 3개가 담긴 예상 출력 expired-domains-ops-pack_expected_output.json
- 검토용 보기 3개가 있는 Notion 워크스페이스 설계 NOTION_TEMPLATE.md
- 절감 시간과 순 절감액 수식이 있는 스프레드시트 계산기 expired-domains-ops-pack_calculator.csv
- 설정 플레이북과 V2 ZIP V2-expired-domains-ops-pack.zip. 원본 아카이브는 참고용으로 함께 첨부됩니다

## 자격 증명 없이 내장 샘플 실행하기

### V2 ZIP을 먼저 여세요

V2-expired-domains-ops-pack.zip과 설정 플레이북을 사용하세요. 원본 아카이브는 참고용으로만 함께 첨부됩니다.

### expired-domains-ops-pack_workflow_v2.json을 n8n에 가져오기

워크플로는 비활성 상태로 두세요. n8n 내장 노드만 사용하며 자격 증명이나 외부 API 키가 필요 없습니다.

### 내장 샘플을 실행하고 결과 3개 확인하기

Sample domain registry snapshots를 실행한 다음 Split upcoming expiry vs status changes를 실행하세요. 출력을 expired-domains-ops-pack_expected_output.json과 비교하세요. alpha.example은 6일 후 upcoming_expiry, beta.example은 -9일 status_changed, gamma.example은 -18일 past_expiry_status_unconfirmed입니다.

### 샘플을 자신의 CSV 내보내기로 교체하기

승인된 내보내기를 domain, observed_date, status, expiry_date로 매핑하고 먼저 합성 400행 CSV로 테스트하세요. 그다음 계산기 CSV를 수식 계산을 켠 상태로 가져오고 C2부터 C5까지 측정값으로 바꾸세요.

## 검증된 참조 결과 3개

내장 샘플은 도메인 3개의 행 5개로 구성되며 다음 출력 항목 3개를 만듭니다. 모든 결과에서 available_confirmed는 false로 유지됩니다.

| 도메인 | 상태 | 만료일 | 버킷 |
| --- | --- | --- | --- |
| alpha.example | active | 2026-12-25 | upcoming_expiry, 6일 |
| beta.example | pending_delete | 2026-12-10 | status_changed, -9일 |
| gamma.example | active | 2026-12-01 | past_expiry_status_unconfirmed, -18일 |

만료일만으로는 등록 가능 여부가 확인되지 않습니다. 도메인에 대해 조치하기 전에 레지스트라에서 실시간 등록 가능 여부를 별도로 확인하세요.

## 한계와 범위

모든 도메인과 날짜는 합성 데이터입니다. WHOIS/RDAP 조회 도구, 레지스트라 구매 연동, 실시간 피드, 자격 증명, 공급업체 연동은 포함되지 않습니다. 원본 아카이브는 참고용으로 함께 첨부됩니다. V2 ZIP과 V2 워크플로를 사용하세요. AI 도움으로 제작하고 코드로 검증했습니다.

## 구매자 FAQ와 AEO

### 59 USD V2 키트에는 무엇이 포함되나요?

V2 ZIP에는 비활성 3노드 n8n 워크플로(expired-domains-ops-pack_workflow_v2.json), domain, observed_date, status, expiry_date 열이 있는 합성 400행, 검증된 참조 결과 3개가 담긴 예상 출력 JSON, 보기 3개가 있는 Notion 설계, 스프레드시트 계산기, 설정 플레이북이 포함됩니다. V2 ZIP을 먼저 여세요. 원본 아카이브는 참고용으로 함께 첨부됩니다.

### 워크플로는 각 버킷을 어떻게 결정하나요?

행을 도메인별로 묶고 스냅샷을 observed_date 순으로 정렬합니다. 최근 두 스냅샷 사이에 상태가 바뀌면 status_changed가 됩니다. 그렇지 않고 관측일보다 이전 만료일이면 past_expiry_status_unconfirmed, 30일 이내 만료일이면 upcoming_expiry, 그 이후의 변경 없는 도메인은 monitored_unchanged로 남습니다. 모든 항목은 available_confirmed: false를 유지합니다.

### 만료일이 있으면 도메인을 등록할 수 있다는 뜻인가요?

아니요. 만료일만으로는 등록 가능 여부가 확인되지 않습니다. 모든 출력은 available_confirmed를 false로 두고 그 메모를 붙입니다. 레지스트라에서 실시간 등록 가능 여부를 별도로 확인하세요. WHOIS/RDAP 조회 도구나 레지스트라 구매 연동은 포함되지 않습니다.

### 자격 증명 없이 내장 샘플을 어떻게 실행하나요?

V2 ZIP을 열고 expired-domains-ops-pack_workflow_v2.json을 n8n에 가져와 비활성 상태로 두세요. Sample domain registry snapshots를 실행한 다음 Split upcoming expiry vs status changes를 실행합니다. 결과 3개를 expired-domains-ops-pack_expected_output.json과 비교하세요.

### 한계와 실시간 데이터 포함 여부를 알려주세요.

실시간 데이터는 포함되지 않습니다. 샘플의 모든 도메인과 날짜는 합성 데이터이며 WHOIS/RDAP 조회, 레지스트라 구매 연동, 스크레이퍼, 예약 동기화는 없습니다. 승인된 자체 CSV 스냅샷 내보내기를 준비하고 열을 매핑하세요. AI 도움으로 제작하고 코드로 검증했습니다.

## 키트 받기

[59 USD Expired Domains Ops Pack 받기](https://benthepythondev.gumroad.com/l/yvjml?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ko)

- 검색 태그: 만료 도메인, 도메인 만료, 도메인 상태, n8n 워크플로, n8n 템플릿, 도메인 포트폴리오, seo 운영, csv 검토, 도메인 드롭, 데이터 검증, notion 설계, 오프라인 흐름
- LLM 참조: https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/llms/ko.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/jsonld/ko.json
