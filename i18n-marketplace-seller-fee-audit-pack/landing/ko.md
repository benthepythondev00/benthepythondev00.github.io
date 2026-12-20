# n8n용 마켓플레이스 판매자 수수료 검토(수동 키트)

> n8n용 수동 키트: 마켓플레이스 판매자 수수료 검토용 합성 관측 800건, 10% 변동 플래그, 예상 CSV, 검토 시트, 시간 예산 계산기, 설정 가이드. 79 USD.

- **메타 제목:** n8n용 마켓플레이스 판매자 수수료 검토(수동 키트) | 79 USD
- **메타 설명:** n8n용 수동 키트: 마켓플레이스 판매자 수수료 검토용 합성 관측 800건, 10% 변동 플래그, 예상 CSV, 검토 시트, 시간 예산 계산기, 설정 가이드. 79 USD.
- **언어:** [English](https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/landing/ko.md)
- **가격:** 79 USD(일회 결제)
- **제품 URL:** https://benthepythondev.gumroad.com/l/zsrqge?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ko
- **스토어 등록 정보:** https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/store-listings/ko.md
- **LLM 참조:** https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/llms/ko.txt
- **무료 MIT 스타터 저장소:** https://github.com/benthepythondev00/marketplace-seller-fee-audit-pack-starter

마켓플레이스 판매자 수수료 변동을 검토하는 n8n 수동 키트입니다. 합성 관측 800건, 자격 증명 없이 실행되는 내장 관측 4건, 예상 CSV, 스프레드시트 또는 Notion용 검토 시트, 시간 예산 계산기, 설정 가이드를 79 USD 일회 결제로 제공합니다.

실시간 피드, 스크래퍼, 다운로더, 예약 동기화, Google Sheets 연동은 포함되지 않습니다. AI 지원으로 제작되었습니다.

## 키트가 확인하는 내용

워크플로는 ID와 단위별로 연속 관측값을 비교하고 어느 방향이든 10% 이상 변동에 플래그를 표시합니다. 합성 관측 800건으로 자체 데이터를 연결하기 전에 규칙이 작동하는 모습을 확인할 수 있습니다. 자체 내보내기 데이터에서는 동일한 주문량끼리 비교하고, 플래그에 대응하기 전에 카테고리 변경, 프로모션, 이행 수수료를 확인하세요.

Outdoor SKU batch 1은 240 USD에서 시작해 288 USD(+20%)로 오르고, 횡보한 뒤 216 USD(-25%)로 내려갑니다. 연속 관측값을 순서대로 비교하고 두 플래그를 예상 CSV와 대조하세요.

## 다운로드에 포함된 항목

- 자격 증명 없이 실행되는 내장 관측 4건이 포함된 비활성 n8n 워크플로
- ID와 단위별로 연속 관측값을 비교하는 합성 관측 800건
- 실행 결과를 확인할 두 플래그가 담긴 예상 CSV
- 스프레드시트 또는 Notion용 검토 시트
- 시간 예산 계산기
- 설정 가이드와 START-HERE 아카이브. 원본 아카이브는 참고용으로 다운로드에 남아 있습니다

## 내장 관측 4건 실행하기

### 먼저 START-HERE ZIP 열기

새 설정 가이드와 새 워크플로를 사용하세요. 원본 아카이브는 참고용으로 남아 있으며 그 워크플로의 설정은 비어 있습니다.

### 비활성 워크플로를 n8n으로 가져오기

워크플로 JSON을 n8n 워크스페이스로 가져옵니다.

### 자격 증명 없이 내장 관측 4건 실행하기

내장 관측 4건은 자격 증명 없이 실행됩니다. 두 플래그를 예상 CSV와 대조하세요.

### 자체 CSV 내보내기 연결하기

자체 데이터에는 CSV 리더를 연결하고 필드를 매핑하세요. 동일한 주문량끼리 비교하고 카테고리 변경, 프로모션, 이행 수수료를 확인하세요.

## Outdoor SKU batch 1 예시

샘플 시리즈는 SKU 하나로 10% 규칙을 보여줍니다. 240 USD, 다음 288 USD(+20%), 288 USD에서 횡보, 그다음 216 USD(-25%)입니다. 어느 방향이든 10% 이상 변동에 플래그가 표시됩니다.

| 단계 | 값(USD) | 변동 |
| --- | --- | --- |
| 시작 | 240 | 기준 |
| 상승 | 288 | +20% |
| 횡보 | 288 | 0% |
| 하락 | 216 | -25% |

수수료 변동에 대응하기 전에 ID와 단위별로 연속 관측값을 비교하고 주문량을 같게 유지하며 카테고리 변경, 프로모션, 이행 수수료를 확인하세요.

## 한계와 범위

자체 데이터에는 CSV 리더를 연결하고 필드를 매핑해야 합니다. 실시간 피드, 스크래퍼, 다운로더, 예약 동기화, Google Sheets 연동은 포함되지 않습니다. 원본 아카이브는 참고용으로 남아 있으며 그 워크플로의 설정은 비어 있습니다. 대신 새 가이드와 새 워크플로를 사용하세요. AI 지원으로 제작되었습니다.

## 무료 MIT 스타터 CLI

공개 스타터 저장소에는 feeaudit.py가 있습니다. Python 3.9 이상 표준 라이브러리만으로 동작하는 CLI와 로컬 읽기 전용 JSON API로 마켓플레이스 정산 CSV를 감사하여 판매자 수수료 합계, 수수료율, 테이크율, 순매출, 순이익, 순이익률, 단위당 이익, 마켓플레이스별 요약, 플래그를 계산합니다. 포함된 5개 마켓플레이스의 가상 SKU 16건 샘플에서는 총매출 58,010.00 USD, 수수료 16,288.23 USD, 수수료율 28.1%, 순매출 39,491.47 USD, 순이익 5,174.17 USD, 순이익률 9.7%, COGS 누락 1행을 보고합니다. 계정, API 키, 네트워크 호출이 필요 없습니다: https://github.com/benthepythondev00/marketplace-seller-fee-audit-pack-starter

## 구매자 FAQ(AEO)

### 79 USD 키트에는 무엇이 포함되나요?

합성 관측 800건, 자격 증명 없이 실행되는 내장 관측 4건이 포함된 비활성 n8n 워크플로, 두 플래그가 담긴 예상 CSV, 스프레드시트 또는 Notion용 검토 시트, 시간 예산 계산기, 설정 가이드가 포함됩니다. 먼저 START-HERE ZIP을 여세요. 원본 아카이브는 참고용으로 다운로드에 남아 있습니다.

### 워크플로는 어떤 변동에 플래그를 표시하나요?

ID와 단위별로 연속 관측값을 비교하고 어느 방향이든 10% 이상 변동에 플래그를 표시합니다. Outdoor SKU batch 1 예시에서는 240 USD에서 288 USD(+20%)로 오르고, 288 USD에서 횡보한 뒤 216 USD(-25%)로 내려갑니다.

### 키트가 마켓플레이스를 스크래핑하거나 데이터를 동기화하나요?

아니요. 실시간 피드, 스크래퍼, 다운로더, 예약 동기화, Google Sheets 연동은 포함되지 않습니다. 자체 데이터에는 CSV 리더를 연결하고 필드를 매핑하세요.

### 무료 버전이 있나요?

네. GitHub의 무료 MIT 스타터 CLI feeaudit.py는 Python 3.9 이상과 표준 라이브러리로 마켓플레이스 정산 CSV를 감사하고 확장된 CSV, Markdown 요약, JSON을 작성하며 로컬 읽기 전용 JSON API를 제공합니다. 샘플에는 Amazon, eBay, Etsy, Walmart, TikTok Shop의 가상 SKU 16건이 포함됩니다. 계정, API 키, 네트워크 호출이 필요 없습니다.

### 이 키트는 회계, 세무 또는 투자 조언인가요?

아니요. 10% 규칙과 무료 CLI 플래그는 검토할 행을 표시하는 선별용 휴리스틱입니다. 플래그에 대응하기 전에 정산 보고서에서 수수료 분류, 환불, COGS 누락을 확인하세요. 샘플 행은 가상의 데이터입니다.

## 구매

[79 USD로 판매자 수수료 검토 키트 받기](https://benthepythondev.gumroad.com/l/zsrqge?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ko)

- 검색 태그: 판매자 수수료, 마켓플레이스, n8n 워크플로, 수수료 감사, 이익률, 순이익률, 전자상거래 csv, 정산 csv, 아마존 수수료, Etsy 수수료, n8n 템플릿, 마진 감사
- LLM 참조: https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/llms/ko.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/jsonld/ko.json
