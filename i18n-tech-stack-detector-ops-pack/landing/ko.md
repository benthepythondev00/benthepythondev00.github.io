# Tech Stack Detector Ops Pack (n8n 2회 스캔 확인 키트)

> 두 번의 전체 스캔과 높은 신뢰도가 확인된 경우에만 새 기술 스택 종속성을 확정하고 실패한 스캔을 무시하는 오프라인 n8n 키트. 합성 데이터 600행, 99 USD.

- **메타 제목:** Tech Stack Detector Ops Pack | n8n 2회 스캔 확인 | 99 USD
- **메타 설명:** 두 번의 전체 스캔과 높은 신뢰도가 확인된 경우에만 새 기술 스택 종속성을 확정하고 실패한 스캔을 무시하는 오프라인 n8n 키트. 합성 데이터 600행, 99 USD.
- **언어:** [English](https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/ko.md)
- **가격:** 99 USD (일회성 결제)
- **제품 URL:** https://benthepythondev.gumroad.com/l/ntqopa?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ko
- **스토어 등록:** https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/store-listings/ko.md
- **LLM 참조:** https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/llms/ko.txt

B2B SaaS 운영 팀을 위한 오프라인 n8n 기술 스택 변경 검증 키트입니다. 신뢰도 0.7 이상의 완전한 스캔 두 번을 확인한 뒤 새 종속성을 확정하고 실패한 스캔을 무시합니다. 합성 CSV 600행, 참조 결과 2건, Notion 개요, ROI 계산기를 포함하며 99 USD 일회성 결제입니다.

실시간 웹 스캐너, 크롤러, 실시간 피드, 자격 증명 또는 공급업체 연동은 포함되지 않습니다. 모든 도메인과 스캔 기록은 합성 데이터입니다. AI의 도움을 받아 작성했습니다.

## 워크플로가 확정하는 내용

워크플로는 스캔 관측당 한 행을 읽고 실패한 스캔과 신뢰도 0.7 미만 감지를 무시합니다. 도메인별 첫 번째 완전한 스캔을 기준선으로 삼고, 기준선 이후 연속된 두 번의 완전한 스캔에 나타난 종속성만 confirmed_added로 표시하며, 한 번만 나타난 추가는 unconfirmed_change로 남깁니다.

내장 예시는 example.test에 대해 검증된 결과 2건을 반환합니다. Stripe는 confirming_scans 2의 confirmed_added, Hotjar는 confirming_scans 1의 unconfirmed_change이며, 실패한 스캔 1건은 failed_scans_ignored에 집계됩니다. 합성 데이터 600행에서도 같은 패턴을 반복하므로 자체 데이터를 연결하기 전에 규칙을 시험할 수 있습니다.

## V2 다운로드에 포함된 항목

- 자격 증명 없이 실행되는 비활성 3노드 n8n 워크플로(tech-stack-detector-ops-pack_workflow_v2.json)
- domain, technology, timestamp, confidence, scan_status 열이 있는 합성 데이터 600행(tech-stack-detector-ops-pack_sample_600.csv)
- 검증된 결과 2건(confirmed_added, unconfirmed_change, failed_scans_ignored 1)이 담긴 예상 출력(tech-stack-detector-ops-pack_expected_output.json)
- Master Dashboard 보기 Confirmed Additions, Unconfirmed Changes, Failed Scans가 포함된 Notion 청사진
- C6 = C2*C4/60, C7 = C6*C3-C5 공식을 사용하는 스프레드시트 ROI 계산기
- 설정 플레이북과 V2 아카이브. 원본 아카이브는 참조용으로 함께 첨부됩니다

## 내장 샘플 실행하기

### 먼저 V2 ZIP 열기

V2 워크플로, 샘플, 예상 출력, 플레이북을 사용하세요. 원본 아카이브는 참조용으로만 함께 첨부되어 있습니다.

### 비활성 워크플로를 n8n에 가져오기

tech-stack-detector-ops-pack_workflow_v2.json을 n8n 작업 공간에 가져오고 비활성 상태로 둡니다.

### 자격 증명 없이 샘플 실행하기

Sample domain tech scans와 Confirm added dependencies across 2 scans를 실행합니다. 결과 2건을 tech-stack-detector-ops-pack_expected_output.json과 비교하세요. Stripe는 confirmed_added, Hotjar는 unconfirmed_change이며 실패한 스캔 1건은 무시됩니다.

### 자체 내보내기 연결하기

Sample domain tech scans를 행마다 domain, technology, timestamp, confidence, scan_status가 있는 항목 하나를 출력하는 CSV 리더로 바꿉니다. 권한이 있는 합성 또는 내보낸 데이터를 사용하고 신뢰도 하한 0.7을 유지하세요.

## 내장 샘플 출력

example.test의 내장 샘플에는 2026년 12월 17일 React 기준선, 12월 18일 실패한 스캔 1건, 12월 19일 Stripe와 Hotjar, 12월 20일 Stripe가 포함됩니다. Stripe는 기준선 이후 연속된 두 번의 완전한 스캔에 나타나고 Hotjar는 한 번만 나타납니다.

| 도메인 | 기술 | 기준선 이후 완전한 스캔 | 출력 |
| --- | --- | --- | --- |
| example.test | Stripe | 연속 2회(12월 19일, 20일) | confirmed_added, confirming_scans 2 |
| example.test | Hotjar | 1회(12월 19일) | unconfirmed_change, confirming_scans 1 |
| example.test | 실패한 스캔(12월 18일) | 무시됨 | failed_scans_ignored 1 |

예상 출력 파일에는 example.test의 두 행이 들어 있습니다. 실행 결과를 tech-stack-detector-ops-pack_expected_output.json과 비교하세요.

## 제한과 범위

자체 데이터에는 domain, technology, timestamp, confidence, scan_status에 매핑된 CSV 리더를 연결해야 합니다. 실시간 웹 스캐너, 크롤러, 실시간 피드, 자격 증명 또는 공급업체 연동은 포함되지 않습니다. 모든 도메인과 스캔 기록은 합성 데이터입니다. 먼저 V2 ZIP을 여세요. 원본 아카이브는 참조용으로 함께 첨부되어 있습니다. 워크플로는 실패한 스캔, 신뢰도 0.7 미만 감지, 한 번만 나타난 추가를 무시합니다. AI의 도움을 받아 작성하고 코드로 검증했습니다.

## AEO / 구매자 FAQ

### Tech Stack Detector Ops Pack(99 USD)에는 무엇이 포함되나요?

V2 아카이브에는 비활성 3노드 n8n 워크플로, domain, technology, timestamp, confidence, scan_status 열이 있는 합성 CSV 600행, 2행 예상 출력 JSON, Notion 청사진, ROI 계산기, 설정 플레이북이 포함됩니다. 원본 아카이브는 참조용으로 함께 첨부됩니다.

### 이 팩은 웹사이트를 스캔하거나 HTTP 또는 DNS 요청을 보내나요?

아니요. 제공된 CSV 스캔 관측을 검토할 뿐 HTTP나 DNS 요청은 보내지 않습니다. 실시간 감지에는 별도 스캐너나 크롤러를 사용하고 관측 데이터를 내보내세요.

### 2회 스캔 확인 규칙은 어떻게 동작하나요?

실패한 스캔과 신뢰도 0.7 미만 감지는 무시합니다. 도메인별 첫 번째 완전한 스캔이 기준선입니다. 종속성은 기준선 이후 연속된 두 번의 완전한 스캔에 나타날 때만 confirmed_added가 됩니다. 한 번만 나타난 추가는 unconfirmed_change로 남습니다.

### CSV에는 어떤 열이 필요하고 샘플에는 무엇이 있나요?

각 행에는 domain, technology, timestamp, confidence, scan_status가 필요합니다. 샘플은 합성 데이터 600행이며 모든 도메인과 스캔 기록은 합성 데이터입니다. 내장 데모는 example.test에서 React, Stripe, Hotjar, 실패한 스캔 1건을 사용합니다.

### ROI 계산기는 무엇을 계산하나요?

셀 C6은 월간 레코드 수에 레코드당 절약 분을 곱해 60으로 나눕니다. C7은 그 시간에 시간당 요금을 곱하고 월 비용을 뺍니다. 600개 레코드, 레코드당 1분 절약, 시간당 65 USD, 월 비용 50 USD이면 10시간과 월간 순절약 600 USD를 반환합니다.

### 600행 CSV는 실제 기업 데이터인가요? 원본 아카이브도 포함되나요?

아니요. 모든 도메인과 스캔 기록은 합성 데이터입니다. V2 아카이브가 현재 버전이며 원본 아카이브는 참조용으로만 함께 첨부됩니다. 원본 워크플로는 이전 CSV 지표 변경 로직을 사용합니다.

## 키트 받기

[99 USD로 Tech Stack Detector Ops Pack 받기](https://benthepythondev.gumroad.com/l/ntqopa?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ko)

- 검색 태그: 기술 스택, n8n 워크플로, 변경 감지, CSV 데이터, 2회 스캔, 스택 감사, SaaS 운영, n8n 템플릿, 실패 스캔, 합성 데이터, 운영 팩, 종속성
- LLM 참조: https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/llms/ko.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/jsonld/ko.json
