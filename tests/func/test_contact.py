"""CONTACT — 문의 폼."""
import pytest
from django.core import mail
from django.db import connection

from tests.support import html

VALID = {"subject": "Hello", "your_name": "Tester", "your_email": "tester@example.com",
         "purpose": "Question", "body": "Do you sell rye?"}


def contact_form(res):
    return html.soup(res).find("form", attrs={"action": "/contact-us/"})


def submissions():
    with connection.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM wagtailforms_formsubmission")
        return cur.fetchone()[0]


@pytest.mark.feature("F-CONTACT-001")
@pytest.mark.parametrize("expected_fields", [
    pytest.param([("input", "subject", True), ("input", "your_name", True), ("input", "your_email", True),
                  ("select", "purpose", False), ("textarea", "body", True)], id="T-CONTACT-001-FUNC-001"),
])
def test_contact_form_fields(site_client, expected_fields):
    res = site_client.get("/contact-us/")
    html.assert_page(res, page_title="Wagtail demo bakery Contact Us", h1="Contact Us")
    form = contact_form(res)
    assert form is not None and form.get("method").lower() == "post"
    fields = [(f.name, f.get("name"), "required" in f.attrs)
              for f in form.find_all(["input", "select", "textarea"])
              if f.get("type") not in ("hidden", "submit")]
    assert fields == expected_fields
    assert form.find("input", attrs={"type": "submit"}) is not None


@pytest.mark.feature("F-CONTACT-001")
@pytest.mark.parametrize("expected_options", [
    pytest.param(["Comment", "Question", "Feedback"], id="T-CONTACT-001-FUNC-002"),
])
def test_contact_purpose_options(site_client, expected_options):
    select = contact_form(site_client.get("/contact-us/")).find("select", attrs={"name": "purpose"})
    assert [html.norm(o.get_text()) for o in select.find_all("option")] == expected_options


@pytest.mark.feature("F-CONTACT-002")
@pytest.mark.parametrize("data", [
    pytest.param(VALID, id="T-CONTACT-002-FUNC-001"),
    pytest.param({**VALID, "purpose": "Comment"}, id="T-CONTACT-002-FUNC-002"),
])
def test_contact_submit_ok(site_client, data):
    # Given
    before = submissions()
    # When
    res = site_client.post("/contact-us/", data)
    # Then
    assert res.status_code == 200
    assert contact_form(res) is None                      # 감사 페이지(폼 없음)
    assert "Contact Us" in html.headings(html.main(res))
    assert submissions() == before + 1
    assert len(mail.outbox) == 1


@pytest.mark.feature("F-CONTACT-003")
@pytest.mark.parametrize("data, expected_alerts", [
    # 레거시 화면은 subject 오류만 알림(role=alert)으로 보여 준다. 다른 칸의 오류는 알림 없이 폼만 다시 나온다.
    # (관찰한 그대로 고정 — S1 보고서 질문 참조)
    pytest.param({**VALID, "subject": ""}, ["This field is required."], id="T-CONTACT-003-FUNC-001"),
    pytest.param({**VALID, "your_email": "not-an-email"}, [], id="T-CONTACT-003-FUNC-002"),
    pytest.param({**VALID, "body": ""}, [], id="T-CONTACT-003-FUNC-003"),
])
def test_contact_submit_invalid(site_client, data, expected_alerts):
    # Given
    before = submissions()
    # When
    res = site_client.post("/contact-us/", data)
    # Then
    assert res.status_code == 200
    form = contact_form(res)
    assert form is not None                               # 같은 폼이 다시 나온다
    assert [html.text(a) for a in form.find_all(attrs={"role": "alert"})] == expected_alerts
    assert form.find("input", attrs={"name": "your_name"}).get("value") == data["your_name"]   # 입력값 유지
    assert submissions() == before
    assert len(mail.outbox) == 0
