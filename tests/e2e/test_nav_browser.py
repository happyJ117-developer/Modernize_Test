"""NAV — 브라우저에서만 보이는 동작: 좁은 창의 ☰ 메뉴, 머리말 검색 상자.

요소는 ARIA 이름으로 찾는다(버튼 aria-label="Mobile menu", 메뉴 nav aria-label="Primary site navigation").
JS를 바꿔도(S3) 이 이름과 동작은 같아야 한다.
"""
import pytest
from playwright.sync_api import expect

MENU = "nav[aria-label='Primary site navigation']"
BUTTON = "button[aria-label='Mobile menu']"


@pytest.mark.feature("F-NAV-002")
@pytest.mark.parametrize("width", [
    pytest.param(375, id="T-NAV-002-E2E-001"),
    pytest.param(767, id="T-NAV-002-E2E-002"),
])
def test_mobile_menu_opens_and_closes(page, live_site, width):
    # Given: 좁은 창에서 홈
    page.set_viewport_size({"width": width, "height": 800})
    page.goto(live_site + "/")
    button, menu = page.locator(BUTTON), page.locator(MENU)
    expect(button).to_be_visible()
    expect(menu).to_be_hidden()
    expect(button).to_have_attribute("aria-expanded", "false")
    # When: ☰ 를 누르면
    button.click()
    # Then: 메뉴가 펼쳐진다
    expect(menu).to_be_visible()
    expect(button).to_have_attribute("aria-expanded", "true")
    expect(menu.get_by_text("Breads", exact=True)).to_be_visible()
    # When: 다시 누르면 / Then: 접힌다
    button.click()
    expect(menu).to_be_hidden()
    expect(button).to_have_attribute("aria-expanded", "false")


@pytest.mark.feature("F-NAV-002")
@pytest.mark.feature("F-NAV-001")
@pytest.mark.parametrize("link, path", [
    pytest.param("Blog", "/blog/", id="T-NAV-002-E2E-003"),
    pytest.param("Contact Us", "/contact-us/", id="T-NAV-002-E2E-004"),
])
def test_mobile_menu_link_navigates(page, live_site, link, path):
    page.set_viewport_size({"width": 375, "height": 800})
    page.goto(live_site + "/")
    page.locator(BUTTON).click()
    page.locator(MENU).get_by_text(link, exact=True).click()
    expect(page).to_have_url(live_site + path)


@pytest.mark.feature("F-NAV-002")
@pytest.mark.parametrize("width", [pytest.param(1280, id="T-NAV-002-E2E-005")])
def test_wide_window_shows_menu_without_button(page, live_site, width):
    page.set_viewport_size({"width": width, "height": 800})
    page.goto(live_site + "/")
    expect(page.locator(BUTTON)).to_be_hidden()
    expect(page.locator(MENU)).to_be_visible()


@pytest.mark.feature("F-NAV-005")
@pytest.mark.parametrize("width, query", [
    pytest.param(1280, "bread", id="T-NAV-005-E2E-001"),
    pytest.param(1280, "yeast", id="T-NAV-005-E2E-003"),
])
def test_header_search_submits(page, live_site, width, query):
    page.set_viewport_size({"width": width, "height": 800})
    page.goto(live_site + "/")
    box = page.get_by_placeholder("Search the site")
    box.fill(query)
    box.press("Enter")
    expect(page).to_have_url(f"{live_site}/search/?q={query}")
    expect(page.locator("h1")).to_have_text("Search results")


@pytest.mark.feature("F-NAV-005")
@pytest.mark.parametrize("width", [pytest.param(375, id="T-NAV-005-E2E-002")])
def test_header_search_hidden_on_narrow_window(page, live_site, width):
    # 레거시: 좁은 창에서는 머리말 검색 상자가 보이지 않는다(관찰한 그대로)
    page.set_viewport_size({"width": width, "height": 800})
    page.goto(live_site + "/")
    expect(page.get_by_placeholder("Search the site")).to_be_hidden()