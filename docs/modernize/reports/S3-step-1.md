# S3 step-1 보고 — Wagtail 2.16 → 4.1 LTS, Django 4.0 → 4.1

## 결론
`.venv-step1`(Wagtail 4.1.9 · Django 4.1.13 · Python 3.10.22)에서 전체 회귀 168개 통과, DB 비교 같음. step-2로 갈 수 있다.

## 표

| 구분 | 항목 | 결과 | 근거 |
|---|---|---|---|
| 한 일 | 판 | Wagtail `4.1.9`, Django `4.1.13`, Pillow `10.4.0`, wagtailfontawesome `1.2.1`, setuptools `81.0.0`(레거시와 같게, wagtailfontawesome이 `pkg_resources`를 씀) | `requirements/base.txt`, uv 설치 출력 |
| 한 일 | 3.0 모듈 경로 | `wagtail updatemodulepaths` — 18개 파일 | 명령 출력 `18 files updated` |
| 한 일 | 3.0 패널·StreamField·설정 | 옛 패널 → `FieldPanel`, `use_json_field=True` 7곳, `BASE_URL` → `WAGTAILADMIN_BASE_URL` | `bakerydemo/*/models.py`, `settings/dev.py`·`production.py` |
| 한 일 | 마이그레이션 | base 0007, blog 0004, breads 0004, locations 0005 | `makemigrations` |
| 확인 | 사이트 검사 | `System check identified no issues` | `manage.py check` |
| 확인 | 실제 DB 이관 | `bakerydemodb.step-1: 페이지 31, 그림 37, 문서 0` · `기준값과 같음` | `migrate` + `rebuild_references_index` 후 `db_summary.py` |
| 확인 | 전체 회귀 | `168 passed in 106.21s` | `pytest -q` |
| 확인 | ID 하네스 | `위반 0건` | `check_ids.py --check` |
| 벗어난 일 | 기대값 변경 5건 | F-SEARCH-001 사이트 검색 결과 · F-API-003 페이지 API 검색: 레거시 검색 버그로 나오던 Bagel을 뺌 | `decisions.md`, 사람 승인(A안) |
| 확인 안 함 | 폐기 경고 정리 | 레거시에서 `-Wa`로 본 경고는 `USE_L10N`(Django 5.0에서 제거)과 `pkg_resources` 둘. step-1에서는 손대지 않음 | 경고 수집 출력 |
| 다음 | step-2 | Wagtail 5.2 LTS · Django 4.2 | `AGENTS.md` §2.1 |

## 읽을 곳
- `docs/modernize/decisions.md` 마지막 줄 — 검색 기대값 변경 근거
- `tests/func/test_search.py` `T-SEARCH-001-FUNC-001`·`005`

## 사람이 판단할 것
1. 이 계단부터 `baseline-tests` 태그의 테스트 5건은 레거시에서 실패한다(의도한 차이).
2. step-2 전에 `USE_L10N`·`wagtailfontawesome` 경고를 먼저 없앨지(추천: step-2에서 함께 처리).
3. 다시 요청할 때의 예: 「step-2 전에 경고부터 없애라.」
