"""VIS — 화면이 원본(레거시)과 같은가. 넓은 창 1280×800, 좁은 창 375×667.

매장 상세는 「지금 영업 중」이 시각에 따라 바뀌고 지도가 외부 스크립트라 비교하지 않는다(FUNC에서 검사).
"""
import pytest

from tests.support.visual import assert_same_screen, take

WIDE, NARROW = (1280, 800), (375, 667)


def _cases():
    screens = [
        ("F-HOME-001", "HOME-001", "/"),
        ("F-BREAD-001", "BREAD-001", "/breads/"),
        ("F-BREAD-002", "BREAD-002", "/breads/anadama-bread/"),
        ("F-LOC-001", "LOC-001", "/locations/"),
        ("F-BLOG-001", "BLOG-001", "/blog/"),
        ("F-BLOG-002", "BLOG-002", "/blog/wild-yeast/"),
        ("F-GALLERY-001", "GALLERY-001", "/gallery/"),
        ("F-PAGE-001", "PAGE-001", "/about/"),
        ("F-CONTACT-001", "CONTACT-001", "/contact-us/"),
        ("F-SEARCH-001", "SEARCH-001", "/search/?q=bread"),
        ("F-ERROR-001", "ERROR-001", "/test404/"),
    ]
    for feature, key, path in screens:
        for n, (label, size) in enumerate([("wide", WIDE), ("narrow", NARROW)], start=1):
            test_id = f"T-{key}-VIS-{n:03d}"
            yield pytest.param(path, size, test_id, id=test_id, marks=pytest.mark.feature(feature))


@pytest.mark.parametrize("path, size, test_id", list(_cases()))
def test_screen_matches_original(page, live_site, update_baseline, path, size, test_id):
    # Given: 기준 데이터로 띄운 사이트 / When: 화면을 찍는다
    png = take(page, live_site + path, *size)
    # Then: 기준 스크린샷과 같다
    assert_same_screen(test_id, png, update_baseline)
