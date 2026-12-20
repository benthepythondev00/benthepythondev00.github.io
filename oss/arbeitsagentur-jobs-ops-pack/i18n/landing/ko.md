# Python 명령어 하나로 Arbeitsagentur 채용 공고 정리

> 독일 연방고용청(Arbeitsagentur) 채용 공고 CSV/JSON 내보내기를 중복 없는 알림 피드, Google 스프레드시트용 CSV, JSON 감사 리포트로 변환하는 MIT 라이선스 Python CLI.

- **메타 제목:** Arbeitsagentur Jobs Ops Pack (n8n 변경 검토 + 500행 CSV) | $99
- **메타 설명:** 수동 n8n 변경 검토 키트: 비활성 3노드 워크플로, 500행 합성 관측 데이터, 예상 플래그, 검토 시트, 시간 예산 계산기, 설정 가이드. 1회 결제 $99.
- **언어 선택:** [English](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/) | [Deutsch](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/de.md) | [Español](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/es.md) | [Français](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/ja.md) | [한국어](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/ko.md)

독일 연방고용청(Arbeitsagentur) 채용 내보내기 파일의 제각각인 헤더를 단일 스키마로 매핑하고, 중복 공고 ID를 제거하며, 잘못된 급여·날짜·URL·불리언 값을 표시한 뒤 Google 스프레드시트용 CSV와 n8n·웹훅용 JSON을 생성하는 무료 CLI입니다. monitor 명령은 신규 또는 변경된 공고만 출력합니다.

MIT 라이선스. Python 3.11 이상. 표준 라이브러리만 사용하며 API 키나 외부 네트워크 호출이 없습니다.

## job-ops 기능 요약

job-ops는 독일 연방고용청(Arbeitsagentur) 채용 내보내기를 중복 없는 깔끔한 레코드로 변환하는 MIT 라이선스 무료 Python CLI입니다. CSV 또는 JSON을 읽어 공통 헤더 별칭을 표준 필드로 매핑하고, 중복 공고 ID를 제거하며, 잘못된 급여·타임스탬프·날짜·URL·불리언 값을 기록한 뒤 5개의 출력 파일을 생성합니다. `monitor` 명령은 모니터 ID별 로컬 상태 파일에 지문을 저장해 n8n의 `onlyChanges` 및 `monitorId` 패턴처럼 신규 또는 변경된 행만 내보냅니다.

### 반복 가능한 채용 알림 워크플로에 최적화

동일한 입력은 항상 바이트 단위로 같은 출력 파일을 생성하므로 일별 내보내기를 수동 정리 없이 비교하고 n8n, Google 스프레드시트, 웹훅으로 넘길 수 있습니다. 중복된 공고 ID는 첫 번째 행만 유지하고 이후 행은 `duplicates.csv`에 기록합니다.

monitor 지문은 `captured_at`을 제외하므로 단순 재수집 시각 변경만으로 오탐 알림이 발생하지 않습니다. 신규 공고는 `new`, 수정된 공고는 `changed`로 출력되며 상태 파일은 출력 완료 후 원자적으로 갱신됩니다.

### 실행당 생성 파일

- `jobs.jsonl`: 정규화된 레코드
- `jobs_handoff.json`: 웹훅 또는 n8n 페이로드
- `sheets.csv`: Google 스프레드시트용 CSV
- `duplicates.csv`: 제외된 중복 행과 사유
- `report.json`: 집계 및 경고 리포트

## 빠른 시작

### 공개 저장소 복제

Python 3.11 이상이면 추가 패키지 설치 없이 바로 실행됩니다.

```bash
git clone https://github.com/benthepythondev00/benthepythondev00.github.io.git
cd benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack
```

### 내보내기 파일 정규화

CSV 또는 JSON 파일 경로(표준 입력은 `-`)와 출력 디렉터리를 지정합니다.

```bash
python3 job_ops.py normalize examples/sample_jobs.csv --out out
```

한 줄짜리 JSON 요약을 출력하고 5개의 결과 파일을 저장합니다.

```json
{"accepted": 19, "duplicates": 1, "out": "out", "rows_read": 20, "warnings_count": 10}
```

### 리포트 확인 후 monitor 또는 로컬 API 실행

`out/report.json`과 `out/duplicates.csv`에서 경고와 중복 행을 검토하세요. `out/sheets.csv`를 Google 스프레드시트로 가져오거나, n8n 알림 단계 앞에서 `monitor`를 실행해 변경분만 전달하거나, `serve`로 읽기 전용 로컬 JSON API를 띄울 수 있습니다. 경고나 중복이 있을 때 종료 코드 1로 중단하려면 `--strict`를 추가합니다.

```bash
python3 job_ops.py audit examples/sample_jobs.csv
python3 job_ops.py monitor examples/sample_jobs.csv \
  --state state/arbeitsagentur.json --out monitor-out --monitor-id arbeitsagentur-jobs
python3 job_ops.py serve examples/sample_jobs.csv --port 8765
python3 job_ops.py payback
```

## 샘플 실행 결과

포함된 [sample_jobs.csv](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/examples/sample_jobs.csv)는 20개 행으로 구성되어 UTC 오프셋 변환, 날짜 전용 타임스탬프, 중복 ID, 잘못된 불리언, 숫자가 아닌 급여, 음수 급여, 잘못된 URL, 잘못된 타임스탬프, 잘못된 입사일, 잘못된 통화 코드, 누락된 ID 및 빈 제목을 모두 검증합니다. CLI는 20행 중 19건을 채택하고 중복 1건을 제외한 뒤 10건의 경고를 기록합니다.

- **20** 읽은 행
- **19** 채택된 공고
- **1** 중복 제거
- **10** 경고

### 코드별 샘플 경고 건수

5열 샘플 스키마(`id, entity_name, metric_value, currency, captured_at`)도 별칭으로 바로 매핑됩니다(`id`→`job_id`, `entity_name`→`employer`, `metric_value`→`salary`). [pack_schema_sample.csv](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/examples/pack_schema_sample.csv)의 5행은 경고 0건으로 통과합니다.

## 명령어 및 출력

| 명령어 | 출력 파일 또는 반환값 |
| --- | --- |
| `normalize INPUT --out DIR` | `jobs.jsonl`, `jobs_handoff.json`, `sheets.csv`, `duplicates.csv`, `report.json` |
| `audit INPUT` | 파일을 쓰지 않고 동일한 감사 리포트를 JSON으로 출력 |
| `monitor INPUT --state FILE --out DIR` | `new_jobs.jsonl`, `new_jobs.json`, `new_jobs.csv`, `duplicates.csv`, `report.json` 및 상태 파일 원자적 갱신 |
| `serve INPUT --port 8765` | 127.0.0.1 읽기 전용 로컬 JSON API: `/health`, `/schema`, `/summary`, `/jobs`, `/jobs/{job_id}` |
| `payback` | 월간 절감 시간 가치, 월간 효과, 회수 기간(일), 첫해 순효과 계산 |

`sheets.csv` 헤더는 `Job ID, Title, Occupation, Employer, City, Region, Remote, Remote Type, Full Time, Salary, Currency, Published At, Entry Date, URL`입니다. `monitor` 출력에는 `Change Type` 열이 추가됩니다.

## 회수 기간 모델

`python3 job_ops.py payback` 기본 가정은 주당 4시간 절감, 시간당 $65, 대체 SaaS 비용 월 $0, 팩 1회 결제 가격 $99, 연 52주입니다. 사용자가 수정할 수 있는 계산 입력값이며 절감 효과를 보장하지는 않습니다.

| 지표 | 기본 계산 결과 |
| --- | --- |
| 월간 절감 시간 가치 | $1,126.67 |
| 월간 효과 | $1,126.67 |
| 투자 회수 기간 | 2.67일 |
| 첫해 순효과 (팩 가격 제외) | $13,421.04 |

`--hours-saved-weekly`, `--hourly-rate`, `--saas-monthly`, `--pack-price` 옵션으로 직접 조정할 수 있습니다.

## 무료 CLI가 하지 않는 일

- Bundesagentur für Arbeit이나 기타 채용 사이트를 스크래핑하지 않으며, 이메일 발송이나 ATS·스프레드시트 API 호출을 수행하지 않습니다.
- 호스팅 서버에 데이터를 저장하지 않습니다. 모든 명령은 로컬 파일을 읽고 `--out`과 `--state` 경로에만 기록합니다.
- n8n 워크플로를 대체하지 않고, 자동화 단계에 바로 넣을 수 있는 깨끗한 JSON/CSV 생성과 반복 실행 시 변경 감지를 담당합니다.
- 유료 팩에 포함된 n8n 워크플로, 500행 합성 관측 데이터, 예상 플래그, 검토 시트, 시간 예산 계산기, 설정 가이드는 포함하지 않습니다.

## 자주 묻는 질문

### job-ops CLI는 정말 무료인가요?

네. 공개 GitHub 저장소의 CLI는 MIT 라이선스이며 계정, API 키, 사용량 제한, 네트워크 호출 없이 동작합니다. Gumroad의 선택형 Arbeitsagentur Jobs Ops Pack은 1회 결제 $99 상품으로, 비활성 3노드 n8n 변경 검토 워크플로, 500행 합성 관측 데이터, 예상 플래그, 스프레드시트·Notion용 검토 시트, 시간 예산 계산기, 설정 가이드를 포함합니다.

### 어떤 입력 형식을 지원하나요?

UTF-8 CSV 파일, 객체 배열 JSON, 또는 rows·jobs·items·data 배열을 담은 JSON 객체를 지원합니다. 헤더 이름은 대소문자·공백·하이픈·밑줄을 무시하고 매칭되며 5열 스키마(id, entity_name, metric_value, currency, captured_at)도 별칭으로 처리됩니다.

### 중복 채용 알림은 어떻게 방지하나요?

monitor 명령이 모니터 ID별 로컬 상태 파일에 공고 ID당 지문 1개를 저장합니다. captured_at은 지문에서 제외되므로 단순 수집 시각 갱신으로는 변경 알림이 울리지 않습니다. 새 공고는 new, 필드가 바뀐 공고는 changed로 출력되고 변경 없는 공고는 건너뜁니다.

### 잘못된 데이터가 들어 있는 행은 어떻게 처리되나요?

실행이 중단되지 않습니다. 잘못된 불리언은 false, 잘못된 URL은 빈 값, 숫자가 아닌 급여는 빈 값, 음수 급여는 값 유지 후 경고, 잘못된 날짜·타임스탬프는 빈 값, 잘못된 통화 코드는 값 유지 후 경고로 처리되며 모든 경고가 행 번호와 함께 report.json에 기록됩니다.

### 무료 CLI가 채용 사이트를 크롤링하거나 데이터를 외부로 전송하나요?

아니요. 로컬 CSV 또는 JSON 파일을 읽어 --out 디렉터리와 --state 파일에만 기록합니다. 외부 API 호출, 이메일 발송, 클라우드 저장을 하지 않습니다.

## Arbeitsagentur Jobs Ops Pack, 1회 결제 $99

유료 팩에는 비활성 3노드 n8n 변경 검토 워크플로, 500행 합성 공고 관측 데이터, 예상 플래그, 스프레드시트·Notion용 검토 시트, 시간 예산 계산기, 설정 가이드가 포함됩니다. 무료 CLI는 계속 무료로 유지됩니다.

- **$99 팩 받기:** https://benthepythondev.gumroad.com/l/zepsx?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ko
- **구매 가이드 읽기:** https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/
- **무료 MIT 스타터 저장소:** https://github.com/benthepythondev00/oss-arbeitsagentur-jobs-ops-pack
- **현지화 문서 URL:** https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/ko.md
- **스토어 설명:** https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/store-listings/ko.md

## 저장소 파일

- [job_ops.py](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/job_ops.py)
- [README.md](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/README.md)
- [SKILL.md](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/SKILL.md)
- [llms.txt](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/llms.txt)
- [openapi-3.1.json](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/openapi-3.1.json)
- [postman_collection.json](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/postman_collection.json)
- [apis.json](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/apis.json)
- [context7.json](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/context7.json)
- [LICENSE](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/LICENSE)

2026-12-15 공개, 2026-12-20 다국어 현지화 (benthepythondev). Arbeitsagentur Jobs Ops Pack 무료 스타터.
