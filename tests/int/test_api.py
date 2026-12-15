"""API — 외부 연동 API /api/v2/. 응답 전체를 기준값 JSON(tests/baseline/api/)과 비교한다."""
import pytest

from tests.support.api import all_items
from tests.support.baseline import assert_json_baseline


@pytest.mark.feature("F-API-001")
@pytest.mark.parametrize("path, expected_total", [
    pytest.param("/api/v2/pages/", 30, id="T-API-001-INT-001"),
])
def test_pages_list(api_client, update_baseline, path, expected_total):
    # When
    total, items = all_items(api_client, path)
    # Then
    assert total == expected_total == len(items)
    assert_json_baseline("api", "T-API-001-INT-001", items, update_baseline)


@pytest.mark.feature("F-API-001")
@pytest.mark.parametrize("path", [pytest.param("/api/v2/pages/", id="T-API-001-INT-002")])
def test_pages_list_first_page(api_client, update_baseline, path):
    status, data = api_client.get_json(path)
    assert status == 200
    assert len(data["items"]) == 20                         # 기본 쪽 크기
    assert_json_baseline("api", "T-API-001-INT-002", data, update_baseline)


@pytest.mark.feature("F-API-002")
@pytest.mark.parametrize("slug", [
    pytest.param("home", id="T-API-002-INT-001"),
    pytest.param("anadama-bread", id="T-API-002-INT-002"),
    pytest.param("reykjavik", id="T-API-002-INT-003"),
    pytest.param("wild-yeast", id="T-API-002-INT-004"),
    pytest.param("blog", id="T-API-002-INT-005"),
    pytest.param("gallery", id="T-API-002-INT-006"),
    pytest.param("contact-us", id="T-API-002-INT-007"),
    pytest.param("about", id="T-API-002-INT-008"),
])
def test_page_detail(api_client, update_baseline, request, slug):
    # Given: slug로 페이지 id를 찾는다
    status, found = api_client.get_json(f"/api/v2/pages/?slug={slug}")
    assert status == 200 and found["meta"]["total_count"] == 1
    page_id = found["items"][0]["id"]
    # When
    status, data = api_client.get_json(f"/api/v2/pages/{page_id}/")
    # Then
    assert status == 200
    assert_json_baseline("api", request.node.callspec.id, data, update_baseline)


@pytest.mark.feature("F-API-003")
# 레거시 모델에는 api_fields가 없다 → 기본 필드 밖의 필드를 요청하면 400 (INT-002·003)
@pytest.mark.parametrize("path, expected_status", [
    pytest.param("/api/v2/pages/?type=breads.BreadPage", 200, id="T-API-003-INT-001"),
    pytest.param("/api/v2/pages/?type=blog.BlogPage&fields=date_published,subtitle", 400, id="T-API-003-INT-002"),
    pytest.param("/api/v2/pages/?type=locations.LocationPage&fields=address,lat_long", 400, id="T-API-003-INT-003"),
    pytest.param("/api/v2/pages/?fields=*&limit=3", 200, id="T-API-003-INT-004"),
    pytest.param("/api/v2/pages/?search=bread", 200, id="T-API-003-INT-005"),
    pytest.param("/api/v2/pages/?order=title&limit=5", 200, id="T-API-003-INT-006"),
    pytest.param("/api/v2/pages/?order=-first_published_at&limit=5", 200, id="T-API-003-INT-007"),
    pytest.param("/api/v2/pages/?limit=5&offset=5", 200, id="T-API-003-INT-008"),
    pytest.param("/api/v2/pages/?child_of=60", 200, id="T-API-003-INT-009"),
    pytest.param("/api/v2/pages/?foo=bar", 400, id="T-API-003-INT-010"),
    pytest.param("/api/v2/pages/?type=no.SuchPage", 400, id="T-API-003-INT-011"),
    pytest.param("/api/v2/pages/?limit=1000", 400, id="T-API-003-INT-012"),
    pytest.param("/api/v2/pages/9999/", 404, id="T-API-003-INT-013"),
])
def test_pages_query(api_client, update_baseline, request, path, expected_status):
    status, data = api_client.get_json(path)
    assert status == expected_status
    assert_json_baseline("api", request.node.callspec.id, data, update_baseline)


@pytest.mark.feature("F-API-004")
@pytest.mark.parametrize("path, expected_total", [
    pytest.param("/api/v2/images/", 37, id="T-API-004-INT-001"),
])
def test_images_list(api_client, update_baseline, path, expected_total):
    total, items = all_items(api_client, path)
    assert total == expected_total == len(items)
    assert_json_baseline("api", "T-API-004-INT-001", items, update_baseline)


@pytest.mark.feature("F-API-004")
@pytest.mark.parametrize("path, expected_status", [
    pytest.param("/api/v2/images/8/", 200, id="T-API-004-INT-002"),
    pytest.param("/api/v2/images/26/", 200, id="T-API-004-INT-003"),
    pytest.param("/api/v2/images/?fields=width,height&limit=5", 200, id="T-API-004-INT-004"),
    pytest.param("/api/v2/images/9999/", 404, id="T-API-004-INT-005"),
])
def test_images_query(api_client, update_baseline, request, path, expected_status):
    status, data = api_client.get_json(path)
    assert status == expected_status
    assert_json_baseline("api", request.node.callspec.id, data, update_baseline)


@pytest.mark.feature("F-API-005")
@pytest.mark.parametrize("path, expected", [
    pytest.param("/api/v2/documents/", {"meta": {"total_count": 0}, "items": []}, id="T-API-005-INT-001"),
])
def test_documents_list(api_client, path, expected):
    assert api_client.get_json(path) == (200, expected)
