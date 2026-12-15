"""HTML 응답에서 "유저가 보는 것"만 꺼내는 도우미.

내부 구현(템플릿 이름, 컨텍스트, 모델)은 보지 않는다. 클래스 이름은 레이아웃용이라 바뀔 수 있으므로
될 수 있으면 태그·텍스트·링크·ARIA 속성으로 찾는다.
"""
import re

from bs4 import BeautifulSoup


def norm(text):
    """공백을 하나로 줄인 텍스트."""
    return " ".join((text or "").split())


def soup(res):
    return BeautifulSoup(res.content, "html.parser")


def main(res):
    """<main> 영역 (없으면 문서 전체)."""
    s = soup(res)
    return s.find("main") or s


def title(res):
    s = soup(res)
    return norm(s.title.get_text()) if s.title else None


def text(node):
    return norm(node.get_text(" "))


def headings(node, levels="1-4"):
    """제목(h1~h4) 텍스트를 문서 순서대로."""
    return [norm(h.get_text()) for h in node.find_all(re.compile(f"^h[{levels}]$"))]


def links(node):
    """(링크 텍스트, href) 목록, 문서 순서대로."""
    return [(norm(a.get_text()), a.get("href")) for a in node.find_all("a")]


def hrefs(node, prefix=""):
    return [a.get("href") for a in node.find_all("a") if (a.get("href") or "").startswith(prefix)]


def nav(res, label):
    """aria-label로 이름 붙은 <nav>."""
    return soup(res).find("nav", attrs={"aria-label": label})


def breadcrumb(res):
    """빵부스러기 [(텍스트, href 또는 None)]. 없으면 None."""
    ol = soup(res).find("ol", class_="breadcrumb")
    if ol is None:
        return None
    out = []
    for li in ol.find_all("li"):
        a = li.find("a")
        out.append((norm(li.get_text()), a.get("href") if a else None))
    return out


def section_items(node, section_title):
    """홈의 추천 섹션: <h2>section_title</h2> 뒤부터 다음 <h2> 전까지의 <h3> 텍스트."""
    items, inside = [], False
    for h in node.find_all(["h2", "h3"]):
        if h.name == "h2":
            if inside:
                break
            inside = norm(h.get_text()) == section_title
        elif inside:
            items.append(norm(h.get_text()))
    return items


def assert_page(res, status=200, page_title=None, h1=None):
    """Then: 상태 코드, <title>, 첫 <h1>."""
    assert res.status_code == status, f"상태 {res.status_code} != {status}"
    if page_title is not None:
        assert title(res) == page_title
    if h1 is not None:
        first = soup(res).find("h1")
        assert first is not None and norm(first.get_text()) == h1


def assert_redirect(res, location, status):
    assert res.status_code == status, f"상태 {res.status_code} != {status}"
    assert res["Location"] == location
