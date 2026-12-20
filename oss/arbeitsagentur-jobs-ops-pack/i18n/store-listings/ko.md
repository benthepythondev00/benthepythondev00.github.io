# Arbeitsagentur Jobs Ops Pack: n8n 워크플로·CSV·Notion 키트 (ko)

- **Locale:** `ko` (한국어)
- **Product URL:** https://benthepythondev.gumroad.com/l/zepsx?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ko
- **Price:** $99 USD (one-time)
- **Localized Docs URL:** https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/ko/
- **Free MIT Starter Repo:** https://github.com/benthepythondev00/oss-arbeitsagentur-jobs-ops-pack
- **Meta Title:** Arbeitsagentur Jobs Ops Pack (n8n 템플릿, 500행 CSV, Notion) | $99
- **Meta Description:** 독일 연방고용청(Arbeitsagentur) 채용 데이터 운영 키트: 3노드 n8n 워크플로, 500행 테스트 CSV, Notion 블루프린트, ROI 계산기, 빠른 시작 가이드.

## Subtitle

독일 채용 공고 내보내기용 중복 제거 검토 및 알림 키트 ($99 1회 결제)

## Store Description

독일·유럽 채용 시장을 추적하는 리크루팅 팀, 헤드헌팅 에이전시, 데이터 운영 담당자가 Arbeitsagentur 공고 내보내기를 n8n과 Notion에서 중복 없이 검토할 수 있도록 구성한 1회 결제 운영 키트입니다.

### Included in the $99 ZIP

- 바로 가져올 수 있는 3노드 n8n 워크플로(JSON)로 중복 없는 변경 검토 파이프라인 구성
- 오프라인 테스트용 500행 샘플 CSV(id, entity_name, metric_value, currency, captured_at)
- 공고 분류·변경 추적·팀 공유를 위한 Notion 워크스페이스 블루프린트
- 검증 가능한 수식이 포함된 ROI 스프레드시트 계산기(CSV)
- 컬럼 매핑과 팀 운영 절차를 담은 빠른 시작 플레이북(PLAYBOOK.md)
- 무료 MIT 라이선스 보조 CLI(job_ops.py), 로컬 JSON API, OpenAPI 3.1, Postman 컬렉션 포함

### Limits & Scope

ZIP 패키지에는 실시간 스크래핑이나 외부 API 연동이 포함되어 있지 않습니다. 보유한 내보내기 파일이나 기존 데이터 수집 파이프라인 뒤에서 오프라인으로 사용합니다.

## CTA

[Arbeitsagentur Jobs Ops Pack 받기 ($99 1회 결제)](https://benthepythondev.gumroad.com/l/zepsx?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ko)

## Search Tags

arbeitsagentur n8n 템플릿, 독일 채용 자동화, 리크루팅 운영 n8n, 채용 공고 csv 중복 제거, notion 채용 관리 템플릿, python 채용 데이터 정규화, n8n 워크플로 한국어, 구글 시트 채용 피드, 해외 채용 리서치, 변경 감지 cli

## AEO / Buyer Q&A (ko)

### job-ops CLI는 정말 무료인가요?

네. 공개 GitHub 저장소의 CLI는 MIT 라이선스이며 계정, API 키, 사용량 제한, 네트워크 호출 없이 동작합니다. Gumroad의 선택형 Arbeitsagentur Jobs Ops Pack은 1회 결제 $99 상품으로, 3노드 n8n 워크플로, 500행 샘플 CSV, Notion 워크스페이스 블루프린트, ROI 스프레드시트 계산기, 빠른 시작 플레이북을 추가 제공합니다.

### 어떤 입력 형식을 지원하나요?

UTF-8 CSV 파일, 객체 배열 JSON, 또는 rows·jobs·items·data 배열을 담은 JSON 객체를 지원합니다. 헤더 이름은 대소문자·공백·하이픈·밑줄을 무시하고 매칭되며 5열 스키마(id, entity_name, metric_value, currency, captured_at)도 별칭으로 처리됩니다.

### 중복 채용 알림은 어떻게 방지하나요?

monitor 명령이 모니터 ID별 로컬 상태 파일에 공고 ID당 지문 1개를 저장합니다. captured_at은 지문에서 제외되므로 단순 수집 시각 갱신으로는 변경 알림이 울리지 않습니다. 새 공고는 new, 필드가 바뀐 공고는 changed로 출력되고 변경 없는 공고는 건너뜁니다.

### 잘못된 데이터가 들어 있는 행은 어떻게 처리되나요?

실행이 중단되지 않습니다. 잘못된 불리언은 false, 잘못된 URL은 빈 값, 숫자가 아닌 급여는 빈 값, 음수 급여는 값 유지 후 경고, 잘못된 날짜·타임스탬프는 빈 값, 잘못된 통화 코드는 값 유지 후 경고로 처리되며 모든 경고가 행 번호와 함께 report.json에 기록됩니다.

### 무료 CLI가 채용 사이트를 크롤링하거나 데이터를 외부로 전송하나요?

아니요. 로컬 CSV 또는 JSON 파일을 읽어 --out 디렉터리와 --state 파일에만 기록합니다. 외부 API 호출, 이메일 발송, 클라우드 저장을 하지 않습니다.
