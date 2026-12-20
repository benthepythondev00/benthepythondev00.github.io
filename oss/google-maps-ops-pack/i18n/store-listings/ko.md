# Google Maps Ops Pack: n8n 길찾기 요청 변경 수동 검토, 합성 관측 450개 및 설정 가이드 (ko)

- **언어:** `ko` (한국어)
- **제품 URL:** https://benthepythondev.gumroad.com/l/boyksz?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ko
- **가격:** 79 USD(일회성 결제)
- **현지화 문서 URL:** https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/ko.md
- **무료 MIT 스타터 저장소:** https://github.com/benthepythondev00/google-maps-ops-pack-starter
- **메타 제목:** Google Maps Ops Pack(n8n 변경 검토 + 450행 CSV) | 79 USD
- **메타 설명:** n8n 수동 변경 검토 키트: 비활성 3노드 워크플로, 합성 관측 450개, 예상 플래그, 검토 워크시트, 시간 예산 계산기, 설정 가이드. 79 USD 일회성 결제.

## 부제목

Google 지도 길찾기 요청용 n8n 수동 변경 검토 키트(79 USD 일회성 결제)

## 스토어 설명

Google 지도 길찾기 요청 관측을 id와 unit별로 비교하고, 10% 이상 변경을 n8n에서 표시하며, 스프레드시트나 Notion에서 검토하려는 로컬 SEO 팀과 대행사를 위한 수동 운영 키트입니다.

### 79 USD ZIP 포함 내용

- 비활성 3노드 n8n 워크플로(review_workflow.json): 연속 관측을 id와 unit별로 비교하고 양방향 10% 이상 변화를 표시
- 합성 관측 450개 CSV(observations.csv: id, entity_name, direction_requests, unit, captured_at)와 검증된 예시 두 건(+20%, -25%)이 담긴 expected.csv
- 스프레드시트 또는 Notion용 검토 워크시트(review_queue.csv): status, source_revision, reviewer, decision, review_check 기록
- 작동하는 수식 =B2*B3/60*B4-B5이 포함된 시간 예산 계산기(time_budget.csv): 월 120건, 건당 5분 절약, 시급 30 USD, 비용 50 USD이면 250 USD
- 가져오기, 필드 매핑, 한계를 설명하는 설정 가이드(START_HERE.md): 원본 아카이브는 참고용으로 ZIP에 유지
- 원본 아카이브(google-maps-ops-pack.zip)는 참고용: 워크플로 설정이 비어 있으므로 새 가이드와 새 워크플로를 사용

### 한계 및 범위

ZIP에 실시간 피드, 스크래퍼, 다운로더, 예약 동기화, 연결된 Google Sheets 통합은 포함되지 않습니다. 승인된 자체 내보내기 또는 합성 관측 450개를 사용하세요. 원본 아카이브는 참고용으로 남아 있고 워크플로 설정은 비어 있습니다. 새 가이드와 새 워크플로를 사용하세요. 자동 모니터링이 아닌 수동 변경 검토입니다. AI 지원으로 작성되었습니다.

## 구매

[Google Maps Ops Pack을 79 USD 일회성 결제로 받기](https://benthepythondev.gumroad.com/l/boyksz?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ko)

## 검색 태그

google maps ops pack, google maps 위치 내보내기 검토, 길찾기 요청 n8n, n8n 워크플로 템플릿, n8n 변경 검토, 합성 관측 450개, google maps csv 템플릿, notion 검토 워크시트, 시간 예산 계산기 csv, 수동 n8n 워크플로, 로컬 seo ops 템플릿, google maps 데이터 검토

## AEO / 구매자 질문과 답변 (ko)

### 79 USD 패키지에는 무엇이 포함되나요?

START-HERE ZIP에는 START_HERE.md, review_workflow.json(비활성 3노드 n8n 워크플로), 합성 관측 450개가 담긴 observations.csv, 검증된 플래그 두 건(+20%, -25%)이 담긴 expected.csv, 스프레드시트나 Notion용 검토 워크시트 review_queue.csv, 수식 =B2*B3/60*B4-B5이 담긴 time_budget.csv가 들어 있습니다. 원본 아카이브도 참고용으로 ZIP에 남아 있으며 그 워크플로 설정은 비어 있습니다.

### 패키지가 Google 지도를 스크래핑하거나 Google Sheets에 연결하나요?

아니요. ZIP에는 실시간 피드, 스크래퍼, 다운로더, 예약 동기화, 연결된 Google Sheets 통합이 없습니다. 450개 관측은 합성 데이터입니다. 자체 데이터를 쓰려면 CSV 리더를 연결하고 필드를 매핑하세요. 워크플로는 기본적으로 비활성이며 수동으로 실행합니다.

### n8n 워크플로는 중요한 변경을 어떻게 표시하나요?

id와 unit별로 연속 관측을 captured_at 순으로 정렬하고, 10% 이상(경계 포함) 변화를 양방향으로 표시합니다. 변하지 않은 값은 알림을 만들지 않습니다. 예: West branch 1은 200건에서 시작해 240건(+20%)으로 오르고, 240건으로 유지되다가 180건(-25%)으로 내려갑니다. 같은 시각에 값이 충돌하면 실행을 멈추고, 관측이 하나뿐이면 비교하지 않습니다. 임계값 minimumPercent를 수정할 수 있습니다.

### Google 지도 비즈니스 데이터를 검토하는 무료 CLI가 있나요?

네. mapsops.py는 MIT 라이선스 Python 3.9+ CLI와 로컬 JSON API입니다. Google 지도 비즈니스 스냅샷 CSV를 프로필 점수, 카테고리 및 도시별 중앙값, 리뷰 등급, 플래그, next_action으로 검토하며 GitHub에서 37개 테스트를 통과합니다. 별도의 79 USD 패키지와는 독립적입니다.

### 자체 내보내기는 어떻게 사용하나요?

안정적인 id, 설명적인 entity_name, 양수 숫자 direction_requests, 일관된 unit(requests), 시간대가 포함된 ISO 타임스탬프 captured_at을 매핑하세요. Sample observations를 CSV 리더로 바꿉니다. 같은 매장 위치와 기간 길이를 사용하고 휴무 및 영업시간 변경을 확인하세요. time_budget.csv를 수식이 활성화된 상태로 가져오세요. 월 120건, 건당 5분 절약, 시급 30 USD, 비용 50 USD이면 250 USD입니다.
