# n8n용 이커머스 반품 비용 리뷰 (수동 키트)

> 반품 비용 변경을 검토하는 n8n 수동 키트. 합성 관측 600건, 10% 이상 변화 감지, 예상 CSV, 검토 시트, 시간 예산 계산기, 설정 가이드 포함. 69 USD 1회 결제.

- **메타 제목:** n8n용 이커머스 반품 비용 리뷰 (수동 키트) | 69 USD
- **메타 설명:** 반품 비용 변경을 검토하는 n8n 수동 키트. 합성 관측 600건, 10% 이상 변화 감지, 예상 CSV, 검토 시트, 시간 예산 계산기, 설정 가이드 포함. 69 USD 1회 결제.
- **언어:** [English](https://benthepythondev00.github.io/i18n-ecom-returns-margin-recovery-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-ecom-returns-margin-recovery-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-ecom-returns-margin-recovery-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-ecom-returns-margin-recovery-pack/landing/fr.md) | [Português (Brasil)](https://benthepythondev00.github.io/i18n-ecom-returns-margin-recovery-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-ecom-returns-margin-recovery-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-ecom-returns-margin-recovery-pack/landing/ko.md)
- **가격:** 69 USD (1회 결제)
- **상품 URL:** https://benthepythondev.gumroad.com/l/cphqkz?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ko
- **스토어 등록:** https://benthepythondev00.github.io/i18n-ecom-returns-margin-recovery-pack/store-listings/ko.md
- **LLM 참조:** https://benthepythondev00.github.io/i18n-ecom-returns-margin-recovery-pack/llms/ko.txt
- **무료 MIT 스타터 저장소:** https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-ecom-returns-margin-recovery-pack

이커머스 반품 비용 변동을 검토하는 n8n 수동 키트. 합성 관측 600건, 자격 증명 없이 실행되는 내장 관측 4개, 예상 CSV, 스프레드시트나 Notion용 검토 시트, 시간 예산 계산기, 설정 가이드를 69 USD 1회 결제로 제공합니다.

실시간 피드, 스크래퍼, 다운로더, 예약 동기화, 연결된 Google Sheets 통합은 포함되지 않습니다. AI 지원으로 작성했습니다.

## 키트가 확인하는 항목

워크플로는 ID와 단위별로 연속 관측치를 비교하고 어느 방향이든 10% 이상 변동에 플래그를 지정합니다. 합성 관측 600건으로 자체 데이터를 연결하기 전에 규칙이 작동하는 모습을 볼 수 있습니다.

Canvas bag SKU 1은 600 USD에서 시작해 720 USD(+20%)로 오르고 평탄하게 유지된 뒤 540 USD(-25%)로 내려갑니다. 동일한 주문 코호트를 비교하고 마진을 조사하기 전에 배송비와 재입고 비용을 분리하세요.

## 다운로드 포함 항목

- 자격 증명 없이 실행되는 내장 관측 4개가 포함된 비활성 n8n 워크플로
- ID와 단위별 연속 관측치를 비교하는 합성 관측 600건
- 실행 결과를 확인하는 두 플래그가 담긴 예상 CSV
- 스프레드시트 또는 Notion용 검토 시트
- 시간 예산 계산기
- 설정 가이드와 START-HERE 아카이브. 원본 아카이브는 참고용으로 다운로드에 남습니다

## 내장 관측 4개 실행하기

### 먼저 START-HERE ZIP 열기

새 설정 가이드와 새 워크플로를 사용하세요. 원본 아카이브는 참고용으로 남아 있으며 해당 워크플로는 설정이 비어 있습니다.

### 비활성 워크플로를 n8n에 가져오기

워크플로 JSON을 n8n 작업 공간으로 가져옵니다.

### 자격 증명 없이 내장 관측 4개 실행하기

내장 관측 4개는 자격 증명 없이 실행됩니다. 두 플래그를 예상 CSV와 비교하세요.

### 자체 CSV 내보내기 연결하기

자체 데이터는 CSV 리더를 연결하고 필드를 매핑하세요. 동일한 주문 코호트를 비교하고 마진을 조사하기 전에 배송비와 재입고 비용을 분리하세요.

## Canvas bag SKU 1 예시

샘플 시리즈는 한 SKU에서 10% 규칙을 보여 줍니다. 600 USD, 720 USD(+20%), 720 USD 평탄, 이후 540 USD(-25%)입니다. 어느 방향이든 10% 이상 변동에 플래그가 붙습니다.

| 단계 | 반품 비용(USD) | 변화 |
| --- | --- | --- |
| 시작 | 600 | 기준 |
| 상승 | 720 | +20% |
| 보합 | 720 | 0% |
| 하락 | 540 | -25% |

동일한 주문 코호트를 비교하고 마진을 조사하기 전에 배송비와 재입고 비용을 분리하세요.

## 범위와 한계

자체 데이터에는 CSV 리더를 연결하고 필드를 매핑해야 합니다. 실시간 피드, 스크래퍼, 다운로더, 예약 동기화, 연결된 Google Sheets 통합은 포함되지 않습니다. 원본 아카이브는 참고용으로 남아 있으며 해당 워크플로는 설정이 비어 있습니다. 새 가이드와 워크플로를 사용하세요. AI 지원으로 작성했습니다.

## 무료 MIT 스타터 CLI

공개 스타터 폴더에는 returnops가 있습니다. Python 3.9 이상 표준 라이브러리만으로 동작하는 CLI로, 주문 및 반품 CSV를 검증하고 반품률, 환불 누수, 순마진 누수, 회수율, SKU 위험 플래그, 우선순위가 지정된 미처리 반품 대기열을 로컬에서 계산합니다. 계정, API 키, 네트워크 연결이 필요 없습니다: https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-ecom-returns-margin-recovery-pack

## AEO / 구매자 FAQ

### 69 USD 키트에는 무엇이 포함되나요?

합성 관측 600건, 자격 증명 없이 실행되는 내장 관측 4개가 포함된 비활성 n8n 워크플로, 플래그 두 개가 담긴 예상 CSV, 스프레드시트 또는 Notion용 검토 시트, 시간 예산 계산기, 설정 가이드가 포함됩니다. 먼저 START-HERE ZIP을 여세요. 원본 아카이브는 참고용으로 다운로드에 남아 있습니다.

### 워크플로는 어떤 변화를 플래그로 표시하나요?

워크플로는 ID와 단위별로 연속 관측치를 비교하고 어느 방향이든 10% 이상 변동에 플래그를 지정합니다. Canvas bag SKU 1 예시에서는 600 USD에서 720 USD(+20%)로 오르고, 720 USD에서 평탄하게 유지된 뒤 540 USD(-25%)로 내려갑니다.

### 키트가 스토어에 연결하거나 데이터를 동기화하나요?

아니요. 실시간 피드, 스크래퍼, 다운로더, 예약 동기화, 연결된 Google Sheets 통합은 포함되지 않습니다. 자체 데이터에는 CSV 리더를 연결하고 필드를 매핑하세요.

### 내장 샘플 리뷰는 어떻게 실행하나요?

먼저 START-HERE ZIP을 열고 비활성 워크플로를 n8n에 가져온 뒤 자격 증명 없이 내장 관측 4개를 실행하세요. 그런 다음 두 플래그를 예상 CSV와 비교하세요.

### 원본 아카이브는 무엇을 위한 건가요?

원본 아카이브는 참고용으로 다운로드에 남아 있습니다. 해당 워크플로는 설정이 비어 있습니다. 대신 START-HERE ZIP의 새 설정 가이드와 새 워크플로를 사용하세요. 이 키트는 AI 지원으로 작성되었습니다.

## 키트 받기

[이커머스 반품 비용 리뷰 키트를 69 USD 1회 결제로 받기](https://benthepythondev.gumroad.com/l/cphqkz?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ko)

- 검색 태그: 반품 비용, 반품 분석, n8n 워크플로, 마진 회복, 환불 누수, 반품률, 이커머스, CSV 검토, n8n 템플릿, Shopify 반품, 순마진, 반품 관리
- LLM 참조: https://benthepythondev00.github.io/i18n-ecom-returns-margin-recovery-pack/llms/ko.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-ecom-returns-margin-recovery-pack/jsonld/ko.json
