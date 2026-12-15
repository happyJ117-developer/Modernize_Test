"""NAV — 모든 화면에 공통인 상단 메뉴, 빵부스러기, 푸터, 검색 상자."""
import pytest

from tests.support import html

TOP_MENU = [("Breads", "/breads/"), ("Locations", "/locations/"), ("Blog", "/blog/"),
            ("Gallery", "/gallery/"), ("Contact Us", "/contact-us/"), ("About", "/about/")]


@pytest.mark.feature("F-NAV-001")
@pytest.mark.parametrize("path", [
    pytest.param("/", id="T-NAV-001-FUNC-001"),
    pytest.param("/breads/", id="T-NAV-001-FUNC-002"),
    pytest.param("/blog/wild-yeast/", id="T-NAV-001-FUNC-003"),
    pytest.param("/search/?q=bread", id="T-NAV-001-FUNC-004"),
])
def test_top_menu_same_on_every_page(site_client, path):
    res = site_client.get(path)
    menu = html.nav(res, "Primary site navigation")
    assert menu is not None
    assert html.links(menu) == TOP_MENU


@pytest.mark.feature("F-NAV-001")
@pytest.mark.parametrize("path", [pytest.param("/about/", id="T-NAV-001-FUNC-005")])
def test_logo_links_home(site_client, path):
    res = site_client.get(path)
    assert ("The Wagtail Bakery", "/") in html.links(html.soup(res).find(attrs={"role": "banner"}))


@pytest.mark.feature("F-NAV-003")
@pytest.mark.parametrize("path, expected", [
    pytest.param("/", None, id="T-NAV-003-FUNC-001"),
    pytest.param("/breads/", [("Home", "/"), ("Breads", None)], id="T-NAV-003-FUNC-002"),
    pytest.param("/breads/anadama-bread/", [("Home", "/"), ("Breads", "/breads/"), ("Anadama", None)],
                 id="T-NAV-003-FUNC-003"),
    pytest.param("/locations/new-york/", [("Home", "/"), ("Locations", "/locations/"), ("Hof", None)],
                 id="T-NAV-003-FUNC-004"),
    pytest.param("/blog/wild-yeast/", [("Home", "/"), ("Blog", "/blog/"), ("Tracking Wild Yeast", None)],
                 id="T-NAV-003-FUNC-005"),
    pytest.param("/contact-us/", [("Home", "/"), ("Contact Us", None)], id="T-NAV-003-FUNC-006"),
])
def test_breadcrumb(site_client, path, expected):
    res = site_client.get(path)
    assert html.breadcrumb(res) == expected


@pytest.mark.feature("F-NAV-004")
@pytest.mark.parametrize("path, fragment", [
    pytest.param("/", "All rights reserved.", id="T-NAV-004-FUNC-001"),
    pytest.param("/", "\"If you read a lot you're well read / If you eat a lot you're well bread.\"", id="T-NAV-004-FUNC-002"),
    pytest.param("/breads/", "Copyright The Wagtail Bakery", id="T-NAV-004-FUNC-003"),
])
def test_footer_text(site_client, path, fragment):
    res = site_client.get(path)
    assert fragment in html.text(html.soup(res).find("footer"))


@pytest.mark.feature("F-NAV-004")
@pytest.mark.parametrize("expected_hrefs", [
    pytest.param(["https://github.com/wagtail/wagtail", "https://twitter.com/wagtailcms", "https://wagtail.org/"],
                 id="T-NAV-004-FUNC-004"),
])
def test_footer_links(site_client, expected_hrefs):
    res = site_client.get("/")
    assert html.hrefs(html.soup(res).find("footer")) == expected_hrefs


@pytest.mark.feature("F-NAV-005")
@pytest.mark.parametrize("path", [
    pytest.param("/", id="T-NAV-005-FUNC-001"),
    pytest.param("/blog/", id="T-NAV-005-FUNC-002"),
])
def test_header_search_box(site_client, path):
    res = site_client.get(path)
    form = html.soup(res).find("form", attrs={"role": "search"})
    assert form is not None
    assert form.get("action") == "/search"
    assert (form.get("method") or "get").lower() == "get"
    box = form.find("input", attrs={"name": "q"})
    assert box is not None and box.get("placeholder") == "Search the site"


@pytest.mark.feature("F-NAV-005")
@pytest.mark.feature("F-SEARCH-001")
@pytest.mark.parametrize("path, location", [
    pytest.param("/search?q=bread", "/search/?q=bread", id="T-NAV-005-FUNC-003"),
])
def test_search_box_target_redirects(site_client, path, location):
    # 검색 상자는 /search 로 보내고, 사이트는 /search/ 로 되돌린다
    html.assert_redirect(site_client.get(path), location, 301)
