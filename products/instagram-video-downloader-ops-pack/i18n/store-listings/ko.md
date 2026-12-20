# Instagram Video Downloader Ops Pack: n8n 비디오 인사이트 검토, 관측 400건 및 설정 가이드 (ko)

- **로케일:** `ko` (한국어)
- **제품 URL:** https://benthepythondev.gumroad.com/l/hngpcu?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ko
- **가격:** 59 USD (1회 결제)
- **현지화 랜딩 사본:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/ko.md
- **LLM 참고 문서:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/llms/ko.txt
- **영어 랜딩 사본:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/en.md
- **메타 제목:** Instagram Video Downloader Ops Pack (n8n 비디오 인사이트 검토 + 400행 CSV) | 59 USD
- **메타 설명:** 수동 n8n 변경 검토 키트: 비활성 3노드 워크플로, Instagram 비디오 재생 수 합성 관측 400건, 예상 플래그 2건, 검토 시트, 시간 예산 계산기, 설정 가이드. 1회 결제 59 USD.

## 부제

Instagram 비디오 재생 수 관측을 검토하는 수동 n8n 키트 (합성 400행, 10% 플래그), 1회 결제 59 USD

## 스토어 설명

정기적인 Instagram 비디오 재생 수 관측을 ID와 단위별로 비교하고 10% 이상 변화를 n8n에서 표시한 뒤 스프레드시트나 Notion에서 검토하는 소셜 미디어 및 분석 팀용 수동 운영 키트입니다.

### 59 USD ZIP 포함 내용

- ID와 단위별로 연속 관측을 비교하고 양방향 10% 이상 변화를 표시하는 비활성 3노드 n8n 워크플로(review_workflow.json)
- 합성 관측 400건 CSV(observations.csv; id, entity_name, video_plays, unit, captured_at)와 검증된 예시 플래그 2건(+20%, -25%)이 담긴 expected.csv
- 스프레드시트나 Notion에서 검토하기 위한 워크시트(review_queue.csv)
- 절약 시간과 월간 순절감액을 계산하는 수식이 작동하는 시간 예산 계산기(time_budget.csv)
- 가져오기, 필드 매핑, 제한을 정리한 설정 가이드(START_HERE.md). 원본 아카이브는 참고용으로 ZIP에 유지
- 원본 아카이브는 참고용으로 유지되며 워크플로 설정이 비어 있습니다. 대신 새 가이드와 새 워크플로를 사용합니다

### 제한과 범위

라이브 피드, 스크레이퍼, 다운로더, 예약 동기화, 연결된 Google 스프레드시트 통합은 ZIP에 포함되지 않습니다. 자신의 내보낸 인사이트나 합성 관측 400건을 사용하세요. 이 키트는 비디오 재생 수를 검토하며 Instagram 비디오를 다운로드하거나 비공개 계정을 읽지 않습니다. 원본 아카이브는 참고용으로 ZIP에 남아 있고 워크플로 설정이 비어 있습니다. 새 가이드와 새 워크플로를 사용하세요. 독립 키트이며 Instagram 또는 Meta와 제휴하거나 승인받지 않았습니다. AI 지원으로 제작했습니다.

## 구매 안내

[Instagram Video Downloader Ops Pack을 1회 결제 59 USD로 구매](https://benthepythondev.gumroad.com/l/hngpcu?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ko)

## 검색 태그

instagram n8n, video insights, n8n workflow, n8n 템플릿, instagram reels, 변경 검토, 관측 400건, csv 데이터, notion 시트, 시간 예산, 10% 플래그, 수동 키트

## 구매자 질문과 답변 (ko)

### 이 팩은 Instagram 비디오를 다운로드하거나 라이브 데이터를 수집하나요?

아니요. 직접 내보낸 Instagram 비디오 재생 수 인사이트를 검토하는 수동 n8n 키트입니다. 라이브 피드, 스크레이퍼, 다운로더, 예약 동기화, 연결된 Google 스프레드시트 통합은 포함되지 않습니다. 내장 관측 4건은 자격 증명 없이 실행되며 400행 샘플은 합성 데이터입니다.

### 59 USD 키트에는 무엇이 들어 있나요?

START-HERE ZIP에는 비활성 3노드 n8n 워크플로(review_workflow.json), 합성 관측 400건(observations.csv), 예시 플래그 2건(+20%, -25%)이 담긴 expected.csv, 검토 시트(review_queue.csv), 시간 예산 계산기(time_budget.csv), 설정 가이드(START_HERE.md)가 포함됩니다. 원본 아카이브는 빈 워크플로 설정 상태로 참고용으로 남아 있습니다.

### 워크플로는 어떻게 변화를 표시하나요?

ID와 단위별로 연속 관측을 비교하고 양방향에서 10% 이상 변화를 표시합니다. 내장 예시에서 Studio reel 1은 5,000회 재생에서 시작해 6,000회(+20%)로 오르고, 그대로 유지된 뒤 4,500회(-25%)로 내려갑니다. 변화가 없는 관측은 알림을 만들지 않으며 단일 관측에는 비교 대상이 없습니다. 같은 시각에 모순되는 관측이 있으면 실행이 중지됩니다. 임계값을 바꾸려면 Flag material changes 노드의 minimumPercent를 편집합니다.

### 자신의 Instagram 비디오 인사이트 내보내기를 사용할 수 있나요?

예. CSV 리더를 연결하고 필드를 id, entity_name, video_plays, unit, captured_at에 매핑하세요. id는 수정본 간에 안정적, entity_name은 설명형, video_plays는 양수 숫자, unit은 일관되게(plays), captured_at은 시간대가 포함된 ISO 타임스탬프여야 합니다. 같은 기간과 비교하고 프로모션 재생은 분리하세요. 400행 합성 테스트 전체에서는 플래그 200건이 예상됩니다. 시간 예산 계산기는 검토 120건, 절약 시간 0분, 시급 30 USD, 비용 0 USD에서 시작하고 수식은 =B2*B3/60*B4-B5입니다. 5분 절약과 50 USD 비용이면 250 USD가 됩니다.

### 팩 가격과 구매처는 어디인가요?

Gumroad에서 1회 결제 59 USD입니다. 결제와 디지털 배포는 Gumroad가 기록 판매자(merchant of record)로 처리합니다. 구매 후 먼저 START-HERE ZIP을 열고 review_workflow.json을 n8n으로 가져와 자격 증명 없이 수동으로 실행하세요.
