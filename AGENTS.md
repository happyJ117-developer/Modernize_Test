# AGENTS.md — bakerydemo 현대화

이 저장소에서 일하는 AI 에이전트(와 사람)를 위한 작업 규칙이다. 자원·현황·목표·순서·보고·테스트 표준·구조·제약이 모두 여기 있다.
Claude Code는 `CLAUDE.md`를 통해 이 파일을 읽는다. 규칙의 원본은 이 파일 하나다.

> **최우선 규칙 — 모호하거나 지시가 충돌하면 멈추고 사람에게 되묻는다.** (§8.1)

---

## 0. 자원과 실행 환경

| 항목 | 값 (2026-12-15 확인) |
|---|---|
| OS | Windows 11 Home 10.0.26300 |
| CPU / 메모리 / 디스크 | Intel i7-1260P (12코어 16스레드) / RAM 31.6 GB / C: 여유 약 285 GB |
| 셸 | PowerShell 5.1 (기본), Git Bash (보조). 경로에 공백·한글이 있다 → **경로는 항상 따옴표로 감싼다** |
| Git | 2.54 · 브랜치 `main` · 시작 태그 `legacy-start` |
| Node | v24.22.3 (브라우저 테스트 도구용) |
| 패키지 도구 | **uv 0.13.12** — PATH에 없다. 반드시 `..\setup\kituv.py`로 부른다(키트 전용 캐시·Python 경로·오프라인 묶음 사용) |
| Python | 키트가 받은 것만 쓴다: 레거시 3.10.22, 새 판 3.12.16 (`..\.tools\python\`). 시스템 `py`의 3.14·3.7·Anaconda는 쓰지 않는다 |
| 해상 기준일 | `exclude_newer = 2026-12-05` (`..\setup\kit.json`) — 이 날짜보다 새 패키지는 설치되지 않는다 |
| 현재 가상환경 | `.venv` (Python 3.10.22, **pip 없음** — 패키지 조회·설치는 uv로) |
| DB | 루트의 SQLite `bakerydemodb` (git이 무시) |
| 브라우저 자동화 | Playwright (테스트 코드로 저장소에 남긴다. 탐색용으로 Playwright MCP를 써도 되지만 그 결과는 근거가 되지 못한다) |

```powershell
# 패키지 조회 (bakerydemo 폴더에서)
py ..\setup\kituv.py pip list  -p .venv
py ..\setup\kituv.py pip check -p .venv
# 실행
.\.venv\Scripts\python.exe manage.py runserver      # http://127.0.0.1:8000/
.\.venv\Scripts\python.exe -m pytest                 # 테스트 도입 후
```

- 설정: `bakerydemo.settings.dev` (`manage.py` 기본값, `DEBUG=True`, 메일은 콘솔로 출력). `bakerydemo/settings/local.py`는 git이 무시한다.
- 초기 데이터: `manage.py load_initial_data` (`bakerydemo/base/fixtures/bakerydemo.json` + 그림 파일)
- `..\setup\`, `..\.tools\`는 키트 소유다. **읽기만 한다.**

## 1. 현황 · 문제 · 목표

### 1.1 이 사이트
Wagtail 공식 예제 빵집 사이트 **The Wagtail Bakery** (원본 bakerydemo `64a1021`, 2022-04-11).

| 누가 | 어디서 | 하는 일 |
|---|---|---|
| 유저 | 화면 `/` | 빵·매장·블로그·갤러리를 보고, 사이트를 검색하고, 문의 폼을 보낸다 |
| 외부 시스템 | 외부 연동 API `/api/v2/pages/` (`/images/`, `/documents/`) | 페이지와 그림 데이터를 JSON으로 읽는다 |

**범위 밖:** `/admin/`, `/django-admin/`, `/__debug__/`. 테스트하지도, 고치지도 않는다.

### 1.2 현재 상태 — 2022년에 멈춘 버전
판 번호는 셋업이 `..\setup\lock-2022.txt`(2022-04-11 원본의 설치 목록 38개)대로 만든 `.venv`의 것이다.

| 구성 | 지금 판 | 상태 |
|---|---|---|
| Python | 3.10.22 | 목표인 Wagtail 8.1이 지원하는 Python은 3.11부터 |
| Django | 4.0.10 | Wagtail 5.0부터 Django 4.0을 지원하지 않음 |
| Wagtail | 2.16.3 | Python 3.12를 지원하는 Wagtail은 5.2부터 |
| 화면 JS | jQuery 1.12.4 · bootstrap.js 3.3.7 · IE8용 html5shiv · respond | 지원이 끝난 JS. 모바일 메뉴(☰) 접기가 jQuery와 bootstrap.js에 기댐 |
| 아이콘 | FontAwesome 글꼴 (`wagtailfontawesome`) | 아이콘을 그림이 아니라 글꼴의 글자로 그림 |

「지원」은 Wagtail 공식 문서 「Upgrading Wagtail」의 지원 표를 따른다. 셋 중 **하나만 먼저 올릴 수 없다.**

### 1.3 겪는 문제

| 문제 | 왜 문제인가 | 이 사이트의 예 |
|---|---|---|
| 보안 | 공격 방법이 알려진 판을 쓰고 있어, 고쳐진 판으로 올리기 전에는 막을 수 없다 | 알려진 취약점 100건 넘게, 그 절반이 Pillow 몫(2026-12-05 기준) |
| 묶인 의존성 | 하나만 올리면 다른 것이 깨진다 | Wagtail 2.16이 Pillow를 10 아래로 묶고, Pillow 9.5에는 Python 3.12용 설치 파일이 없다 |
| 지원 끝난 프런트 | 고친 판이 더 나오지 않는 JS에 화면 동작이 기댄다 | ☰ 접기가 jQuery 1.12.4와 bootstrap.js 3.3.7에 기댄다 |
| 테스트 0개 | 올리다 깨져도 무엇이 깨졌는지 모른다 | 유저 화면도 API도 테스트로 지켜지지 않는다 |

### 1.4 목표와 완료 조건 — 넷이 모두 참이면 끝

| 완료 조건 | 무엇으로 확인하나 |
|---|---|
| Wagtail 8.1 · Django 6 · Python 3.12로 돈다 | 설치된 판 목록 (`kituv.py pip list -p .venv-target`, `python --version`) |
| 유저가 쓰는 기능이 그대로다 | 기능 중심 테스트 전부 통과 + 화면이 기준 스크린샷과 같다 |
| 외부 연동 API 응답과 DB 데이터가 그대로다 | 같은 테스트, 페이지와 이미지의 수 |
| 기준점과 올린 결과가 커밋되어 있다 | `git log` · `git status` |

## 2. 작업 단계 — 기능을 먼저 고정하고 한 번에 올린다

각 단계는 **들어가는 조건 → 할 일 → 나오는 조건**으로 진행한다. 나오는 조건을 실제 실행 출력으로 보이지 못하면 다음 단계로 가지 않는다.

| 단계 | 할 일 | 나오는 조건 |
|---|---|---|
| **S0 준비** | 기능 명세 체크리스트(`docs/modernize/features.yaml`)와 용어 사전 작성. 테스트 도구 선택·설치 계획을 사람에게 확인 | 기능 ID 목록을 사람이 승인 |
| **S1 기능 고정** | 지금 `.venv`에서, **앱 코드를 바꾸지 않고** §4 표준대로 테스트 작성. 기대값은 지금 사이트가 실제로 내는 결과. 기준 스크린샷(넓은·좁은 창)과 데이터 수 기록. 하네스(§5) 구축 | 레거시에서 전체 테스트 통과, 하네스 검사 통과, 모든 활성 기능 ID에 테스트 ≥1 |
| **S2 기준점** | 테스트·기준값 커밋, 태그 `baseline-tests`. DB를 `bakerydemodb.baseline-2022`로 복사 | `git status` 깨끗함, 복사본 존재·크기 일치 |
| **S3 한 번에 올리기** | 새 가상환경 `.venv-target`(Python 3.12.16 + Wagtail 8.1 + Django 6)에서 테스트가 모두 통과할 때까지 **앱 코드만** 고친다. 프런트 JS 걷어내고 같은 동작으로 다시 만든다. 영향 범위 테스트만 선별 실행(§5.3) | 선별 테스트 통과 |
| **S4 최종 회귀** | 전체 회귀 테스트, 화면 비교, 데이터 수 비교, 완료 조건 4개 확인 | §1.4 넷 모두 참, 결과 커밋 |

- S3에서 막히면(같은 실패를 3번 고쳐도 안 풀림) S2 기준점으로 돌아가 판을 나눠 올리는 안을 **사람에게 제안**한다. 예: LTS 계단 2.16 → 4.1 → 5.2 → 6.x → 7.x → 8.1
- **테스트와 기대값은 S3·S4에서 고치지 않는다.** 테스트가 틀렸다고 판단되면 근거와 함께 보고하고 사람의 결정을 기다린다.

## 3. 보고 체계와 문서 작성 체계

### 3.1 대화 보고 (매 단계 끝, 또는 사람이 물을 때)
아래 순서로, 짧게 쓴다.
1. **한 일**: 무엇을 했는지 (파일·커밋)
2. **근거**: 실행한 명령과 출력 요약 (통과/실패 수, 판 번호). 실행하지 않은 확인은 **"확인 안 함"**이라고 쓴다
3. **안 한 일 · 벗어난 일**: 계획과 달라진 점과 그 이유
4. **다음**: 다음 단계와 들어가는 조건
5. **질문**: 사람이 정해야 할 것 (없으면 생략)

### 3.2 문서 (`docs/modernize/`)
- 단계마다 보고서 하나: `docs/modernize/reports/S{n}-{요약}.md` (예: `S1-feature-baseline.md`). 위 3.1의 다섯 항목을 그대로 제목으로 쓴다.
- 결정은 `docs/modernize/decisions.md`에 한 줄씩 쌓는다: `날짜 · 결정 · 이유 · 누가(사람/에이전트)`. 지우지 않고 뒤집을 때는 새 줄을 쓴다.
- 문서는 한국어, 판 번호·경로·ID는 코드 서식(`` ` ``)으로 쓴다. 숫자는 출처(명령·문서)를 함께 쓴다.

## 4. 테스트 표준

### 4.1 원칙
1. **기능 중심**: 기능 명세 체크리스트의 기능 ID마다 테스트를 만든다.
2. **Given–When–Then**: 모든 테스트는 입력 데이터(Given) → 동작 실행(When) → 결과(Then) 순서로 쓰고, 세 부분을 주석이나 도우미 함수로 드러낸다.
3. **관측 가능한 결과만 검증**: HTTP 상태, 렌더링된 텍스트·링크·폼, JSON 필드와 값, 화면 픽셀, DB 레코드 수. 내부 함수 호출·템플릿 이름·클래스 구조는 검증하지 않는다(올리면 바뀌는 것이므로).
4. **판에 무관하게**: 같은 테스트 코드가 레거시(`.venv`)와 목표(`.venv-target`) 양쪽에서 그대로 돌아야 한다. Wagtail·Django 내부 API를 테스트에서 import하지 않는다.
5. **공통화**: 데이터 준비·환경 설정·검증 로직은 `tests/support/`와 `conftest.py`에 한 번만 구현하고 재사용한다.
6. **Parameterized**: 같은 기능의 사례는 `pytest.mark.parametrize` 한 함수로 쓴다. 사례 추가 = 입력·기대값 한 줄 추가. 각 사례의 `id=`는 테스트 ID다.

### 4.2 테스트 유형(TYPE)

| TYPE | 뜻 | 도구 | 위치 |
|---|---|---|---|
| `FUNC` | 유저 화면 기능 (HTTP 요청 → HTML 결과) | pytest + Django test client | `tests/func/` |
| `INT` | 외부 연동 API, DB 데이터 | pytest + test client(JSON) | `tests/int/` |
| `E2E` | 브라우저에서만 보이는 동작 (☰ 메뉴 등) | Playwright | `tests/e2e/` |
| `VIS` | 화면이 원본과 같은가 (스크린샷 비교) | Playwright | `tests/vis/` |
| `REG` | 전체 회귀 묶음 (S4) | 위 전부 | 마커로 묶음 |

`PERF`는 이번 범위가 아니다. 쓰려면 먼저 사람에게 묻는다.

### 4.3 테스트 하나의 모양 (예시)

```python
@pytest.mark.feature("F-BREAD-001")
@pytest.mark.parametrize("path, expected_title, expected_status", [
    pytest.param("/breads/", "Breads", 200, id="T-BREAD-001-FUNC-001"),
    pytest.param("/breads/?page=2", "Breads", 200, id="T-BREAD-001-FUNC-002"),
])
def test_bread_list_shows(site_client, path, expected_title, expected_status):
    # Given: 초기 데이터가 로드된 사이트 (fixture)
    # When
    res = site_client.get(path)
    # Then
    assert_page(res, status=expected_status, title=expected_title)
```

기대값은 레거시를 실제로 실행해 확인한 값만 쓴다. 위 숫자·문구는 모양 예시일 뿐이다.

## 5. ID 컨벤션과 하네스

### 5.1 ID 형식
- 기능 ID: `F-{DOMAIN}-{NNN}` (예: `F-BREAD-001`)
- 테스트 ID: `T-{DOMAIN}-{NNN}-{TYPE}-{NNN}` (예: `T-BREAD-001-FUNC-002`). 앞의 `{DOMAIN}-{NNN}`은 **주 대상 기능 ID**와 같다.
- 대문자 영문 + 3자리 숫자(`001`~`999`)만 쓴다.
- ID는 저장소 안에서 고유하다. 리팩터링·파일 이동·함수 이름 변경에도 **ID는 그대로**다. 삭제된 ID는 `status: retired`로 남기고 **다시 쓰지 않는다.**

### 5.2 용어 사전 (승인된 DOMAIN — `docs/modernize/glossary.md`가 원본)
새 DOMAIN이 필요하면 사람에게 승인받고 사전에 먼저 추가한다.

| DOMAIN | 뜻 | 관련 코드 |
|---|---|---|
| `HOME` | 홈 화면 | `base/models.py` HomePage, `templates/base/home_page.html` |
| `NAV` | 상단 메뉴·☰·빵부스러기·사이드 메뉴·푸터 | `base/templatetags/navigation_tags.py`, `templates/includes/`, `templates/tags/` |
| `BREAD` | 빵 목록(쪽 나누기)·상세 | `breads/` |
| `LOC` | 매장 목록·상세·영업시간 | `locations/` |
| `BLOG` | 블로그 목록·상세·태그 보관함 | `blog/` |
| `GALLERY` | 갤러리 | `base/models.py` GalleryPage, `base/templatetags/gallery_tags.py` |
| `PAGE` | 일반 페이지(About 등)·본문 블록 | `base/models.py` StandardPage, `base/blocks.py`, `templates/blocks/` |
| `SEARCH` | 사이트 검색 | `search/` |
| `CONTACT` | 문의 폼·감사 페이지 | `base/models.py` FormPage |
| `ERROR` | 404 등 오류 화면 | `templates/404.html` |
| `SEO` | `sitemap.xml`, favicon | `urls.py` |
| `API` | `/api/v2/` pages·images·documents | `api.py` |
| `DATA` | DB 데이터 보존 (페이지·이미지 수 등) | fixtures, migrations |

### 5.3 매핑과 의존성
- `docs/modernize/features.yaml` — 기능 명세 체크리스트이자 ID 대장(유일한 원본). 기능마다: `id`, `title`, `domain`, `status`(active/retired), `sources`(이 기능이 기대는 소스 경로 글롭), `urls`.
- 테스트는 `@pytest.mark.feature("F-…")`로 대상 기능을 적는다. 여러 기능을 검증하면 마커를 여러 개 단다.
- 다대다 매핑은 하네스가 `docs/modernize/traceability.csv`(`test_id, feature_id, file`)로 **생성**한다. 손으로 고치지 않는다.
- **선별 실행**: `git diff --name-only` → `sources`가 겹치는 기능 → 그 기능의 테스트만 실행. 판단이 안 되는 변경(설정·의존성·`base.html`·공통 정적 파일)은 전체를 돌린다.
- **전체 회귀**는 S1 끝, S2 커밋 전, S4에서만 돌린다.

### 5.4 하네스 (`tests/harness/`) — 자동 검증
아래 중 하나라도 걸리면 실패로 끝난다. 테스트 실행 전에 매번 돌린다.
- ID 형식 위반 (기능·테스트)
- ID 중복
- 테스트에 기능 마커가 없음 / 테스트 ID가 없는 사례
- 끊어진 참조 (없는 기능 ID나 retired 기능 ID를 가리킴)
- 누락 (테스트가 하나도 없는 active 기능)
- 재사용 (retired ID가 다시 나타남)
- 테스트 ID의 기능 부분이 주 대상 기능 ID와 다름

```powershell
python tests/harness/check_ids.py                  # 검사 + traceability.csv 생성
python tests/harness/select_tests.py --base main   # 변경 영향 테스트만 실행
python -m pytest                                   # 전체 회귀
```

## 6. 프로젝트 구조 (목표 모양)

새 파일은 아래 자리에만 만든다. 다른 자리가 필요하면 먼저 묻는다.

```text
bakerydemo/                     ← 저장소 루트
├─ AGENTS.md                    ← 이 문서 (규칙 원본)
├─ CLAUDE.md                    ← @AGENTS.md 를 불러오기만 한다
├─ manage.py, requirements/     ← 원본. requirements/는 S3에서 목표 판으로 갱신
├─ requirements/test.txt        ← (새) 테스트 도구. 앱 의존성과 섞지 않는다
├─ pytest.ini                   ← (새) DJANGO_SETTINGS_MODULE, 마커 등록
├─ bakerydemo/                  ← 앱 코드. S1에서는 손대지 않는다
│  ├─ base/ blog/ breads/ locations/ search/   (도메인 앱)
│  ├─ settings/ templates/ static/ api.py urls.py
├─ tests/                       ← (새)
│  ├─ conftest.py               ← 공통 fixture: 초기 데이터 DB, site_client, api_client, 브라우저
│  ├─ support/                  ← 공통 도우미: 데이터 빌더, assert_page·assert_json 등 검증
│  ├─ func/ int/ e2e/ vis/      ← TYPE별 테스트, 파일은 도메인별 (예: func/test_bread.py)
│  ├─ baseline/                 ← 기준값: screenshots/, data_counts.json (S1에서 생성, 이후 고정)
│  └─ harness/                  ← check_ids.py, select_tests.py
└─ docs/modernize/              ← (새)
   ├─ features.yaml  glossary.md  traceability.csv(생성)
   ├─ decisions.md
   └─ reports/S{n}-*.md
```

git이 무시하는 것: `.venv*/`, `bakerydemodb`, `bakerydemo/media/`(셋업이 만듦), 캐시.
DB 복사본 `bakerydemodb.baseline-2022`는 **지금 무시되지 않는다** → S2에서 복사하기 전에 `.gitignore`에 `bakerydemodb.*`를 더한다(DB를 커밋하지 않는다).

## 7. 커밋 규칙
- 단계마다 작게 커밋한다. 메시지는 한국어로 "무엇을 — 왜"를 쓰고, 관련 기능 ID가 있으면 적는다.
- `main`에 바로 하지 않고 작업 브랜치(예: `modernize/s1-baseline`)를 쓴다. 사람이 달리 정하면 따른다.
- push·태그 삭제·히스토리 고쳐 쓰기(rebase/amend/force)는 사람이 시킬 때만 한다.

## 8. 제약과 공통 기준

### 8.1 되묻기 — 반드시
다음 경우는 추측하지 말고 **멈추고 사람에게 질문한다.** 질문에는 무엇이 모호한지, 고를 수 있는 안과 추천을 함께 쓴다.
- 지시끼리, 또는 지시와 이 문서가 충돌할 때
- 레거시 동작이 버그처럼 보여 "그대로 고정할지" 판단이 필요할 때
- 테스트·기대값을 바꿔야 할 것 같을 때
- 범위(§1.1) 밖을 건드려야 할 것 같을 때
- 새 DOMAIN·TYPE·디렉터리·의존성이 필요할 때
- 완료 조건을 만족시키는 방법이 둘 이상이고 결과가 다를 때

### 8.2 하지 않는다
- 테스트·기대값을 통과시키려고 고치기 (S3 이후)
- S1에서 앱 코드 고치기
- `..\setup\`, `..\.tools\` 바꾸기 / `.venv`의 **앱 패키지** 판 바꾸기 (테스트 도구 추가는 S0에서 승인받은 뒤에만)
- DB 기준 복사본 덮어쓰기
- 현대화가 아닌 "개선" (기능 추가·삭제·디자인 변경)
- 시스템 Python·전역 pip로 설치하기

### 8.3 공통 기준
- 버전 지원 여부는 기억이 아니라 공식 문서(「Upgrading Wagtail」, 각 패키지 릴리스 노트)로 확인하고 출처를 남긴다.
- "됐다"고 말하기 전에 확인 명령을 실행하고 그 출력을 근거로 쓴다.
- 오래 걸리는 명령(서버, 브라우저)은 끝나면 내가 띄운 것만 끈다.
- 비밀값(`.env`, `local.py`)은 커밋하지 않는다.
