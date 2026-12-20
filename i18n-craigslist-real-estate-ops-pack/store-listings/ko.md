# Craigslist Real Estate Ops Pack: n8n 임대 매물 검토, 관측 데이터 600건 및 설정 가이드 (ko)

- **로케일:** `ko` (한국어)
- **제품 URL:** https://benthepythondev.gumroad.com/l/vsdwj?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ko
- **가격:** 99 USD (일회성 결제)
- **로컬라이즈 랜딩 문구:** https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/ko.md
- **LLM 참조:** https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/llms/ko.txt
- **메타 제목:** Craigslist Real Estate Ops Pack (n8n 임대료 검토 + 600행 CSV) | 99 USD
- **메타 설명:** n8n 변경 검토 수동 키트: 비활성 워크플로, Craigslist 임대 매물 월세 합성 관측 데이터 600건, 예상 플래그 2개, 검토용 워크시트, 시간 예산 계산기, 설정 가이드. 99 USD 일회성 결제.

## 부제

Craigslist 임대 매물 월세 관측 데이터용 n8n 변경 검토 수동 키트 (합성 600행, 10% 플래그), 99 USD 일회성 결제

## 스토어 설명

임대 운영자, 자산 관리자, 부동산 분석가가 Craigslist 임대 매물의 반복 월세 관측 데이터를 매물 ID와 유닛별로 비교하고, n8n에서 10% 이상의 변경에 플래그를 지정하며 스프레드시트나 Notion에서 검토하는 수동 운영 키트입니다.

### 99 USD ZIP 포함 내용

- Craigslist 임대 매물의 월세 연속 판독값을 매물 ID와 유닛별로 비교하고 10% 이상의 변경을 양방향으로 플래그하는 비활성 n8n 워크플로
- 임대 매물 월세 합성 관측 데이터 600건이 담긴 CSV와 예시 플래그 2개(+20%, -25%)가 담긴 예상 CSV
- 스프레드시트나 Notion에서 분류하는 검토용 워크시트
- 절약 시간과 월간 순절약액을 위한 작동 수식이 포함된 시간 예산 계산기
- 가져오기, 필드 매핑, 제한을 다루는 설정 가이드. 원본 아카이브는 참고용으로 ZIP에 남습니다
- 원본 아카이브는 참고용으로 남아 있으며 워크플로 설정은 비어 있고 새 가이드와 워크플로를 사용합니다

### 제한 및 범위

라이브 피드, 스크래퍼, 다운로더, 예약 동기화, 연결된 Google Sheets 통합은 포함되지 않습니다. 본인이 내보낸 매물 수치나 합성 관측 데이터 600건을 사용하세요. 이 키트는 Craigslist 임대 매물의 월세 판독값을 검토하며 Craigslist를 스크래핑하거나 임대인·임차인에게 연락하거나 접근 제어를 우회하지 않습니다. 원본 아카이브는 참고용으로 ZIP에 남고 워크플로 설정은 비어 있습니다. 새 가이드와 워크플로를 사용하세요. 독립 키트이며 Craigslist와 제휴하거나 Craigslist의 승인을 받지 않았습니다. AI 지원으로 작성했습니다.

## 행동 유도

[Craigslist Real Estate Ops Pack을 99 USD 일회성 결제로 구매](https://benthepythondev.gumroad.com/l/vsdwj?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ko)

## 검색 태그

craigslist 임대, 월세 검토, n8n workflow, n8n template, 부동산 운영, 변경 검토, 600 관측, csv dataset, notion worksheet, 시간 예산 csv, 월세 알림, 수동 키트

## 구매자 질문과 답변 (ko)

### 이 패키지는 Craigslist를 실시간으로 스크래핑하거나 매물을 가져오나요?

아니요. 본인이 내보낸 Craigslist 임대 매물 월세 수치를 검토하는 n8n 수동 변경 검토 키트입니다. 라이브 피드, 스크래퍼, 다운로더, 예약 동기화, 연결된 Google Sheets 통합은 포함되지 않습니다. 내장된 관측 데이터 4건은 자격 증명 없이 실행되며 600행 샘플은 합성 데이터입니다.

### 99 USD 키트에는 무엇이 포함되나요?

START-HERE ZIP에는 비활성 n8n 워크플로, 임대 매물 월세 합성 관측 데이터 600건, 예시 플래그 2개(+20%, -25%)가 담긴 예상 CSV, 스프레드시트나 Notion용 검토 워크시트, 시간 예산 계산기, 설정 가이드가 포함됩니다. 원본 아카이브는 빈 워크플로 설정 상태로 참고용으로 남아 있습니다.

### 워크플로는 월세 변경을 어떻게 플래그하나요?

매물 ID와 유닛별로 연속 판독값을 비교해 10% 이상의 변경을 양방향으로 플래그합니다. 내장 예시에서 Maple duplex 1은 1,600 USD에서 시작해 1,920(+20%)로 오르고, 변동 없이 유지된 뒤 1,440(-25%)로 내려갑니다. 변동 없는 판독값은 알림을 생성하지 않으며 단일 관측에는 비교 대상이 없습니다. 같은 시점에 상충하는 판독값이 있으면 실행이 중지됩니다. 10% 한도는 양방향으로 포함되며 본인 시리즈에 맞게 조정할 수 있습니다.

### 내 Craigslist 임대 매물 내보내기를 사용할 수 있나요?

네. CSV 리더를 연결하고 본인이 내보낸 필드를 매핑하세요. 매물 ID는 개정 간 안정적으로 유지하고, 매물당 하나의 유닛을 사용하며, 양수의 월세 값과 시간대가 포함된 ISO 타임스탬프를 사용하세요. 같은 유닛과 임대 기간을 맞추고, 공과금과 입주 특별 혜택을 분리하고, 동일한 기간을 비교하세요. 본인 데이터 전에 합성 관측 데이터 600건으로 가져오기와 필드 매핑을 확인하세요.

### 패키지 가격과 구매처는 어디인가요?

패키지는 Gumroad에서 99 USD 일회성 결제(USD)입니다. Gumroad가 판매자(merchant of record)로서 결제와 디지털 전송을 처리합니다. 구매 후 먼저 START-HERE ZIP을 열고, 비활성 워크플로를 n8n으로 가져와 자격 증명 없이 수동으로 실행하세요.
