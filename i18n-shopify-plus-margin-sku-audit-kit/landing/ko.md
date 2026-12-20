# Shopify Plus용 SKU 마진 리뷰 n8n 키트(수동 키트)

> Shopify Plus SKU 마진용 n8n 수동 키트: 합성 관측 750건, 10% 변동 플래그, 예상 CSV, 검토 시트, 시간 예산 계산기, 설정 가이드. 79 USD.

- **메타 제목:** Shopify Plus용 SKU 마진 리뷰 n8n 키트(수동 키트) | 79 USD
- **메타 설명:** Shopify Plus SKU 마진용 n8n 수동 키트: 합성 관측 750건, 10% 변동 플래그, 예상 CSV, 검토 시트, 시간 예산 계산기, 설정 가이드. 79 USD.
- **언어:** [English](https://benthepythondev00.github.io/i18n-shopify-plus-margin-sku-audit-kit/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-shopify-plus-margin-sku-audit-kit/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-shopify-plus-margin-sku-audit-kit/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-shopify-plus-margin-sku-audit-kit/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/i18n-shopify-plus-margin-sku-audit-kit/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-shopify-plus-margin-sku-audit-kit/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-shopify-plus-margin-sku-audit-kit/landing/ko.md)
- **가격:** 79 USD(일회 결제)
- **상품 URL:** https://benthepythondev.gumroad.com/l/rshzfi?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ko
- **스토어 등록:** https://benthepythondev00.github.io/i18n-shopify-plus-margin-sku-audit-kit/store-listings/ko.md
- **LLM 참조:** https://benthepythondev00.github.io/i18n-shopify-plus-margin-sku-audit-kit/llms/ko.txt
- **무료 MIT 스타터 저장소:** https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-shopify-plus-margin-sku-audit-kit

Shopify Plus의 SKU 마진 변동을 검토하는 n8n 수동 키트입니다. 합성 관측 750건, 자격 증명 없이 실행되는 내장 관측 4건, 예상 CSV, 스프레드시트나 Notion용 검토 시트, 시간 예산 계산기, 설정 가이드를 포함하며 79 USD 일회 결제입니다.

실시간 피드, 스크래퍼, 다운로더, 예약 동기화, Google Sheets 연동은 포함되지 않습니다. AI 지원으로 제작되었습니다.

## 키트가 확인하는 내용

워크플로는 ID와 유닛별로 연속 관측값을 비교하고 어느 방향으로든 10% 이상 변동에 플래그를 표시합니다. 동일한 수량과 일관된 원가 기준을 사용하고 반품과 할인 배분도 확인하세요. 합성 관측 750건으로 자체 데이터를 연결하기 전에 규칙이 작동하는 모습을 확인할 수 있습니다.

Accessories SKU 1은 800 USD에서 시작해 960 USD(+20%)로 오르고, 변동 없이 유지된 뒤 720 USD(-25%)로 내려갑니다. 연속 관측값을 순서대로 비교하고 두 플래그를 예상 CSV와 대조하세요.

## 다운로드 내용

- 자격 증명 없이 실행되는 내장 관측 4건이 포함된 비활성 n8n 워크플로
- ID와 유닛별로 연속 관측값을 비교하는 합성 관측 750건
- 실행을 확인할 플래그 2개가 있는 예상 CSV
- 스프레드시트나 Notion용 검토 시트
- 시간 예산 계산기
- 설정 가이드와 START-HERE 아카이브. 원본 아카이브는 참고용으로 다운로드에 남아 있습니다

## 내장 관측 4건 실행

### 먼저 START-HERE ZIP을 여세요

새 설정 가이드와 새 워크플로를 사용하세요. 원본 아카이브는 참고용으로 남아 있으며 그 워크플로의 설정은 비어 있습니다.

### 비활성 워크플로를 n8n으로 가져오기

워크플로 JSON을 n8n 워크스페이스로 가져옵니다.

### 자격 증명 없이 내장 관측 4건 실행

내장 관측 4건은 자격 증명 없이 실행됩니다. 두 플래그를 예상 CSV와 비교하세요.

### 자체 CSV 내보내기 연결

자체 데이터에는 CSV 리더를 연결하고 필드를 매핑하세요. 동일한 수량과 일관된 원가 기준을 사용하고 반품과 할인 배분도 확인하세요.

## Accessories SKU 1 예시

예시 시리즈는 SKU 하나에서 10% 규칙을 보여 줍니다. 800 USD, 다음 960 USD(+20%), 960 USD에서 변동 없음, 그다음 720 USD(-25%)입니다. 어느 방향으로든 10% 이상 변동에 플래그가 붙습니다.

| 단계 | 총이익(USD) | 변동 |
| --- | --- | --- |
| 시작 | 800 | 기준 |
| 상승 | 960 | +20% |
| 보합 | 960 | 0% |
| 하락 | 720 | -25% |

마진 변동에 대응하기 전에 ID와 유닛별로 연속 관측값을 비교하세요.

## 범위와 한계

자체 데이터에는 CSV 리더를 연결하고 필드를 매핑해야 합니다. 실시간 피드, 스크래퍼, 다운로더, 예약 동기화, Google Sheets 연동은 포함되지 않습니다. 원본 아카이브는 참고용으로 남아 있으며 그 워크플로의 설정은 비어 있습니다. 대신 새 가이드와 새 워크플로를 사용하세요. AI 지원으로 제작되었습니다.

## 무료 MIT 스타터 CLI

공개 스타터 폴더에는 Shopify 또는 DTC 제품 CSV를 검증하고, SKU별 총이익률을 계산하고, 재고를 원가와 판매가로 평가하고, 음수 및 목표 미달 마진에 플래그를 표시하고, MAP 하한과 재고 수준을 확인하며, 플래그가 표시된 SKU별 목표 가격을 출력하는 Python 3.9+ 표준 라이브러리 CLI인 marginop이 포함되어 있습니다. 20행 샘플 감사에서는 재고 1,851개, 합산 마진 57.8%, 플래그 표시 SKU 7개, 목표 달성을 위한 가격 인상 972.22 USD를 보고합니다. 계정, API 키, 네트워크 호출이 필요 없습니다: https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-shopify-plus-margin-sku-audit-kit

## AEO / 구매자 FAQ

### 79 USD 키트에는 무엇이 포함되나요?

합성 관측 750건, 자격 증명 없이 실행되는 내장 관측 4건이 포함된 비활성 n8n 워크플로, 플래그 2개가 있는 예상 CSV, 스프레드시트나 Notion용 검토 시트, 시간 예산 계산기, 설정 가이드가 포함됩니다. 먼저 START-HERE ZIP을 여세요. 원본 아카이브는 참고용으로 다운로드에 남아 있습니다.

### 워크플로는 어떤 변동에 플래그를 붙이나요?

ID와 유닛별로 연속 관측값을 비교하고 어느 방향으로든 10% 이상 변동에 플래그를 붙입니다. Accessories SKU 1 예시에서 총이익은 800 USD에서 960 USD(+20%)로 오르고, 960 USD에서 보합을 유지한 뒤 720 USD(-25%)로 내려갑니다.

### Shopify에 연결하거나 데이터를 동기화하나요?

아니요. 실시간 피드, 스크래퍼, 다운로더, 예약 동기화, Google Sheets 연동은 포함되지 않습니다. 자체 데이터에는 CSV 리더를 연결하고 필드를 매핑하세요. 동일한 수량과 일관된 원가 기준을 사용하고 반품과 할인 배분도 확인하세요.

### 무료 스타터 도구가 있나요?

네. 공개 스타터 폴더의 MIT 라이선스 marginop CLI는 제품 CSV를 검증하고, SKU별 총이익률을 계산하고, 재고를 평가하고, 음수 및 목표 미달 마진에 플래그를 표시하고, MAP 하한과 재고 수준을 확인하며, Python 3.9 이상만 있으면 되고 계정이나 API 키가 필요 없습니다. 20행 샘플 감사에서는 합산 마진 57.8%와 플래그 표시 SKU 7개를 보고합니다.

### 원본 아카이브는 무엇을 위한 것인가요?

원본 아카이브는 참고용으로 다운로드에 남아 있습니다. 그 워크플로의 설정은 비어 있습니다. 대신 START-HERE ZIP의 새 설정 가이드와 새 워크플로를 사용하세요. 이 키트는 AI 지원으로 제작되었습니다.

## 키트 받기

[79 USD로 Shopify 마진 키트 받기](https://benthepythondev.gumroad.com/l/rshzfi?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ko)

- 검색 태그: shopify 마진, sku 감사, n8n 워크플로, 총이익, 총이익률, shopify plus, cogs, 제품 마진, csv 검토, 이커머스 재무, 가격 감사, n8n 템플릿
- LLM 참조: https://benthepythondev00.github.io/i18n-shopify-plus-margin-sku-audit-kit/llms/ko.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-shopify-plus-margin-sku-audit-kit/jsonld/ko.json
