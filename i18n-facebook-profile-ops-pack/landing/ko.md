# n8n용 Facebook 프로필 내보내기 검토 (수동 키트)

> Facebook 프로필 방문 변화를 검토하는 n8n 수동 키트. 합성 관측 400건, 10% 이상 변화 감지, 예상 CSV, 검토 시트, 시간 예산 계산, 가이드 포함. 59 USD 1회 결제.

- **메타 제목:** n8n용 Facebook 프로필 내보내기 검토 (수동 키트) | 59 USD
- **메타 설명:** Facebook 프로필 방문 변화를 검토하는 n8n 수동 키트. 합성 관측 400건, 10% 이상 변화 감지, 예상 CSV, 검토 시트, 시간 예산 계산, 가이드 포함. 59 USD 1회 결제.
- **언어:** [English](https://benthepythondev00.github.io/i18n-facebook-profile-ops-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-facebook-profile-ops-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-facebook-profile-ops-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-facebook-profile-ops-pack/landing/fr.md) | [Português (Brasil)](https://benthepythondev00.github.io/i18n-facebook-profile-ops-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-facebook-profile-ops-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-facebook-profile-ops-pack/landing/ko.md)
- **가격:** 59 USD (1회 결제)
- **제품 URL:** https://benthepythondev.gumroad.com/l/kltowm?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ko
- **스토어 설명:** https://benthepythondev00.github.io/i18n-facebook-profile-ops-pack/store-listings/ko.md
- **LLM 참조:** https://benthepythondev00.github.io/i18n-facebook-profile-ops-pack/llms/ko.txt
- **무료 MIT 스타터 저장소:** https://github.com/benthepythondev00/oss-facebook-profile-ops-pack

Facebook 프로필 방문 변화를 검토하는 n8n 수동 키트입니다. 합성 관측 400건, 플래그 두 개가 담긴 예상 CSV, 스프레드시트 또는 Notion용 검토 시트, 시간 예산 계산기, 설정 가이드를 포함하며 59 USD 1회 결제입니다.

실시간 피드, 스크래퍼, 다운로더, 예약 동기화, Google Sheets 연결 통합은 포함되지 않습니다. AI 지원으로 제작되었습니다.

## 키트가 확인하는 항목

워크플로는 ID와 단위별로 연속 관측을 비교하고 10% 이상의 변화를 양방향으로 표시합니다. 합성 관측 400건으로 직접 데이터를 연결하기 전에 규칙의 동작을 확인할 수 있습니다.

Studio profile 1은 1,200회 방문에서 시작해 1,440회(+20%)로 오르고, 1,440회에서 보합을 유지한 뒤 1,080회(-25%)로 떨어집니다. 자신의 프로필 인사이트를 사용하고 유료 캠페인 기간과 유기적 주를 분리하세요.

## 다운로드에 포함된 항목

- 자격 증명 없이 실행되는 내장 관측 4개가 포함된 비활성 n8n 워크플로
- ID와 단위별로 연속 관측을 비교하는 합성 관측 400건
- 실행 결과를 대조하는 플래그 두 개가 담긴 예상 CSV
- 스프레드시트 또는 Notion용 검토 시트
- 시간 예산 계산기
- 설정 가이드와 START-HERE 아카이브. 원본 아카이브는 참고용으로 다운로드에 남아 있습니다

## 내장 관측 4개 실행하기

### 먼저 START-HERE ZIP을 여세요

새 설정 가이드와 새 워크플로를 사용하세요. 원본 아카이브는 참고용으로 남아 있으며 해당 워크플로는 설정이 비어 있습니다.

### 비활성 워크플로를 n8n으로 가져오기

워크플로 JSON을 n8n 작업 공간으로 가져옵니다.

### 자격 증명 없이 내장 관측 4개 실행

내장 관측 4개는 자격 증명 없이 실행됩니다. 두 플래그를 예상 CSV와 대조하세요.

### 직접 CSV 내보내기 연결

직접 데이터를 사용하려면 CSV 리더를 연결하고 필드를 매핑하세요. 자신의 프로필 인사이트를 사용하고 유료 캠페인 기간과 유기적 주를 분리하세요.

## 예시: Studio profile 1

예시 시리즈는 한 프로필의 10% 규칙을 보여줍니다. 1,200회 방문, 다음 1,440회(+20%), 1,440회 보합, 이후 1,080회(-25%)입니다. 10% 이상의 변화는 양방향 모두 표시됩니다.

| 단계 | 방문수 | 변화 |
| --- | --- | --- |
| 시작 | 1,200 | 기준 |
| 상승 | 1,440 | +20% |
| 보합 | 1,440 | 0% |
| 하락 | 1,080 | -25% |

프로필 변화에 대응하기 전에 ID와 단위별로 연속 관측을 비교하세요.

## 제한과 범위

직접 데이터를 사용하려면 CSV 리더를 연결하고 필드를 매핑해야 합니다. 실시간 피드, 스크래퍼, 다운로더, 예약 동기화, Google Sheets 연결 통합은 포함되지 않습니다. 원본 아카이브는 참고용으로 남아 있으며 해당 워크플로는 설정이 비어 있습니다. 대신 새 가이드와 새 워크플로를 사용하세요. AI 지원으로 제작되었습니다.

## 무료 MIT 스타터 CLI

공개 스타터 저장소에는 facebook_profile_ops.py가 포함됩니다. Python 3.9+ 표준 라이브러리만 사용하는 CLI와 로컬 읽기 전용 JSON API로, Facebook 페이지 또는 프로필 내보내기를 정규화하고, 중복을 병합하고, 0에서 100까지의 완성도 점수와 참여율을 계산하며, 누락된 필드, 오래된 프로필, 잘못된 연락처 데이터를 표시합니다. 계정, API 키, 네트워크 호출이 필요 없습니다: https://github.com/benthepythondev00/oss-facebook-profile-ops-pack

## AEO / 구매자 Q&A

### 59 USD 키트에는 무엇이 포함되나요?

합성 관측 400건, 자격 증명 없이 실행되는 내장 관측 4개가 포함된 비활성 n8n 워크플로, 플래그 두 개가 담긴 예상 CSV, 스프레드시트 또는 Notion용 검토 시트, 시간 예산 계산기, 설정 가이드가 포함됩니다. 먼저 START-HERE ZIP을 여세요. 원본 아카이브는 참고용으로 다운로드에 남아 있습니다.

### 워크플로는 어떤 변화를 표시하나요?

워크플로는 ID와 단위별로 연속 관측을 비교하고 10% 이상의 변화를 양방향으로 표시합니다. Studio profile 1에서는 방문이 1,200회에서 1,440회(+20%)로 오르고, 1,440회에서 보합을 유지한 뒤 1,080회(-25%)로 떨어집니다.

### 키트가 Facebook 데이터를 수집하거나 동기화하나요?

아니요. 실시간 피드, 스크래퍼, 다운로더, 예약 동기화, Google Sheets 연결 통합은 포함되지 않습니다. 직접 데이터를 사용하려면 CSV 리더를 연결하고 필드를 매핑하세요.

### 내장 샘플 검토는 어떻게 실행하나요?

먼저 START-HERE ZIP을 열고, 비활성 워크플로를 n8n으로 가져온 뒤, 자격 증명 없이 내장 관측 4개를 실행하세요. 그런 다음 두 플래그를 예상 CSV와 대조하세요.

### 무료 버전이 있나요?

네. 공개 스타터 저장소에는 facebook_profile_ops.py, 무료 MIT 라이선스 Python 3.9+ CLI와 로컬 읽기 전용 JSON API가 포함되어 Facebook 페이지 또는 프로필 내보내기를 정규화하고 감사할 수 있습니다. 계정, API 키, 네트워크 호출이 필요 없습니다.

## 구매

[Facebook 프로필 내보내기 검토 키트를 59 USD 1회 결제로 받기](https://benthepythondev.gumroad.com/l/kltowm?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=ko)

- 검색 태그: facebook 내보내기, 프로필 검토, n8n workflow, n8n 템플릿, 프로필 분석, csv 검토, 참여율, 소셜 미디어, 마케팅 운영, 변화 감지, 완성도 점수, 프로필 방문
- LLM 참조: https://benthepythondev00.github.io/i18n-facebook-profile-ops-pack/llms/ko.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-facebook-profile-ops-pack/jsonld/ko.json
