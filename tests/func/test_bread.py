"""BREAD — 빵 목록·상세."""
import pytest

from tests.support import html

BREADS_NEWEST_FIRST = ["Bolani", "Black bread", "Bhakri", "Bazin", "Bammy", "Baguette", "Bagel",
                       "Arepa", "Appam", "Anpan", "Anadama"]


@pytest.mark.feature("F-BREAD-001")
@pytest.mark.parametrize("path", [
    pytest.param("/breads/", id="T-BREAD-001-FUNC-001"),
    pytest.param("/breads/?page=2", id="T-BREAD-001-FUNC-002"),   # 없는 쪽 → 마지막 쪽(1쪽)
    pytest.param("/breads/?page=x", id="T-BREAD-001-FUNC-003"),   # 숫자 아님 → 1쪽
    pytest.param("/breads/?page=0", id="T-BREAD-001-FUNC-004"),
])
def test_bread_list(site_client, path):
    res = site_client.get(path)
    html.assert_page(res, page_title="Wagtail demo bakery Breads", h1="Breads")
    main = html.main(res)
    assert html.headings(main)[1:] == BREADS_NEWEST_FIRST
    assert "1 (current)" in html.text(main.find("nav", attrs={"aria-label": "Pagination"}))


@pytest.mark.feature("F-BREAD-001")
@pytest.mark.parametrize("name, origin, kind", [
    pytest.param("Bolani", "Afghanistan", "Flatbread", id="T-BREAD-001-FUNC-005"),
    pytest.param("Appam", "India (Kerala) Sri Lanka", "Varies widely", id="T-BREAD-001-FUNC-006"),
    pytest.param("Anadama", "United States (New England)", "Yeast bread", id="T-BREAD-001-FUNC-007"),
])
def test_bread_list_item_meta(site_client, name, origin, kind):
    res = site_client.get("/breads/")
    assert f"{name} Origin {origin} Type {kind}" in html.text(html.main(res))


@pytest.mark.feature("F-BREAD-001")
@pytest.mark.parametrize("expected_hrefs", [
    pytest.param(["/breads/bolani/", "/breads/black-bread/", "/breads/bhakri/", "/breads/bazin/", "/breads/bammy/",
                  "/breads/baguette-french-stick-french-bread/", "/breads/bagel/", "/breads/arepa/",
                  "/breads/appam-hoppers/", "/breads/anpan/", "/breads/anadama-bread/"], id="T-BREAD-001-FUNC-008"),
])
def test_bread_list_links(site_client, expected_hrefs):
    res = site_client.get("/breads/")
    assert html.hrefs(html.main(res), "/breads/") == expected_hrefs


@pytest.mark.feature("F-BREAD-002")
@pytest.mark.parametrize("path, name, origin, kind, intro", [
    pytest.param("/breads/anadama-bread/", "Anadama", "United States (New England)", "Yeast bread",
                 "it existed before 1850 in Rockport, Massachusetts", id="T-BREAD-002-FUNC-001"),
    pytest.param("/breads/anpan/", "Anpan", "Japan", "Sweet bun", None, id="T-BREAD-002-FUNC-002"),
    pytest.param("/breads/black-bread/", "Black bread", "Scandinavia", "Rye bread", None, id="T-BREAD-002-FUNC-003"),
    pytest.param("/breads/baguette-french-stick-french-bread/", "Baguette", "France", "Yeast bread", None,
                 id="T-BREAD-002-FUNC-004"),
])
def test_bread_detail(site_client, path, name, origin, kind, intro):
    res = site_client.get(path)
    html.assert_page(res, page_title=f"Wagtail demo bakery {name}", h1=name)
    body = html.text(html.main(res))
    assert f"Origin {origin}" in body
    assert f"Type {kind}" in body
    if intro:
        assert intro in body
    assert len(html.main(res).find_all("img")) == 2
