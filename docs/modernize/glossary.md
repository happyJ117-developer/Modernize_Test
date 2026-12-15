# 용어 사전 (승인된 공통 용어)

ID에 쓰는 DOMAIN과 TYPE은 이 표에 있는 것만 쓴다. 새 값이 필요하면 사람에게 승인받고 **이 표에 먼저 더한다.** 규칙은 `AGENTS.md` §5에 있다.
승인: 2026-12-15, 사람(DOMAIN 13개·TYPE 5개 초안 승인)

## DOMAIN

| DOMAIN | 뜻 | 관련 코드 |
|---|---|---|
| `HOME` | 홈 화면 | `base/models.py` HomePage, `templates/base/home_page.html` |
| `NAV` | 모든 화면에 공통인 상단 메뉴·☰·빵부스러기·검색 상자·사이드 메뉴·푸터 | `base/templatetags/navigation_tags.py`, `templates/includes/`, `templates/tags/` |
| `BREAD` | 빵 목록(쪽 나누기)·상세 | `breads/` |
| `LOC` | 매장 목록·상세·영업시간 | `locations/` |
| `BLOG` | 블로그 목록·상세·태그 보관함 | `blog/` |
| `GALLERY` | 갤러리 | `base/models.py` GalleryPage, `base/templatetags/gallery_tags.py` |
| `PAGE` | 일반 페이지(About 등)와 본문 블록 | `base/models.py` StandardPage, `base/blocks.py`, `templates/blocks/` |
| `SEARCH` | 사이트 검색 | `search/` |
| `CONTACT` | 문의 폼과 감사 페이지 | `base/models.py` FormPage |
| `ERROR` | 404 등 오류 화면 | `templates/404.html` |
| `SEO` | `sitemap.xml`, favicon | `urls.py` |
| `API` | 외부 연동 API `/api/v2/` (pages·images·documents) | `api.py` |
| `DATA` | DB 데이터 보존 (페이지·그림 수 등) | fixtures, migrations |

## TYPE

| TYPE | 뜻 |
|---|---|
| `FUNC` | 유저 화면 기능 (HTTP 요청 → HTML 결과) |
| `INT` | 외부 연동 API, DB 데이터 |
| `E2E` | 브라우저에서만 보이는 동작 |
| `VIS` | 화면이 원본과 같은가 (스크린샷 비교) |
| `REG` | 전체 회귀 묶음 (S4) |

## 그 밖의 용어

| 용어 | 뜻 |
|---|---|
| 레거시 | `.venv` (Python 3.10.22 · Django 4.0.10 · Wagtail 2.16.3) |
| 목표 | `.venv-target` (Python 3.12.16 · Django 6 · Wagtail 8.1) |
| 기준값 | S1에서 레거시를 실제로 실행해 얻고, 이후 고치지 않는 기대값 |
| 기준 데이터 | `load_initial_data` 직후 DB |
