"""LOC — 매장 목록·상세·영업 중 표시."""
from datetime import datetime

import pytest
import time_machine

from tests.support import html


@pytest.mark.feature("F-LOC-001")
@pytest.mark.parametrize("expected", [
    pytest.param([
        ("Akranes", "/locations/akranes/", "https://google.com/maps/?q=64.3214253,-22.0674947"),
        ("Hof", "/locations/new-york/", "https://google.com/maps/?q=63.9095213,-16.7093877"),
        ("Höfn", "/locations/hofn/", "https://google.com/maps/?q=64.2518583,-15.2037097"),
        ("Reykjavik", "/locations/reykjavik/", "https://google.com/maps/?q=64.144018, -21.950953"),
        ("Selfoss", "/locations/wellington/", "https://google.com/maps/?q=63.9375899, -21.0419085"),
        ("Vik", "/locations/london/", "https://google.com/maps/?q=63.419061,-19.0064982"),
    ], id="T-LOC-001-FUNC-001"),
])
def test_location_list_sorted_by_name(site_client, expected):
    res = site_client.get("/locations/")
    html.assert_page(res, page_title="Wagtail demo bakery Locations")
    main = html.main(res)
    names = html.headings(main)[1:]
    pages = html.hrefs(main, "/locations/")
    maps = html.hrefs(main, "https://google.com/maps/")
    assert list(zip(names, pages, maps)) == expected


@pytest.mark.feature("F-LOC-001")
@pytest.mark.parametrize("fragment", [
    pytest.param("Akranes Skagabraut 43, 300 Akranes, Iceland Map", id="T-LOC-001-FUNC-002"),
    pytest.param("Reykjavik Laugavegur 36, 101 Reykjavík, Iceland Map", id="T-LOC-001-FUNC-003"),
])
def test_location_list_addresses(site_client, fragment):
    assert fragment in html.text(html.main(site_client.get("/locations/")))


@pytest.mark.feature("F-LOC-002")
@pytest.mark.parametrize("path, name, address", [
    pytest.param("/locations/reykjavik/", "Reykjavik", "Address Laugavegur 36,101 Reykjavík,Iceland",
                 id="T-LOC-002-FUNC-001"),
    pytest.param("/locations/new-york/", "Hof", "Address Hof 2,Lækjarhús,785 Öræfi,Iceland", id="T-LOC-002-FUNC-002"),
    pytest.param("/locations/hofn/", "Höfn", "Address Hafnarbraut,780 Höfn í Hornafirði,Iceland",
                 id="T-LOC-002-FUNC-003"),
])
def test_location_detail_address(site_client, path, name, address):
    res = site_client.get(path)
    html.assert_page(res, page_title=f"Wagtail demo bakery {name}", h1=name)
    node = html.main(res).find(class_="location-address")
    assert node is not None and html.norm(node.get_text()) == address


@pytest.mark.feature("F-LOC-002")
@pytest.mark.parametrize("path, expected_hours", [
    pytest.param("/locations/reykjavik/", [
        "MON : 9 a.m. - 6 p.m.", "TUES : 9 a.m. - 8 p.m.", "WED : 6 a.m. - 6 p.m.", "THUR : 9 a.m. - 10 p.m.",
        "FRI : 9 a.m. - 6 p.m.", "SAT : 9 a.m. - 1 p.m.", "SUN : Closed"], id="T-LOC-002-FUNC-004"),
])
def test_location_detail_hours(site_client, path, expected_hours):
    body = html.text(html.main(site_client.get(path)))
    assert "Opening hours " + " ".join(expected_hours) in body


@pytest.mark.feature("F-LOC-002")
@pytest.mark.parametrize("path, lat, lng", [
    pytest.param("/locations/reykjavik/", "64.144018", "-21.950953", id="T-LOC-002-FUNC-005"),
])
def test_location_detail_map(site_client, path, lat, lng):
    res = site_client.get(path)
    srcs = [s.get("src") or "" for s in html.soup(res).find_all("script")]
    assert any(s.startswith("https://maps.googleapis.com/maps/api/js?") for s in srcs)
    page = res.content.decode("utf-8")
    assert lat in page and lng in page


OPEN = "This location is currently open"
CLOSED = "Sorry, this location is currently closed"


@pytest.mark.feature("F-LOC-003")
@pytest.mark.parametrize("path, when, expected", [
    # 2024-01-01은 월요일. 레이크야비크 월요일 영업 9 a.m. - 6 p.m.
    pytest.param("/locations/reykjavik/", datetime(2024, 1, 1, 10, 0), OPEN, id="T-LOC-003-FUNC-001"),
    pytest.param("/locations/reykjavik/", datetime(2024, 1, 1, 19, 0), CLOSED, id="T-LOC-003-FUNC-002"),
    pytest.param("/locations/reykjavik/", datetime(2024, 1, 1, 8, 0), CLOSED, id="T-LOC-003-FUNC-003"),
    pytest.param("/locations/reykjavik/", datetime(2024, 1, 7, 12, 0), CLOSED, id="T-LOC-003-FUNC-004"),  # 일요일
    # 레거시는 영업시간의 요일을 TUES·THUR로 저장하고 현재 요일은 TUE·THU로 비교한다 → 화·목은 항상 '닫힘'
    # (관찰한 그대로 고정 — S1 보고서 질문 참조)
    pytest.param("/locations/reykjavik/", datetime(2024, 1, 4, 21, 0), CLOSED, id="T-LOC-003-FUNC-005"),  # 목, 표기상 ~10 p.m.
    pytest.param("/locations/reykjavik/", datetime(2024, 1, 2, 10, 0), CLOSED, id="T-LOC-003-FUNC-006"),  # 화, 표기상 9-8
    pytest.param("/locations/reykjavik/", datetime(2024, 1, 3, 7, 0), OPEN, id="T-LOC-003-FUNC-007"),     # 수 6 a.m.-
    pytest.param("/locations/reykjavik/", datetime(2024, 1, 6, 12, 30), OPEN, id="T-LOC-003-FUNC-008"),   # 토 ~1 p.m.
    pytest.param("/locations/new-york/", datetime(2024, 1, 6, 12, 30), CLOSED, id="T-LOC-003-FUNC-009"),  # Hof 토 휴무
])
def test_location_open_now(site_client, path, when, expected):
    # Given: 이 컴퓨터의 현지 시각이 when 이 되도록 시계를 멈춘다
    # (앱은 시간대 없는 현지 시각 datetime.now()로 판단한다. 시간대 없이 넘기면 time-machine은 UTC로 읽는다)
    with time_machine.travel(when.astimezone(), tick=False):
        # When
        res = site_client.get(path)
    # Then
    stand_first = html.text(html.main(res).find(class_="stand-first"))
    assert stand_first == expected
