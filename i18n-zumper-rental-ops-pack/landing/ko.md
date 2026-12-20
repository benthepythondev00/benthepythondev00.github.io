# Zumper Rental Ops Pack: n8n 월세 변경 검토, 600개 관측 및 설정 가이드 | 99 USD

> 수동 n8n 변경 검토 키트: 비활성 워크플로, 월세 합성 관측 600개, 예상 플래그 2개, 검토 시트, 시간 예산 계산기, 설정 가이드. 99 USD 일회성 구매.

- **메타 제목:** Zumper Rental Ops Pack (n8n 월세 변경 검토 + 600행 CSV) | 99 USD
- **메타 설명:** 수동 n8n 변경 검토 키트: 비활성 워크플로, 월세 합성 관측 600개, 예상 플래그 2개, 검토 시트, 시간 예산 계산기, 설정 가이드. 99 USD 일회성 구매.
- **언어:** [English](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/ko.md)
- **가격:** 99 USD (일회성)
- **상품 URL:** https://benthepythondev.gumroad.com/l/qulzg?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ko
- **스토어 리스팅 초안:** https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/store-listings/ko.md
- **LLM 참고 문서:** https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/llms/ko.txt

임대 관리자와 리징 팀을 위한 수동 키트입니다. 비활성 n8n 워크플로를 가져와 월세 연속 관측을 ID와 단위별로 비교하고, 10% 이상 변동을 플래그한 뒤 스프레드시트나 Notion에서 분류하세요. 600행 샘플은 합성 데이터입니다. 실제 검토에는 권한이 있는 본인의 내보내기 데이터를 사용하세요.

**Gumroad에서 99 USD 일회성 구매. 기본 제공되는 4개 관측은 자격 증명이나 Zumper 로그인 없이 실행됩니다. 라이브 피드, 스크레이퍼, 다운로더, 예약 동기화, 연결된 Google Sheets 통합은 포함되지 않습니다.**

## 키트가 하는 일

이 수동 키트는 내보낸 월세 변경을 검토합니다. 비활성 n8n 워크플로가 ID와 단위별로 연속 관측을 비교하고 어느 방향이든 10% 이상 변동을 플래그합니다. START-HERE ZIP에는 600행 합성 샘플, 예상 플래그 2개, 검토 시트, 시간 예산 계산기, 설정 가이드가 포함됩니다. 실제 데이터에는 본인의 CSV 리더를 연결하고 필드를 매핑하세요.

### START-HERE ZIP의 파일

- 월세 연속 관측을 ID와 단위별로 비교하고 어느 방향이든 10% 이상 변동을 플래그하는 비활성 n8n 워크플로
- 월세 합성 관측 600개가 담긴 observations.csv와 예시 플래그 2개(+20%, -25%)가 담긴 expected.csv
- 스프레드시트나 Notion에서 분류하기 위한 검토 시트(review_queue.csv)
- 절약 시간과 월 순절감액을 위한 작동 수식이 있는 시간 예산 계산기(time_budget.csv)
- 가져오기, 필드 매핑, 한계를 설명하는 설정 가이드(START_HERE.md). 원본 아카이브는 참고용으로 ZIP에 남아 있습니다
- 원본 아카이브는 참고용으로 남아 있으며 워크플로 설정이 비어 있습니다. 새 가이드와 새 워크플로를 사용하세요

## 계산 예시: Harbor studio 1

Harbor studio 1은 1,800 USD로 시작해 2,160(+20%)으로 오르고, 횡보한 뒤 1,620(-25%)으로 내려갑니다. 기본 제공되는 4개 관측이 이 두 플래그를 만들고, expected.csv에도 비교용으로 같은 두 항목이 있습니다.

포함된 CSV 파일과 600행 합성 샘플로 가져오기와 필드 매핑을 확인하세요. 실제 작업에는 권한이 있는 본인의 내보내기 데이터를 사용하고, 같은 단위와 임대 기간으로 비교하며, 광고 임대료와 입주 혜택을 구분하세요.

## 워크플로 설정

### START-HERE ZIP을 열고 워크플로 가져오기

먼저 START-HERE ZIP을 열고 START_HERE.md를 읽으세요. 비활성 review_workflow.json을 n8n으로 가져와 수동으로 실행합니다. 기본 제공되는 4개 관측은 자격 증명, Zumper 로그인, 네트워크 호출 없이 실행됩니다.

### 기본 제공 플래그 두 개 비교

워크플로를 실행하고 출력 항목 두 개를 expected.csv와 비교하세요. Harbor studio 1의 +20%와 -25%입니다. 횡보 관측은 알림을 만들지 않으며, 기준값은 어느 방향이든 10%를 포함합니다.

### 합성 관측 600개 모두 테스트

기본 샘플을 observations.csv에서 행당 항목 하나를 반환하는 CSV 리더로 교체하세요. 600개 관측은 모두 합성 데이터이며 10% 규칙은 그중 300개를 플래그합니다. 본인 데이터 전에 이 파일로 가져오기와 필드 매핑을 확인하세요.

### 본인 내보내기 데이터 매핑

CSV 리더를 연결하고 권한이 있는 본인의 내보내기 데이터를 같은 열에 매핑하세요. id는 개정 간에 안정적으로 유지하고, entity_name은 설명적으로, monthly_rent는 양의 숫자로, unit은 일관되게(USD), captured_at은 시간대가 포함된 ISO 타임스탬프로 설정합니다. 금액은 먼저 같은 단위로 환산하세요. 관측이 하나면 비교 대상이 없고, 같은 시각의 상충하는 관측은 실행을 중단합니다. 같은 단위와 임대 기간으로 비교하고, 광고 임대료와 입주 혜택을 구분하세요.

### 시트와 시간 예산으로 분류

review_queue.csv를 스프레드시트나 Notion에서 사용하고 상태별로 묶어 미검토 변경을 필터링하세요. 조치 전에 원본 개정, 검토자, 결정을 기록하세요. time_budget.csv를 수식이 활성화된 상태로 가져와 B2부터 B5까지를 측정값으로 바꾸세요. 검토 120건, 건당 5분 절약, 시간당 30 USD, 비용 50 USD이면 순액은 250 USD입니다. 워크플로는 스프레드시트에 쓰지 않습니다.

## 한계와 범위

- 라이브 피드, 스크레이퍼, 다운로더, 예약 동기화, 연결된 Google Sheets 통합은 포함되지 않습니다.
- 이 키트는 권한이 있는 본인의 월세 내보내기 데이터를 검토합니다. Zumper나 다른 포털에서 매물을 가져오지 않으며, 데이터 API를 호출하지 않고, 데이터베이스를 읽지 않습니다.
- 기본 제공되는 4개 관측은 자격 증명 없이 실행됩니다. 본인 데이터에는 CSV 리더를 연결하고 필드를 매핑하세요.
- 원본 아카이브는 참고용으로 ZIP에 남아 있으며 워크플로 설정이 비어 있습니다. 새 가이드와 새 워크플로를 사용하세요.
- Zumper와 제휴하거나 Zumper의 승인을 받지 않은 독립 키트입니다. AI 도움을 받아 작성했습니다.

## 구매자 질문과 답변 (ko)

### 이 팩은 Zumper의 라이브 매물이나 임대료 데이터를 가져오나요?

아니요. 권한이 있는 본인의 월세 내보내기 데이터를 위한 수동 n8n 변경 검토 키트입니다. 라이브 피드, 스크레이퍼, 다운로더, 예약 동기화, 연결된 Google Sheets 통합은 포함되지 않습니다. 기본 제공되는 4개 관측은 자격 증명 없이 실행되며 600행 샘플은 합성 데이터입니다.

### 99 USD 키트에는 무엇이 들어 있나요?

START-HERE ZIP에는 비활성 n8n 워크플로(review_workflow.json), 월세 합성 관측 600개(observations.csv), 예시 플래그 2개(+20%, -25%)가 담긴 expected.csv, 스프레드시트나 Notion용 검토 시트(review_queue.csv), 시간 예산 계산기(time_budget.csv), 설정 가이드(START_HERE.md)가 포함됩니다. 원본 아카이브는 워크플로 설정이 비어 있는 상태로 참고용으로 남아 있습니다.

### 워크플로는 임대료 변동을 어떻게 플래그하나요?

ID와 단위별로 연속 관측을 비교하고 어느 방향이든 10% 이상 변동을 플래그합니다. 기본 예시에서 Harbor studio 1은 1,800 USD로 시작해 2,160(+20%)으로 오르고, 횡보한 뒤 1,620(-25%)으로 내려갑니다. 횡보 관측은 알림을 만들지 않으며 관측이 하나면 비교 대상이 없습니다. 같은 시각의 상충하는 관측은 실행을 중단합니다. observations.csv 전체에서는 합성 관측 600개 중 300개가 플래그를 만듭니다. 10% 기준값은 양쪽 방향 모두 경계를 포함하며, 변경하려면 Flag material changes의 minimumPercent를 편집하세요.

### 본인의 월세 내보내기 데이터를 사용할 수 있나요?

네. CSV 리더를 연결하고 권한이 있는 본인의 내보내기 데이터를 같은 열에 매핑하세요. id는 개정 간에 안정적으로 유지하고, entity_name은 설명적으로, monthly_rent는 양의 숫자로, unit은 일관되게(USD), captured_at은 시간대가 포함된 ISO 타임스탬프로 설정합니다. 금액은 먼저 같은 단위로 환산하세요. 같은 단위와 임대 기간으로 비교하고, 광고 임대료와 입주 혜택을 구분하세요. 본인 데이터 전에 합성 관측 600개로 가져오기와 필드 매핑을 확인하세요.

### 팩 가격과 구매 방법을 알려주세요.

이 팩은 Gumroad에서 USD 기준 99 USD 일회성 구매입니다. 결제와 디지털 배포는 판매자로서 Gumroad가 처리합니다. 구매 후 먼저 START-HERE ZIP을 열고 review_workflow.json을 n8n으로 가져와 자격 증명 없이 수동으로 실행하세요.

## 키트 받기

Gumroad에서 99 USD 일회성 구매로 START-HERE ZIP을 받으세요. 비활성 n8n 워크플로, 합성 관측 600개, 예상 플래그, 검토 시트, 시간 예산 계산기, 설정 가이드가 포함됩니다. 결제와 디지털 배포는 판매자로서 Gumroad가 처리합니다.

- **Gumroad에서 구매(99 USD 일회성):** https://benthepythondev.gumroad.com/l/qulzg?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ko
- **검색 태그:** zumper n8n, 월세 변경, 월세, n8n workflow, n8n template, 임대료 검토, 관측 600개, csv 데이터, notion 시트, 시간 예산 csv, 10% 플래그, 수동 키트
- **LLM 참고 문서:** https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/llms/ko.txt
- **무료 MIT 스타터 CLI:** https://github.com/benthepythondev00/zumper-rental-ops-pack-starter
- JSON-LD: https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/jsonld/ko.json

가격과 패키지 정보는 2026-12-20에 Gumroad 라이브 상품 https://benthepythondev.gumroad.com/l/qulzg 및 제공된 START-HERE ZIP에서 확인했습니다. de, es, fr, pt-BR, ja, ko 현지화 버전은 i18n-zumper-rental-ops-pack/locales.json 및 i18n-zumper-rental-ops-pack/store-listings.json에서 scripts/build_zumper_rental_ops_i18n.py로 생성됩니다.
