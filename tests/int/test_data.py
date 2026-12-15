"""DATA — 기준 데이터가 그대로인지. 수와 경로를 기준값(tests/baseline/data/)과 비교한다.

S4에서는 같은 요약을 실제 DB(bakerydemodb를 목표 판으로 migrate한 것)에도 적용한다 → tests/harness/db_summary.py
"""
import os

import pytest
from django.conf import settings

from tests.support import data
from tests.support.baseline import assert_json_baseline


@pytest.mark.feature("F-DATA-001")
@pytest.mark.parametrize("expected_total", [pytest.param(31, id="T-DATA-001-INT-001")])
def test_page_data(db, update_baseline, expected_total):
    summary = data.page_summary()
    assert summary["total"] == summary["live"] == expected_total
    assert_json_baseline("data", "pages", summary, update_baseline)


@pytest.mark.feature("F-DATA-002")
@pytest.mark.parametrize("expected_images, expected_documents", [pytest.param(37, 0, id="T-DATA-002-INT-001")])
def test_media_data(db, update_baseline, expected_images, expected_documents):
    summary = data.media_summary()
    assert summary["images"] == expected_images
    assert summary["documents"] == expected_documents
    assert_json_baseline("data", "media", summary, update_baseline)


@pytest.mark.feature("F-DATA-002")
@pytest.mark.parametrize("index", [pytest.param(0, id="T-DATA-002-INT-002"), pytest.param(-1, id="T-DATA-002-INT-003")])
def test_image_file_is_served(site_client, index):
    # Given: DB에 기록된 그림 파일
    path = data.media_summary()["image_files"][index]
    assert os.path.exists(os.path.join(settings.MEDIA_ROOT, path))
    # When
    res = site_client.get(settings.MEDIA_URL + path)
    # Then
    assert res.status_code == 200
    assert b"".join(res.streaming_content)[:2] in (b"\xff\xd8", b"\x89P")   # JPEG 또는 PNG
