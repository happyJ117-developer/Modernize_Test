"""SEARCH — 사이트 검색."""
import pytest

from tests.support import html


def result_titles(res):
    return [h for h in html.headings(html.main(res)) if h != "Search results"]


@pytest.mark.feature("F-SEARCH-001")
@pytest.mark.parametrize("query, expected", [
    pytest.param("bread", ["Bread Bagel", "Bread Black bread", "Blog post: Bread and Circuses",
                           "Blog post: The Great Icelandic Baking Show", "Blog post: The Joy of (Baking) Soda",
                           "Blog post: The Greatest Thing Since Sliced Bread"], id="T-SEARCH-001-FUNC-001"),
    pytest.param("Iceland", ["Location: Hof", "Location: Reykjavik", "Location: Vik", "Location: Selfoss",
                             "Location: Höfn", "Location: Akranes", "Blog post: The Great Icelandic Baking Show"],
                 id="T-SEARCH-001-FUNC-002"),
    pytest.param("yeast", ["Blog post: Tracking Wild Yeast"], id="T-SEARCH-001-FUNC-003"),
    pytest.param("cake", ["Location: Hof", "Location: Reykjavik", "Location: Vik", "Location: Selfoss",
                          "Location: Höfn", "Location: Akranes", "Blog post: The Greatest Thing Since Sliced Bread",
                          "Blog post: Desserts with Benefits"], id="T-SEARCH-001-FUNC-004"),
])
def test_search_results(site_client, query, expected):
    res = site_client.get("/search/", {"q": query})
    html.assert_page(res, page_title="Wagtail demo bakery", h1="Search results")
    assert f"You searched for “{query}”" in html.text(html.main(res))
    assert result_titles(res) == expected


@pytest.mark.feature("F-SEARCH-001")
@pytest.mark.parametrize("query, expected_hrefs", [
    pytest.param("bread", ["/breads/bagel/", "/breads/black-bread/", "/blog/bread-circuses/", "/blog/icelandic-baking/",
                           "/blog/joy-baking-soda/", "/blog/sliced-bread/"], id="T-SEARCH-001-FUNC-005"),
])
def test_search_result_links(site_client, query, expected_hrefs):
    assert html.hrefs(html.main(site_client.get("/search/", {"q": query}))) == expected_hrefs


@pytest.mark.feature("F-SEARCH-002")
@pytest.mark.parametrize("params, expected_text", [
    pytest.param({}, "Search results You didn’t search for anything!", id="T-SEARCH-002-FUNC-001"),
    pytest.param({"q": ""}, "Search results You didn’t search for anything!", id="T-SEARCH-002-FUNC-002"),
    pytest.param({"q": "zzzzzz"}, "Search results No results found", id="T-SEARCH-002-FUNC-003"),
    pytest.param({"q": "e"}, "Search results No results found", id="T-SEARCH-002-FUNC-004"),
])
def test_search_empty(site_client, params, expected_text):
    res = site_client.get("/search/", params)
    assert res.status_code == 200
    assert html.text(html.main(res)) == expected_text


@pytest.mark.feature("F-SEARCH-003")
@pytest.mark.parametrize("page", [
    pytest.param("2", id="T-SEARCH-003-FUNC-001"),    # 없는 쪽 → 마지막 쪽
    pytest.param("x", id="T-SEARCH-003-FUNC-002"),    # 숫자 아님 → 1쪽
    pytest.param("999", id="T-SEARCH-003-FUNC-003"),
])
def test_search_bad_page_number(site_client, page):
    res = site_client.get("/search/", {"q": "bread", "page": page})
    assert res.status_code == 200
    assert result_titles(res) == result_titles(site_client.get("/search/", {"q": "bread"}))
