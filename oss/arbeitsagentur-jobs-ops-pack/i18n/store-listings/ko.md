# Arbeitsagentur Jobs Ops Pack: n8n 변경 검토, 500행 관측 CSV 및 설정 가이드 (ko)

- **로캘:** `ko` (한국어)
- **제품 URL:** https://benthepythondev.gumroad.com/l/zepsx?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ko
- **가격:** $99 (1회 결제)
- **현지화 문서 URL:** https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/ko.md
- **무료 MIT 스타터 저장소:** https://github.com/benthepythondev00/oss-arbeitsagentur-jobs-ops-pack
- **메타 제목:** Arbeitsagentur Jobs Ops Pack (n8n 변경 검토 + 500행 CSV) | $99
- **메타 설명:** 수동 n8n 변경 검토 키트: 비활성 3노드 워크플로, 500행 합성 관측 데이터, 예상 플래그, 검토 시트, 시간 예산 계산기, 설정 가이드. 1회 결제 $99.

## 부제

Arbeitsagentur 구인 관측 데이터를 검토하는 수동 n8n 변경 검토 키트 ($99 1회 결제)

## 스토어 설명

독일 채용·데이터 운영팀을 위한 수동 운영 키트입니다. Arbeitsagentur 구인 수를 ID와 단위별로 비교하고 10% 이상 변화를 n8n에서 표시해 스프레드시트나 Notion에서 검토합니다.

### $99 ZIP 구성

- 비활성 3노드 n8n 워크플로(JSON): ID와 단위별로 연속 관측을 비교하고 양방향 10% 이상 변동을 표시
- 500행 합성 관측 CSV(id, entity_name, open_roles, unit, captured_at)와 검증된 예시 플래그 두 건(+20%, -25%)을 담은 expected.csv
- 스프레드시트나 Notion에서 분류 검토에 쓰는 검토 시트(review_queue.csv)
- 절감 시간과 월 순절감액을 계산하는 작동 수식이 포함된 시간 예산 계산기(time_budget.csv)
- 가져오기, 필드 매핑, 적용 범위를 다룬 설정 가이드(START_HERE.md). 원본 아카이브는 참고용으로 ZIP에 유지
- 무료 MIT 보조 CLI(job_ops.py), 로컬 JSON API, OpenAPI 3.1, Postman 컬렉션을 GitHub에 제공

### 한계 및 범위

실시간 피드, 스크래퍼, 다운로더, 예약 동기화, Google Sheets 연동은 포함되지 않습니다. 보유한 승인된 내보내기나 500행 합성 관측 데이터를 사용합니다. 원본 아카이브는 참고용으로 남아 있으며 해당 워크플로의 설정은 비어 있습니다. 새 가이드와 워크플로를 사용하세요. AI 지원으로 제작.

## 구매 링크

[Arbeitsagentur Jobs Ops Pack 받기 ($99 1회 결제)](https://benthepythondev.gumroad.com/l/zepsx?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ko)

## 검색 태그

arbeitsagentur n8n 템플릿, 독일 채용 자동화, 리크루팅 운영 n8n, 채용 공고 csv 중복 제거, notion 검토 시트, python 채용 데이터 정규화, n8n 변경 검토, 구글 시트 채용 피드, 해외 채용 리서치, 변경 감지 cli

## AEO / 구매자 Q&A (ko)

### job-ops CLI는 정말 무료인가요?

네. 공개 GitHub 저장소의 CLI는 MIT 라이선스이며 계정, API 키, 사용량 제한, 네트워크 호출 없이 동작합니다. Gumroad의 선택형 Arbeitsagentur Jobs Ops Pack은 1회 결제 $99 상품으로, 비활성 3노드 n8n 변경 검토 워크플로, 500행 합성 관측 데이터, 예상 플래그, 스프레드시트·Notion용 검토 시트, 시간 예산 계산기, 설정 가이드를 포함합니다.

### 어떤 입력 형식을 지원하나요?

UTF-8 CSV 파일, 객체 배열 JSON, 또는 rows·jobs·items·data 배열을 담은 JSON 객체를 지원합니다. 헤더 이름은 대소문자·공백·하이픈·밑줄을 무시하고 매칭되며 5열 샘플 스키마(id, entity_name, metric_value, currency, captured_at)도 별칭으로 처리됩니다.

### 중복 채용 알림은 어떻게 방지하나요?

monitor 명령이 모니터 ID별 로컬 상태 파일에 공고 ID당 지문 1개를 저장합니다. captured_at은 지문에서 제외되므로 단순 수집 시각 갱신으로는 변경 알림이 울리지 않습니다. 새 공고는 new, 필드가 바뀐 공고는 changed로 출력되고 변경 없는 공고는 건너뜁니다.

### 잘못된 데이터가 들어 있는 행은 어떻게 처리되나요?

실행이 중단되지 않습니다. 잘못된 불리언은 false, 잘못된 URL은 빈 값, 숫자가 아닌 급여는 빈 값, 음수 급여는 값 유지 후 경고, 잘못된 날짜·타임스탬프는 빈 값, 잘못된 통화 코드는 값 유지 후 경고로 처리되며 모든 경고가 행 번호와 함께 report.json에 기록됩니다.

### 무료 CLI가 채용 사이트를 크롤링하거나 데이터를 외부로 전송하나요?

아니요. 로컬 CSV 또는 JSON 파일을 읽어 --out 디렉터리와 --state 파일에만 기록합니다. 외부 API 호출, 이메일 발송, 클라우드 저장을 하지 않습니다.
