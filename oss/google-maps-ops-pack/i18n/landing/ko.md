# Python 명령 하나로 Google 지도 비즈니스 스냅샷 검토

> n8n 수동 변경 검토 키트: 비활성 3노드 워크플로, 합성 관측 450개, 예상 플래그, 검토 워크시트, 시간 예산 계산기, 설정 가이드. 79 USD 일회성 결제.

- **메타 제목:** Google Maps Ops Pack(n8n 변경 검토 + 450행 CSV) | 79 USD
- **메타 설명:** n8n 수동 변경 검토 키트: 비활성 3노드 워크플로, 합성 관측 450개, 예상 플래그, 검토 워크시트, 시간 예산 계산기, 설정 가이드. 79 USD 일회성 결제.
- **언어:** [English](https://benthepythondev00.github.io/oss/google-maps-ops-pack/README.md) | [Deutsch](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/de.md) | [Español](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/es.md) | [Français](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/ja.md) | [한국어](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/ko.md)

MIT 라이선스의 무료 CLI입니다. Google 지도 비즈니스 내보내기를 읽어 모든 행을 검증하고, 프로필 완성도를 0에서 100으로 점수화하며, 리뷰 수와 평점을 카테고리와 도시별 중앙값과 비교하고, 기회 점수와 다음 작업을 정한 뒤 확장 CSV, Markdown 요약, JSON을 작성합니다. n8n, Postman, 스크립트를 위해 같은 채점 행을 로컬 읽기 전용 JSON API로 제공합니다.

MIT 라이선스. Python 3.9 이상. 표준 라이브러리만 사용하며 API 키와 네트워크 호출이 없습니다.

## mapsops가 하는 일

`mapsops.py`는 외부 의존성이 없는 Python 3.9+ 명령줄 도구로 Google 지도 비즈니스 스냅샷 CSV를 검토합니다. `place_id`, `name`, `city`, `category`, `rating`, `review_count`가 필요하며 연락처, 영업시간, 좌표, 주, `captured_at` 선택 열을 받습니다. 중복 place ID와 잘못된 숫자는 CSV 줄 번호와 함께 거부하고 추가 열은 확장 출력에 유지합니다. 각 행에는 `profile_score`, `opportunity_score`, 카테고리 및 도시별 중앙값, 리뷰와 평점 차이, 리뷰 등급, 플래그, 하나의 `next_action`이 붙습니다.

### 반복 가능한 로컬 SEO 분류용

같은 입력은 같은 채점 파일을 만듭니다. 불완전한 프로필은 채워 넣지 않고 플래그를 표시하며, 전화, 웹사이트, 주소, 영업시간, 좌표, 평점이 없으면 빈 상태로 둡니다. 예제 `examples/businesses.csv`에는 4개 도시, 3개 카테고리의 가상 기업 14곳이 있으며 출력에서 모든 플래그 유형이 발생합니다.

로컬 API는 `python3 mapsops.py serve examples/businesses.csv --port 8765`로 시작합니다. 경로는 `GET /businesses`, `GET /businesses/{place_id}`, `GET /summary`, `GET /schema`, `GET /health`입니다. OpenAPI 3.1, Postman v2.1, `SKILL.md`도 같은 저장소에 있습니다.

### 실행당 파일

- `reports/audit.csv`: 계산된 모든 열이 있는 확장 행
- `reports/summary.md`: 중앙값, 플래그, 주요 기회
- `reports/audit.json`: 스크립트용 채점 행과 요약

## 빠른 시작

### 공개 저장소 복제

Python 3.9 이상. 설치할 것은 없습니다.

```bash
git clone https://github.com/benthepythondev00/google-maps-ops-pack-starter.git
cd google-maps-ops-pack-starter
```

### 스냅샷 CSV 검토

자체 내보내기나 포함된 가상 샘플을 전달하고 출력 경로를 지정하세요.

```bash
python3 mapsops.py examples/businesses.csv --csv reports/audit.csv --md reports/summary.md --json reports/audit.json
```

명령은 Markdown 요약을 출력합니다. 포함된 샘플에서는 기업 14곳, 도시 4개, 평균 평점 4.47, 총 리뷰 1,294개, 중앙값 58개, 평균 프로필 점수 91.1과 모든 플래그 유형을 보고합니다.

### 채점 행을 로컬에서 제공

n8n, Postman, 스크립트용으로 루프백에서 읽기 전용 JSON API를 시작합니다. API 키와 외부 요청이 없습니다.

```bash
python3 mapsops.py serve examples/businesses.csv --port 8765
curl -sS http://127.0.0.1:8765/summary
```

`python3 -m unittest discover -s tests -v`로 테스트를 실행합니다. 스타터에는 수식, 검증, CLI 출력, HTTP 경로를 다루는 37개 테스트가 있습니다.

## 샘플 실행 결과

포함된 [businesses.csv](https://benthepythondev00.github.io/oss/google-maps-ops-pack/examples/businesses.csv)에는 가상 기업 14곳이 있습니다. 요약은 도시 4개와 카테고리 3개, 평균 평점 4.47, 총 리뷰 1,294개, 기업당 리뷰 중앙값 58개, 평균 프로필 점수 91.1을 보고합니다.

- **14** 채점한 기업
- **4** 포함 도시
- **3** 포함 카테고리
- **91.1** 평균 프로필 점수
- **13** 발생한 플래그 유형

### 14행 샘플의 플래그

샘플에서는 missing_phone(1), missing_website(1), missing_address(1), missing_hours(2), missing_coordinates(2), missing_rating(2), low_reviews(3), no_reviews(2), below_market_reviews(7), rating_risk(2), below_market_rating(5), duplicate_phone(2), duplicate_website(2)가 발생합니다. 플래그는 선별용 휴리스틱이며 순위나 평가가 아닙니다.

## 명령과 출력

| 명령 | 작성하거나 반환하는 내용 |
| --- | --- |
| `python3 mapsops.py INPUT --csv audit.csv --md summary.md --json audit.json` | 채점한 스냅샷의 확장 CSV, Markdown 요약, JSON |
| `python3 mapsops.py serve INPUT --port 8765` | 127.0.0.1의 로컬 읽기 전용 JSON API(/businesses, /businesses/{place_id}, /summary, /schema, /health) |
| `--low-reviews N`(기본 10) | 이 값보다 리뷰 수가 적으면 행에 `low_reviews`를 붙임 |
| `--rating-risk N`(기본 4.0) | 리뷰가 5개 이상인 행의 평점이 이 값보다 낮으면 `rating_risk`를 붙임 |

잘못된 숫자는 CSV 줄 번호와 종료 코드 2로 실행을 멈추고 출력 파일을 쓰지 않습니다. 중복 `place_id` 값은 거부됩니다. OpenAPI 3.1은 `openapi-3.1.json`, Postman Collection v2.1은 `postman_collection.json`에 있습니다.

## 무료 CLI가 하지 않는 일

- 리스팅을 가져오거나 Google 지도를 스크래핑하거나 데이터 API를 호출하거나 데이터베이스를 읽지 않습니다. 제공한 CSV만 계산합니다.
- 플래그와 점수는 선별용 휴리스틱이며 순위, 평가, 프로필 변경으로 노출이 늘어난다는 약속이 아닙니다. 리뷰 수가 적은 것은 새 비즈니스이거나 작은 카테고리일 수 있습니다.
- 샘플 14행은 가상 데이터입니다. 플래그에 따라 조치하기 전에 자체 내보내기로 바꾸세요.
- 유료 Google Maps Ops Pack은 길찾기 요청용 별도의 수동 n8n 변경 검토 키트입니다. 실시간 피드, 스크래퍼, 다운로더, 예약 동기화, 연결된 Google Sheets 통합은 포함되지 않습니다.

## 자주 묻는 질문

### mapsops CLI는 정말 무료인가요?

네. CLI와 로컬 JSON API는 MIT 라이선스이며 계정, API 키, 할당량, 네트워크 호출 없이 실행됩니다. Gumroad의 선택형 Google Maps Ops Pack은 별도의 79 USD 일회성 구매로, 비활성 3노드 n8n 변경 검토 워크플로, 합성 관측 450개, expected.csv, 검토 워크시트, 시간 예산 계산기, 설정 가이드가 포함됩니다.

### mapsops에는 어떤 CSV 열이 필요한가요?

필수 열은 place_id, name, city, category, rating, review_count입니다. 선택 열은 state, phone, website, address, has_hours, latitude, longitude, captured_at(YYYY-MM-DD)입니다. 추가 열은 확장 CSV에 유지됩니다.

### 점수와 플래그는 어떻게 계산되나요?

profile_score는 카테고리 10, 전화 15, 웹사이트 15, 주소 15, 영업시간 10, 좌표 10, 주 5, 평점 있음 10, 리뷰 1개 이상 10을 더하며 최대 100입니다. opportunity_score는 missing_phone 15, missing_website 15, missing_address 5, missing_hours 5, missing_coordinates 5, no_reviews 15, low_reviews 10, below_market_reviews 10, rating_risk 15, below_market_rating 5를 더하며 100으로 제한됩니다. 중앙값은 카테고리와 도시로 묶습니다.

### mapsops가 Google 지도를 스크래핑하거나 데이터를 업로드하나요?

아니요. 전달한 CSV만 읽고 선택한 출력 경로에만 쓰며 serve를 실행할 때만 루프백 HTTP 서버를 시작합니다. Google, Apify 또는 다른 서비스를 호출하지 않습니다.

### 79 USD Google Maps Ops Pack에는 무엇이 포함되나요?

현재 Gumroad 리스팅에는 START-HERE ZIP이 포함되며 START_HERE.md, review_workflow.json(비활성 3노드 n8n 워크플로), observations.csv(합성 관측 450개), expected.csv(검증된 플래그 두 건, +20%와 -25%), review_queue.csv(스프레드시트 또는 Notion용 워크시트), time_budget.csv(수식 =B2*B3/60*B4-B5)가 들어 있습니다. 원본 아카이브는 워크플로 설정이 빈 상태로 참고용으로 남습니다. 실시간 피드, 스크래퍼, 다운로더, 예약 동기화, 연결된 Google Sheets 통합은 포함되지 않습니다. AI 지원으로 작성되었습니다.

## Google Maps Ops Pack, 79 USD 일회성 결제

유료 패키지는 길찾기 요청을 위한 비활성 3노드 n8n 변경 검토 워크플로, 예상 플래그가 있는 합성 관측 450개, 스프레드시트나 Notion용 검토 워크시트, 시간 예산 계산기, 설정 가이드를 더합니다. 무료 MIT CLI와 로컬 JSON API는 GitHub에서 계속 무료입니다.

- **79 USD 패키지 받기:** https://benthepythondev.gumroad.com/l/boyksz?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ko
- **스타터 저장소 읽기:** https://benthepythondev00.github.io/oss/google-maps-ops-pack/README.md
- **무료 MIT 스타터 저장소:** https://github.com/benthepythondev00/google-maps-ops-pack-starter
- **현지화 문서 URL:** https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/ko.md
- **스토어 설명:** https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/store-listings/ko.md

## 저장소 파일

- [mapsops.py](https://benthepythondev00.github.io/oss/google-maps-ops-pack/mapsops.py)
- [README.md](https://benthepythondev00.github.io/oss/google-maps-ops-pack/README.md)
- [SKILL.md](https://benthepythondev00.github.io/oss/google-maps-ops-pack/SKILL.md)
- [llms.txt](https://benthepythondev00.github.io/oss/google-maps-ops-pack/llms.txt)
- [openapi-3.1.json](https://benthepythondev00.github.io/oss/google-maps-ops-pack/openapi-3.1.json)
- [postman_collection.json](https://benthepythondev00.github.io/oss/google-maps-ops-pack/postman_collection.json)
- [apis.json](https://benthepythondev00.github.io/oss/google-maps-ops-pack/apis.json)
- [context7.json](https://benthepythondev00.github.io/oss/google-maps-ops-pack/context7.json)
- [examples/businesses.csv](https://benthepythondev00.github.io/oss/google-maps-ops-pack/examples/businesses.csv)
- [tests/test_mapsops.py](https://benthepythondev00.github.io/oss/google-maps-ops-pack/tests/test_mapsops.py)
- [scripts/build_i18n_docs.py](https://benthepythondev00.github.io/oss/google-maps-ops-pack/scripts/build_i18n_docs.py)
- [LICENSE](https://benthepythondev00.github.io/oss/google-maps-ops-pack/LICENSE)

2026-12-20 benthepythondev 게시. Google Maps Ops Pack용 무료 스타터.
