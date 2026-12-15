"""HOME — 홈 화면. 기대값은 레거시(2.16.3)에서 실제로 관찰한 값 (2026-12-15)."""
import pytest

from tests.support import html


@pytest.mark.feature("F-HOME-001")
@pytest.mark.parametrize("expected_title, expected_h1, cta_text, cta_href", [
    pytest.param("Wagtail demo bakery Home", "Welcome to the Wagtail Bakery!", "Learn more about Wagtail", "/about/",
                 id="T-HOME-001-FUNC-001"),
])
def test_home_hero(site_client, expected_title, expected_h1, cta_text, cta_href):
    # Given: 기준 데이터 / When
    res = site_client.get("/")
    # Then
    html.assert_page(res, page_title=expected_title, h1=expected_h1)
    main = html.main(res)
    assert "A sample site designed to demonstrate the capabilities of the Wagtail Content Management System." in html.text(main)
    assert (cta_text, cta_href) in html.links(main)


@pytest.mark.feature("F-HOME-002")
@pytest.mark.parametrize("expected_fragment", [
    pytest.param("Our most excellent bread", id="T-HOME-002-FUNC-001"),
    pytest.param("There's a lot that we can say about our bread but frankly we think you need to taste it to believe it.",
                 id="T-HOME-002-FUNC-002"),
    pytest.param("Bread is a staple food prepared from a dough of flour and water", id="T-HOME-002-FUNC-003"),
])
def test_home_promo_and_body(site_client, expected_fragment):
    res = site_client.get("/")
    assert expected_fragment in html.text(html.main(res))


@pytest.mark.feature("F-HOME-003")
@pytest.mark.parametrize("section, expected_items", [
    pytest.param("Breads", ["Anadama", "Anpan", "Appam", "Arepa"], id="T-HOME-003-FUNC-001"),
    pytest.param("Locations", ["Hof", "Reykjavik", "Vik"], id="T-HOME-003-FUNC-002"),
    pytest.param("Blog", ["Tracking Wild Yeast", "Bread and Circuses", "The Great Icelandic Baking Show",
                          "The Joy of (Baking) Soda", "The Greatest Thing Since Sliced Bread", "Desserts with Benefits"],
                 id="T-HOME-003-FUNC-003"),
])
def test_home_featured_sections(site_client, section, expected_items):
    res = site_client.get("/")
    assert html.section_items(html.main(res), section) == expected_items


@pytest.mark.feature("F-HOME-003")
@pytest.mark.parametrize("expected_href", [
    pytest.param("/breads/anadama-bread/", id="T-HOME-003-FUNC-004"),
    pytest.param("/locations/new-york/", id="T-HOME-003-FUNC-005"),
    pytest.param("/blog/desserts-benefits/", id="T-HOME-003-FUNC-006"),
])
def test_home_featured_links(site_client, expected_href):
    res = site_client.get("/")
    assert expected_href in html.hrefs(html.main(res))
