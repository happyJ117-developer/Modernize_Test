# 단계별 참조 문서 · MCP 추천 보고서

작성 2026-12-15 · 분석과 추천만 담았다. 적용 여부는 사람이 정한다.
대상: bakerydemo를 Wagtail 2.16.3 · Django 4.0.10 · Python 3.10.22에서 **Wagtail 8.1 · Django 6 · Python 3.12**로 옮기는 일 (`AGENTS.md` §1.4 완료 조건).

표기: ✅ = 공식 페이지를 직접 열어 확인함 · 🔎 = 검색 결과로만 확인함(적용 전에 한 번 더 열어 볼 것)

---

## 0. 먼저 판단할 것 — 공식 권고가 지금 계획과 다르다

| 공식 문서의 말 | 지금 계획(`AGENTS.md` §2) | 영향 |
|---|---|---|
| ✅ "We recommend upgrading **one feature release at a time**" — Wagtail Upgrading 문서 | S3에서 목표 판으로 **한 번에** 올린다. 막히면 LTS 계단으로 나눈다 | 한 번에 올리면 어느 판에서 깨졌는지 모르고, 여러 판의 마이그레이션이 한꺼번에 돌다 실패할 수 있다고 문서가 이유를 든다 |
| ✅ "carrying out upgrades to Django and Python as a **separate step** from upgrading Wagtail" — 같은 문서 | Python·Django·Wagtail을 새 가상환경에서 함께 올린다 | 원인 분리가 어려워진다 |
| ✅ Django 공식 업그레이드 안내: 판을 하나씩 올리고, 올리기 전에 경고(`-Wa`)를 먼저 없애라 | 경고 처리 단계가 없다 | S3 첫 작업으로 경고 목록을 뽑는 단계가 빠져 있다 |

**선택지**: (A) 계획 유지 — 한 번에 시도하고 막히면 나눈다 / (B) 공식 권고대로 처음부터 판 계단(예: 2.16→3.0→4.1→5.2→6.3→7.0→7.4→8.0→8.1, Django·Python은 별도 단계)으로 간다. 테스트·하네스는 판에 무관하게 만들었으므로 둘 다 지금 자산으로 가능하다.

### 함께 알아야 할 사실 (S3 위험 요소)
- ✅ Wagtail 8.1(2026-11-02)은 Python 3.10을 지원하지 않는다. 지원: Django 5.2·6.0·6.1, Python 3.11~3.15.
- ✅ **API v2 폐기 예정**: 8.1에서는 그대로지만 "From Wagtail 8.2, using the built-in v2 API will raise deprecation warnings, to be removed from Wagtail in version 9.0." → 외부 연동 API(`/api/v2/`)가 완료 조건이므로, 8.1에서는 문제없지만 다음 판부터 깨질 위험이 있다.
- ✅ 8.1 「모든 프로젝트에 영향」: **Sitemaps include pages from all locales** → 이 사이트는 언어 3개(en·de·ar)를 켜 두었으므로 `F-SEO-001`(sitemap) 결과가 달라질 수 있다.
- 🔎 Wagtail 3.0: 모듈 경로 변경(`wagtail.core` → `wagtail`), 자동 변환 명령 `wagtail updatemodulepaths` 제공.
- 🔎 Wagtail 6.0: ModelAdmin이 코어에서 빠짐(이 사이트 `base/wagtail_hooks.py`가 사용) → 별도 패키지 `wagtail-modeladmin` 또는 Snippets로 옮겨야 함. 관리 화면은 범위 밖이지만 **import가 실패하면 사이트 전체가 안 뜬다**.
- 🔎 `wagtailfontawesome`은 폐기된 패키지다(README: "should no longer be used"). 화면 `head.html`이 `{% fontawesome_css %}`를 쓴다 → 대체가 필요하다.
- ✅ 원본 저장소 `wagtail/bakerydemo`에 Wagtail 판마다 태그가 있다(v6.1 ~ v8.0 확인, 그보다 오래된 태그는 미확인). 각 판에서 원본이 무엇을 바꿨는지 비교 자료로 쓸 수 있다.

---

## 1. 체크리스트 설계 (기능 명세)

**참고**: [Wagtail Demo site 안내(2.16)](https://docs.wagtail.org/en/v2.16/getting_started/demo_site.html) 🔎 · [Wagtail 2.16 문서 전체](https://docs.wagtail.org/en/v2.16/) 🔎 · **Playwright MCP**(설치됨) · django-ai-boost MCP(보류)

- Wagtail 2.16 문서는 **지금 판의** 페이지 모델·라우팅(RoutablePage)·폼·검색 동작을 설명하므로 "유저가 보는 기능"의 범위를 빠짐없이 뽑는 기준이 된다. 최신 문서를 보면 없는 기능을 체크리스트에 넣게 된다.
- Playwright MCP는 접근성 트리로 화면을 읽어(메뉴·폼·링크 이름) 사람이 보는 기능을 실제 화면에서 확인하게 해 준다. 단, 탐색용이고 근거는 저장소의 테스트로 남긴다(`AGENTS.md` §0).
- 🔎 django-ai-boost는 모델·URL·설정을 읽기 전용으로 보여 주는 MCP지만 제3자 도구이고 앱 가상환경에 설치가 필요해 레거시 판 고정 규칙과 부딪힌다 → 지금은 코드 직접 읽기로 충분하다.

## 2. 테스트 구축 기준 설계

**참고**: ✅/🔎 [Django Testing tools](https://docs.djangoproject.com/en/4.0/topics/testing/tools/) · 🔎 [pytest-django Database access](https://pytest-django.readthedocs.io/en/stable/database.html) · 🔎 [Playwright Python — Pytest Plugin](https://playwright.dev/python/docs/test-runners) · [pytest parametrize](https://docs.pytest.org/en/stable/how-to/parametrize.html)

- Django 테스트 클라이언트 문서는 "요청 → 응답(상태·HTML·리디렉션·메일함)"만으로 검증하는 방법을 정의한다. 이것이 판에 무관한 관측 가능 검증(`AGENTS.md` §4.1)의 근거다.
- pytest-django 문서는 세션 단위 `django_db_setup` 재정의로 기준 데이터를 한 번만 싣는 방법을 공식으로 안내한다. 지금 `conftest.py`의 방식이 이 패턴이다.
- pytest parametrize 문서는 "사례 추가 = 데이터 한 줄 추가"(§4.1-6)와 사례 ID(`id=`) 부여의 공식 근거다.

## 3. 실제 테스트 구축

**참고**: 🔎 [Playwright Python Locators](https://playwright.dev/python/docs/locators) · [Playwright Python Assertions](https://playwright.dev/python/docs/test-assertions) · 🔎 [Wagtail Testing your Wagtail site](https://docs.wagtail.org/en/stable/advanced_topics/testing.html) · **Playwright MCP**

- Playwright Locators 문서는 role·label·text로 요소를 찾으라고 권한다. ☰ 메뉴처럼 JS를 바꿔도(S3) 같은 이름으로 찾혀야 하는 E2E 테스트의 기준이다.
- Wagtail Testing 문서의 `WagtailPageTestCase`(`assertPageIsRenderable` 등)는 페이지가 렌더링되는지를 판마다 공식 API로 보는 방법이다. 다만 `wagtail.tests.utils` → `wagtail.test.utils`로 경로가 바뀌어 판에 무관한 규칙(§4.1-4)과 맞지 않으므로 **참고만** 하고 쓰지 않는 것을 추천한다.
- Playwright MCP는 테스트를 쓰기 전에 실제 화면의 접근성 이름을 확인하는 데 쓴다(예: 메뉴 링크의 role이 `menuitem`인 것을 미리 알 수 있었다).

## 4. 체크리스트 기반 기능-코드-테스트 매핑

**참고**: [Wagtail 2.16 Page models](https://docs.wagtail.org/en/v2.16/topics/pages.html) · [Django URL dispatcher](https://docs.djangoproject.com/en/4.0/topics/http/urls/) · ✅ 원본 저장소 [wagtail/bakerydemo 태그](https://github.com/wagtail/bakerydemo/tags) (gh CLI로 충분, MCP 불필요)

- 기능(URL)이 어느 코드로 가는지는 Django URL 해석 순서와 Wagtail 페이지 서빙 규칙으로 정해진다. `features.yaml`의 `sources`를 채우는 근거다.
- 원본 저장소의 판별 태그 사이 차이(`gh api`로 비교)는 "이 기능의 코드가 어느 판에서 바뀌었나"를 알려 주므로, S3에서 매핑이 바뀔 곳을 미리 표시하는 자료가 된다.

## 5. 하네스 구축

**참고**: [pytest Writing plugins / hooks](https://docs.pytest.org/en/stable/how-to/writing_plugins.html) · ✅ [Wagtail Upgrading](https://docs.wagtail.org/en/stable/releases/upgrading.html) 호환표 · 🔎 [pip-audit (PyPA)](https://pypi.org/project/pip-audit/)

- pytest 훅 문서(`pytest_collection_modifyitems` 등)는 ID 검사·선별 실행을 테스트 도구 안에 공식 방식으로 넣는 근거다(지금 하네스가 이 방식).
- Wagtail 호환표는 하네스가 "설치된 판 목록"(완료 조건 1)을 검사할 때 기대값의 출처다.
- pip-audit는 PyPA의 취약점 검사 도구로, "보안 문제가 줄었다"를 숫자로 보이는 검사를 하네스에 더할 수 있다. 🔎 비슷한 MCP(pyvulscan 등)는 제3자라 CLI를 추천한다.

## 6. 안전한 이관을 위한 단계별 수정 워크플로우 (S2~S4)

**참고 (반드시)**: ✅ [Upgrading Wagtail](https://docs.wagtail.org/en/stable/releases/upgrading.html) · ✅ [Wagtail 8.1 release notes](https://docs.wagtail.org/en/v8.1/releases/8.1.html) · [Wagtail 릴리스 노트 목록](https://docs.wagtail.org/en/stable/releases/index.html) — 특히 🔎 [3.0](https://docs.wagtail.org/en/stable/releases/3.0.html)(모듈 경로) · 🔎 [6.0](https://docs.wagtail.org/en/stable/releases/6.0.html)(ModelAdmin 제거) · ✅ [How to upgrade Django](https://docs.djangoproject.com/en/6.0/howto/upgrade-version/) · 🔎 [Django 6.0 release notes](https://docs.djangoproject.com/en/6.0/releases/6.0/) · [Django deprecation timeline](https://docs.djangoproject.com/en/dev/internals/deprecation/)
**도구**: 🔎 `wagtail updatemodulepaths` · 🔎 [django-upgrade](https://pypi.org/project/django-upgrade/) · 🔎 [wagtail-modeladmin 이전 안내](https://wagtail-modeladmin.readthedocs.io/en/stable/migrating.html) · 🔎 Context7 MCP(선택)

- Upgrading 문서와 각 판의 「Upgrade considerations」 절은 판마다 깨지는 지점을 공식으로 나열한다. 위 0절의 권고(한 판씩, Django·Python 분리, DB 백업)도 여기서 나왔다. S3의 수정 순서는 이 목록을 따라야 근거가 선다.
- Django 업그레이드 안내는 `python -Wa`로 폐기 경고를 먼저 드러내고 없애라고 한다. 판을 올리기 전 작업 목록을 만드는 가장 싼 방법이다.
- `updatemodulepaths`와 django-upgrade는 import 경로·옛 API를 기계적으로 고치는 공식/준공식 도구라 손 수정 실수를 줄인다. 🔎 Context7 MCP는 판별 문서를 대화에 불러오지만 커뮤니티 문서가 섞여 정확도 경고가 있으므로 **공식 문서가 우선**이다.

## 7. 코드 리뷰 설계

**참고**: ✅ [Wagtail 8.1 release notes](https://docs.wagtail.org/en/v8.1/releases/8.1.html) 「Upgrade considerations」 · [Django deprecation timeline](https://docs.djangoproject.com/en/dev/internals/deprecation/) · [Wagtail API v3 문서](https://docs.wagtail.org/en/latest/advanced_topics/api/v3/index.html) 🔎 · [Django security](https://docs.djangoproject.com/en/6.0/topics/security/) · Claude Code `code-review`(내장)

- 리뷰 기준은 "목표 판에서 폐기 경고가 남았는가"다. Django 폐기 일정표와 Wagtail 릴리스 노트가 그 판정 기준이다. 남은 경고는 다음 판(Wagtail 8.2·9.0)에서 깨질 곳이다.
- API v3 문서는 v2 폐기 일정(8.2 경고, 9.0 제거)과 옮기는 길을 담고 있어, 외부 연동 API를 지키는 리뷰 항목(지금은 그대로, 다음에 옮길 계획 기록)의 근거다.
- 내장 `code-review`는 변경분의 버그를 찾는다. 기준점 태그(`baseline-tests`)부터의 차이로 돌리고, 위 공식 문서를 판정 기준으로 준다.

---

## 8. MCP 요약

| MCP | 상태 | 쓸 단계 | 추천 | 이유 |
|---|---|---|---|---|
| Playwright MCP (`@playwright/mcp`) | **이미 연결됨** | 1·3·7 | 사용 | 화면을 접근성 트리로 읽어 기능 탐색·화면 확인. 공식(Microsoft). 결과는 근거가 아니라 탐색용 |
| Context7 (`@upstash/context7-mcp`) | 미설치 🔎 | 6 | 선택 | 판별 라이브러리 문서를 불러옴. 공식 문서 직접 읽기로 대신할 수 있고 정확도 경고가 있음 |
| django-ai-boost | 미설치 🔎 | 1·4 | 보류 | 읽기 전용 프로젝트 조회. 제3자, 앱 가상환경에 설치 필요 → 판 고정 규칙과 충돌 |
| 취약점 MCP (pyvulscan 등) | 미설치 🔎 | 5 | 비추천 | 제3자. PyPA `pip-audit` CLI로 같은 일을 한다 |
| GitHub MCP | 미설치 | 4·6 | 불필요 | `gh` CLI로 원본 저장소 태그 비교가 된다 |

## 9. 사람이 판단할 것
1. **0절**: 한 번에 올리기(지금 계획)와 판을 하나씩 올리기(공식 권고) 중 무엇으로 갈지.
2. 이 보고서를 `AGENTS.md`의 단계별 참조 항목으로 옮길지, 옮긴다면 Context7 MCP를 설치할지.
3. 다시 요청할 때의 예: 「0절은 B안으로 하고, MCP는 Playwright만 쓰는 것으로 AGENTS.md에 매핑하라.」
