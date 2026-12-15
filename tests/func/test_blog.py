"""BLOG — 블로그 목록·상세·태그 보관함."""
import pytest

from tests.support import html

POSTS_NEWEST_FIRST = ["The Great Icelandic Baking Show", "Desserts with Benefits", "Bread and Circuses",
                      "The Joy of (Baking) Soda", "The Greatest Thing Since Sliced Bread", "Tracking Wild Yeast"]


@pytest.mark.feature("F-BLOG-001")
@pytest.mark.parametrize("expected", [pytest.param(POSTS_NEWEST_FIRST, id="T-BLOG-001-FUNC-001")])
def test_blog_list_order(site_client, expected):
    res = site_client.get("/blog/")
    html.assert_page(res, page_title="Wagtail demo bakery Wagtail Bakeries Blog", h1="Blog")
    assert html.headings(html.main(res))[1:] == expected


@pytest.mark.feature("F-BLOG-001")
@pytest.mark.parametrize("fragment", [
    pytest.param("The Great Icelandic Baking Show Nordic bread culture has existed in Denmark, Finland, Norway, and "
                 "Sweden from prehistoric time through … March 21, 2019 by Lightnin' Hopkins", id="T-BLOG-001-FUNC-002"),
    pytest.param("Feb. 8, 2019 by Lightnin' Hopkins, Roberta Johnson", id="T-BLOG-001-FUNC-003"),
    pytest.param("Jan. 12, 2019 by Roberta Johnson", id="T-BLOG-001-FUNC-004"),
])
def test_blog_list_item_meta(site_client, fragment):
    assert fragment in html.text(html.main(site_client.get("/blog/")))


@pytest.mark.feature("F-BLOG-001")
@pytest.mark.feature("F-BLOG-003")
@pytest.mark.parametrize("expected", [
    pytest.param(["/blog/tags/baking", "/blog/tags/dessert", "/blog/tags/fermentation", "/blog/tags/fire",
                  "/blog/tags/grain", "/blog/tags/sandwich", "/blog/tags/soda", "/blog/tags/yeast"],
                 id="T-BLOG-001-FUNC-005"),
])
def test_blog_list_tag_links(site_client, expected):
    assert html.hrefs(html.main(site_client.get("/blog/")), "/blog/tags/") == expected


@pytest.mark.feature("F-BLOG-002")
@pytest.mark.parametrize("path, title, stand_first, byline, tags", [
    pytest.param("/blog/wild-yeast/", "Tracking Wild Yeast", "The art of cultivating yeast",
                 "Roberta Johnson Jan. 12, 2019", ["/blog/tags/yeast", "/blog/tags/fermentation"],
                 id="T-BLOG-002-FUNC-001"),
    pytest.param("/blog/joy-baking-soda/", "The Joy of (Baking) Soda",
                 "The ingredients of traditional soda bread are flour, bread soda, salt, and buttermilk.",
                 "Lightnin' Hopkins Roberta Johnson Feb. 8, 2019", None, id="T-BLOG-002-FUNC-002"),
    pytest.param("/blog/desserts-benefits/", "Desserts with Benefits", "Banana toffee chocolate pie?",
                 "Olivia Ava Feb. 24, 2019", None, id="T-BLOG-002-FUNC-003"),
])
def test_blog_detail(site_client, path, title, stand_first, byline, tags):
    res = site_client.get(path)
    html.assert_page(res, page_title=f"Wagtail demo bakery {title}", h1=title)
    main = html.main(res)
    assert html.text(main.find(class_="stand-first")) == stand_first
    assert html.text(main.find(class_="blog-meta")) == byline
    if tags is not None:
        assert html.hrefs(main, "/blog/tags/") == tags


@pytest.mark.feature("F-BLOG-003")
@pytest.mark.parametrize("tag, expected_posts", [
    pytest.param("baking", ["The Greatest Thing Since Sliced Bread"], id="T-BLOG-003-FUNC-001"),
    pytest.param("fermentation", ["Tracking Wild Yeast", "The Great Icelandic Baking Show"], id="T-BLOG-003-FUNC-002"),
    pytest.param("yeast", ["Tracking Wild Yeast", "Bread and Circuses", "The Joy of (Baking) Soda"],
                 id="T-BLOG-003-FUNC-003"),
    pytest.param("grain", ["The Great Icelandic Baking Show", "The Joy of (Baking) Soda"], id="T-BLOG-003-FUNC-004"),
])
def test_tag_archive(site_client, tag, expected_posts):
    res = site_client.get(f"/blog/tags/{tag}/")
    assert res.status_code == 200
    main = html.main(res)
    assert html.text(main).startswith(f"Viewing all blog posts by {tag}")
    assert [h for h in html.headings(main) if h] == expected_posts


@pytest.mark.feature("F-BLOG-003")
@pytest.mark.parametrize("path, location, status", [
    pytest.param("/blog/tags/", "/blog/", 302, id="T-BLOG-003-FUNC-005"),
    pytest.param("/blog/tags/no-such-tag/", "/blog/", 302, id="T-BLOG-003-FUNC-006"),
    pytest.param("/blog/tags/baking", "/blog/tags/baking/", 301, id="T-BLOG-003-FUNC-007"),
])
def test_tag_archive_redirects(site_client, path, location, status):
    html.assert_redirect(site_client.get(path), location, status)


@pytest.mark.feature("F-BLOG-003")
@pytest.mark.parametrize("tag, message", [
    pytest.param("no-such-tag", 'There are no blog posts tagged with "no-such-tag"', id="T-BLOG-003-FUNC-008"),
])
def test_unknown_tag_shows_message(site_client, tag, message):
    res = site_client.get(f"/blog/tags/{tag}/", follow=True)
    assert res.redirect_chain == [("/blog/", 302)]
    messages = html.soup(res).find(class_="messages")
    assert messages is not None and html.text(messages) == message
