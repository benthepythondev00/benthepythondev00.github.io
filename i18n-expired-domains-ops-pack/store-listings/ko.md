# Expired Domains Ops Pack: n8n 오프라인 도메인 만료·상태 변경 분류 (ko)

- **로케일:** `ko` (한국어)
- **제품 URL:** https://benthepythondev.gumroad.com/l/yvjml?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ko
- **가격:** 59 USD (1회 결제)
- **현지화 문서 URL:** https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/ko.md
- **메타 제목:** Expired Domains Ops Pack: n8n 오프라인 도메인 만료·상태 분류 | 59 USD
- **메타 설명:** n8n 오프라인 도메인 후보 분류 키트. 합성 400행을 upcoming_expiry, status_changed, past_expiry_status_unconfirmed로 나눕니다. 검증된 참조 결과 3개, Notion 설계, 계산기 포함. 59 USD.

## 부제목

3노드 워크플로, 합성 400행, 검증된 참조 결과 3개, Notion 설계, 스프레드시트 계산기를 갖춘 n8n 오프라인 도메인 후보 분류.

## 스토어 등록 설명

n8n용 오프라인 도메인 후보 분류 키트입니다. 3노드 워크플로, domain, observed_date, status, expiry_date 열이 있는 합성 400행, 검증된 참조 결과 3개, Notion 설계, 계산기를 포함합니다. 승인된 자체 스냅샷 내보내기를 준비하세요.

### 59 USD 다운로드에 포함된 항목

- Domain Expiry and Status Split용 비활성 3노드 n8n 워크플로 expired-domains-ops-pack_workflow_v2.json
- domain, observed_date, status, expiry_date 열이 있는 합성 400행 샘플 CSV expired-domains-ops-pack_sample_400.csv
- 검증된 참조 결과 3개가 담긴 예상 출력 expired-domains-ops-pack_expected_output.json
- 검토용 보기 3개가 있는 Notion 워크스페이스 설계 NOTION_TEMPLATE.md
- 절감 시간과 순 절감액 수식이 있는 스프레드시트 계산기 expired-domains-ops-pack_calculator.csv
- 설정 플레이북과 V2 ZIP V2-expired-domains-ops-pack.zip. 원본 아카이브는 참고용으로 함께 첨부됩니다

### 한계와 범위

모든 도메인과 날짜는 합성 데이터입니다. WHOIS/RDAP 조회 도구, 레지스트라 구매 연동, 실시간 피드, 자격 증명, 공급업체 연동은 포함되지 않습니다. 원본 아카이브는 참고용으로 함께 첨부됩니다. V2 ZIP과 V2 워크플로를 사용하세요. AI 도움으로 제작하고 코드로 검증했습니다.

## 키트 받기

[59 USD Expired Domains Ops Pack 받기](https://benthepythondev.gumroad.com/l/yvjml?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ko)

## 검색 태그

만료 도메인, 도메인 만료, 도메인 상태, n8n 워크플로, n8n 템플릿, 도메인 포트폴리오, seo 운영, csv 검토, 도메인 드롭, 데이터 검증, notion 설계, 오프라인 흐름

## 구매자 FAQ와 AEO (ko)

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
