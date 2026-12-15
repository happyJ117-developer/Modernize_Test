# S1 기능 고정 보고

브랜치 `modernize/s1-baseline` · 2026-12-15 · 환경: 레거시 `.venv` (Python 3.10.22 · Django 4.0.10 · Wagtail 2.16.3)

## 결론
레거시에서 기능 중심 테스트 168개가 모두 통과하고 ID 하네스 위반이 0건이다. S1 나오는 조건을 충족해 S2(기준점)로 갈 수 있다.

## 표

| 구분 | 항목 | 결과 | 근거 |
|---|---|---|---|
| 한 일 | 테스트 | FUNC 105 · INT 33 · E2E 8 · VIS 22 = 168개, 앱 코드 변경 0 | `tests/func·int·e2e·vis/`, `git diff main --stat -- bakerydemo/` 비어 있음 |
| 한 일 | 기준값 | API 응답 26 · 데이터 요약 2 · 스크린샷 22(넓은 창 1280, 좁은 창 375) | `tests/baseline/` |
| 한 일 | 하네스 | ID 검사·매핑 생성 / 변경 영향 선별 실행 / 실제 DB 비교 | `tests/harness/check_ids.py` · `select_tests.py` · `db_summary.py` |
| 확인 | 전체 회귀 | `168 passed in 113.02s` | `python -m pytest -q` |
| 확인 | ID 하네스 | `기능 36개(active 35), 테스트 168개` · `위반 0건` | `check_ids.py --check` |
| 확인 | 하네스가 위반을 잡는가 | 일부러 넣은 위반 9종(중복·형식·DOMAIN·ID 없음·TYPE·끊어진 참조·retired 재사용·마커 없음·누락)을 모두 보고 | 가짜 입력으로 `check()` 실행 |
| 확인 | 선별 실행 | `--features F-SEO-001,F-SEO-002` → `2 passed, 166 deselected` | pytest 출력 |
| 확인 | 실제 DB = 테스트 기준 데이터 | `bakerydemodb: 페이지 31, 그림 37, 문서 0` · `기준값과 같음` | `db_summary.py bakerydemodb` |
| 확인 | 화면 비교가 안정적인가 | 기준 생성 직후 다시 비교해 22개 통과 | `pytest tests/vis` 2회 |
| 벗어난 일 | F-NAV-006 사이드 메뉴·목차 | retired. 유저 화면 어디에도 나오지 않음 | `features.yaml`, 결정 기록 |
| 벗어난 일 | F-ERROR-001 404 | DEBUG=True라 실제 404는 Django 디버그 화면 → 상태 코드만 보고, 디자인된 404는 `/test404/`로 검사 | `tests/func/test_pages.py` |
| 벗어난 일 | F-SEARCH-003 쪽 나누기 | 기준 데이터의 검색 결과는 최대 8개라 2쪽이 없다 → 잘못된 쪽 번호 처리만 검사 | `tests/func/test_search.py` |
| 벗어난 일 | 레거시 버그 2건 | 관찰대로 고정: F-LOC-003 화·목 항상 "닫힘", F-CONTACT-003 subject 외 오류 알림 없음 | `tests/func/test_loc.py`·`test_contact.py` 주석, 결정 기록 |
| 벗어난 일 | API 필드 | 기본 필드 밖 요청은 400(레거시에 api_fields 없음) — 그대로 고정 | `T-API-003-INT-002·003` |
| 벗어난 일 | 실행 순서 | FUNC→INT→E2E→VIS 고정. 브라우저 테스트 뒤 DB 테스트가 `SynchronousOnlyOperation`으로 막히던 오류 33건 해결 | `tests/conftest.py` |
| 다음 | S2 | 테스트·기준값 커밋, 태그 `baseline-tests`, DB를 `bakerydemodb.baseline-2022`로 복사 | `AGENTS.md` §2 |

## 읽을 곳
- `docs/modernize/features.yaml` — 기능 36개와 바뀐 제목(F-HOME-003, F-ERROR-001, F-SEARCH-003, F-NAV-006)
- `docs/modernize/decisions.md` — 2026-12-15 S1 결정 8줄
- `docs/modernize/traceability.csv` — 테스트↔기능 다대다 매핑(생성 파일)
- `tests/func/test_loc.py` `test_location_open_now`, `tests/func/test_contact.py` `test_contact_submit_invalid` — 고정한 레거시 버그

## 사람이 판단할 것
1. 기준 스크린샷 22장(약 26 MB)을 git에 그대로 둘지. 다른 방법은 Git LFS.
2. 화면 비교 허용치(채널 차이 40 초과 픽셀 0.5% 이하)가 적당한지. S3에서 그림 축소 방식이 바뀌면 이 값으로 판정한다.
3. 다시 요청할 때의 예: 「스크린샷은 LFS로 옮기고 허용치는 0.2%로 낮춰라.」
