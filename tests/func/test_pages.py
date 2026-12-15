"""GALLERY · PAGE · ERROR · SEO — 갤러리, 일반 페이지와 본문 블록, 오류 화면, sitemap·favicon."""
import pytest

from tests.support import html


@pytest.mark.feature("F-GALLERY-001")
@pytest.mark.parametrize("expected_captions", [
    pytest.param(["Breads 1", "Breads 2", "Breads 3", "Breads 4", "Breads 5", "Breads 6", "Yeast", "Bedouins",
                  "Ølandshvedebrød", "Soda Bread", "Sandwich Bread"], id="T-GALLERY-001-FUNC-001"),
])
def test_gallery(site_client, expected_captions):
    res = site_client.get("/gallery/")
    html.assert_page(res, page_title="Wagtail demo bakery Gallery", h1="Gallery")
    main = html.main(res)
    figures = main.find_all("figure")
    assert [html.text(f) for f in figures] == expected_captions
    assert all(f.find("img") is not None for f in figures)
    assert "Some of our best-baked images, from around the world." in html.text(main)


@pytest.mark.feature("F-PAGE-001")
@pytest.mark.parametrize("path, name, heading, links", [
    pytest.param("/about/", "About", "Welcome to the Wagtail Demo Site!",
                 ["https://torchbox.com/blog/rich-text-fields-and-faster-horses/",
                  "https://docs.wagtail.org/en/stable/getting_started/index.html"], id="T-PAGE-001-FUNC-001"),
])
def test_standard_page(site_client, path, name, heading, links):
    res = site_client.get(path)
    html.assert_page(res, page_title=f"Wagtail demo bakery {name}", h1=name)
    main = html.main(res)
    assert heading in html.headings(main)
    assert html.hrefs(main, "https://") == links
    assert [i.get("alt") for i in main.find_all("img")] == ["Sprint Crew"]


@pytest.mark.feature("F-PAGE-002")
@pytest.mark.parametrize("path, block, expected", [
    pytest.param("/blog/wild-yeast/", "figcaption", ["Raised Yummy - Creative Commons"], id="T-PAGE-002-FUNC-001"),
    pytest.param("/blog/icelandic-baking/", "figcaption",
                 ["Baking Soda - Creative Commons", "Fresh baked - Creative Commons"], id="T-PAGE-002-FUNC-002"),
    pytest.param("/blog/sliced-bread/", "blockquote",
                 ["Vegetables are a must on a diet. I suggest carrot cake, zucchini bread, and pumpkin pie. Jim Davis"],
                 id="T-PAGE-002-FUNC-003"),
])
def test_body_blocks(site_client, path, block, expected):
    main = html.main(site_client.get(path))
    assert [html.text(n) for n in main.find_all(block)] == expected


@pytest.mark.feature("F-PAGE-002")
@pytest.mark.parametrize("path, expected_heading", [
    pytest.param("/blog/wild-yeast/", "Contrast with Molds", id="T-PAGE-002-FUNC-004"),
    pytest.param("/about/", "Welcome to the Wagtail Demo Site!", id="T-PAGE-002-FUNC-005"),
])
def test_body_heading_block(site_client, path, expected_heading):
    assert expected_heading in html.headings(html.main(site_client.get(path)))


@pytest.mark.feature("F-ERROR-001")
@pytest.mark.parametrize("path", [
    pytest.param("/no-such-page/", id="T-ERROR-001-FUNC-001"),
    pytest.param("/breads/no-such-bread/", id="T-ERROR-001-FUNC-002"),
    pytest.param("/api/v2/no-such-endpoint/", id="T-ERROR-001-FUNC-003"),
])
def test_missing_page_is_404(site_client, path):
    # dev 설정(DEBUG=True)에서는 본문이 Django 디버그 화면이라 판마다 달라진다 → 상태 코드만 본다
    assert site_client.get(path).status_code == 404


@pytest.mark.feature("F-ERROR-001")
@pytest.mark.parametrize("path, h1, message", [
    pytest.param("/test404/", "Page not found", "Sorry, this page could not be found.", id="T-ERROR-001-FUNC-004"),
])
def test_designed_404_page(site_client, path, h1, message):
    res = site_client.get(path)
    html.assert_page(res, page_title="Wagtail demo bakery", h1=h1)
    assert html.text(html.main(res)) == f"{h1} {message}"


@pytest.mark.feature("F-SEO-001")
@pytest.mark.parametrize("expected_count, expected_first", [
    pytest.param(30, "http://127.0.0.1:8000/", id="T-SEO-001-FUNC-001"),
])
def test_sitemap(site_client, expected_count, expected_first):
    res = site_client.get("/sitemap.xml")
    assert res.status_code == 200
    s = html.BeautifulSoup(res.content, "html.parser")
    locs = [html.norm(x.get_text()) for x in s.find_all("loc")]
    assert len(locs) == expected_count
    assert locs[0] == expected_first
    assert "http://127.0.0.1:8000/blog/wild-yeast/" in locs


@pytest.mark.feature("F-SEO-002")
@pytest.mark.parametrize("path, location", [
    pytest.param("/favicon.ico", "/static/img/bread-favicon.ico", id="T-SEO-002-FUNC-001"),
])
def test_favicon(site_client, path, location):
    html.assert_redirect(site_client.get(path), location, 302)
