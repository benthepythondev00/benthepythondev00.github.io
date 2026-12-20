# n8n용 법무 인테이크 백로그 검토(수동 키트): 관측 400개 및 10% 플래그 (ko)

- **로케일:** `ko` (한국어)
- **제품 URL:** https://benthepythondev.gumroad.com/l/umnkgs?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ko
- **가격:** 129 USD(일회 결제)
- **현지화 문서 URL:** https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/landing/ko.md
- **무료 MIT 스타터 저장소:** https://github.com/benthepythondev00/oss-legal-intake-compliance-ops-pack
- **메타 제목:** n8n용 법무 인테이크 백로그 검토(수동 키트) | 129 USD
- **메타 설명:** n8n 법무 인테이크 백로그 변경 수동 검토: 합성 관측 400개, 10% 이상 플래그, 예상 CSV, 검토 워크시트, 가이드 포함. 129 USD.

## 부제목

법무 인테이크 백로그 변경을 검토하는 수동 n8n 키트. 합성 관측 400개, 자격 증명 없이 실행되는 내장 관측 4개, 예상 CSV, 검토 워크시트, 시간 예산 계산기, 설정 가이드가 포함됩니다.

## 스토어 리스팅 설명

n8n에서 법무 인테이크 백로그를 검토하는 수동 키트. 합성 관측 400개, 비활성 변경 검토 워크플로, 예상 CSV, 스프레드시트 또는 Notion용 검토 워크시트, 시간 예산 계산기, 설정 가이드가 포함됩니다. 집계 수치는 직접 준비합니다.

### 129 USD 다운로드 포함 내용

- 자격 증명 없이 실행되는 내장 관측 4개가 포함된 비활성 n8n 워크플로(review_workflow.json)
- ID와 단위별 연속 pending_reviews 값을 비교하는 합성 관측 400개(예상 플래그 200개)
- 실행 결과를 확인할 두 플래그가 담긴 예상 CSV
- 스프레드시트 또는 Notion용 검토 워크시트(review_queue.csv)
- 시간 예산 계산기(time_budget.csv, net_usd 수식 =B2*B3/60*B4-B5)
- 설정 가이드와 START-HERE 아카이브. 원본 아카이브는 참조용으로 다운로드에 남습니다

### 제한 및 범위

직접 데이터에는 CSV 리더를 연결하고 필드를 매핑해야 합니다. 실시간 피드, 제3자 다운로더, 예약 동기화, 스프레드시트 쓰기는 포함되지 않습니다. 관측 하나만으로는 비교할 수 없으며 같은 시각에 상충하는 값이 있으면 실행이 중지됩니다. 원본 아카이브는 참조용으로 남고 워크플로 설정은 비어 있습니다. 대신 새 가이드와 워크플로를 사용하세요. 익명 집계만 사용하고 의뢰인 또는 환자 식별자는 제외하세요. AI 지원으로 제작되었습니다.

## 키트 받기

[법무 인테이크 백로그 검토 키트를 129 USD 일회 결제로 받기](https://benthepythondev.gumroad.com/l/umnkgs?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ko)

## 검색 태그

법무 인테이크, 인테이크 백로그, n8n workflow, legal ops, csv dataset, 백로그 검토, 법무 운영, 데이터 검토, n8n 템플릿, 자동화 키트, 데이터 템플릿, b2b ops pack

## AEO / 구매자 FAQ (ko)

### 129 USD 키트에는 무엇이 포함되나요?

합성 관측 400개, 자격 증명 없이 실행되는 내장 관측 4개가 포함된 비활성 n8n 워크플로, 플래그 2개가 담긴 예상 CSV, 스프레드시트 또는 Notion용 검토 워크시트, 시간 예산 계산기, 설정 가이드가 포함됩니다. 먼저 START-HERE ZIP을 여세요. 원본 아카이브는 참조용으로 다운로드에 남습니다.

### 워크플로는 어떤 변경을 플래그하나요?

ID와 단위별로 연속 pending_reviews 값을 비교해 어느 방향으로든 10% 이상 변하면 플래그합니다. Intake team 1은 60건에서 72건(+20%)으로 늘고 72건에서 유지된 뒤 54건(-25%)으로 줄어듭니다. 변동 없는 값은 알림을 생성하지 않습니다.

### 각 관측 행에는 무엇이 필요하나요?

안정적인 id, 설명적인 entity_name, 양수 pending_reviews, cases 같은 일관된 unit, 시간대가 있는 ISO captured_at이 필요합니다. 금액은 먼저 같은 단위로 환산하세요. 관측 하나만으로는 비교할 수 없고 같은 시각에 상충하는 값이 있으면 실행이 중지됩니다.

### 키트가 데이터를 스크래핑하거나 일정을 동기화하거나 Google Sheets에 쓰나요?

아니요. 실시간 피드, 제3자 다운로드, 예약, 스프레드시트 쓰기는 설정되어 있지 않습니다. CSV 리더를 연결하고 필드를 매핑하세요. 원본 아카이브는 참조용으로 남으며 일정은 비활성이고 워크플로 설정은 비어 있습니다. 익명 집계만 사용하세요.

### 합성 관측으로 워크플로를 어떻게 테스트하나요?

먼저 START-HERE ZIP을 열고 review_workflow.json을 n8n에 가져와 자격 증명 없이 수동 실행하세요. 내장 관측 4개가 플래그 2개를 생성하므로 expected.csv와 대조합니다. 더 큰 테스트에는 Sample observations를 observations.csv를 읽는 CSV 리더로 바꾸세요. 합성 관측은 400개 모두이며 플래그 200개가 예상됩니다. 선택적 시간 예산 CSV 수식 =B2*B3/60*B4-B5는 검토 120건, 각 5분 절약, 시급 30 USD, 월 비용 50 USD에서 250 USD를 반환합니다.

### 무료 버전이 있나요?

네. 공개 스타터 저장소에는 intakeops.py, 무료 MIT 라이선스 Python 3.9+ CLI와 로컬 읽기 전용 JSON API가 포함되어 CSV 또는 JSON의 법무 인테이크 백로그 관측 데이터를 검증하고 10% 이상 변화를 표시합니다. 계정, API 키, 네트워크 호출이 필요 없습니다: https://github.com/benthepythondev00/oss-legal-intake-compliance-ops-pack
