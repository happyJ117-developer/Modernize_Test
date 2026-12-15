"""DB 데이터 요약. Wagtail 모델을 import하지 않고 SQL로 센다(판이 바뀌어도 같은 코드가 돌게).

표 이름(wagtailcore_page, wagtailimages_image, wagtaildocs_document, django_content_type)은
Wagtail 2.x부터 지금까지 그대로다. 바뀌면 이 파일만 고치되, 결과 값(기준값)은 고치지 않는다.
"""
from django.db import connection


def _rows(sql):
    with connection.cursor() as cur:
        cur.execute(sql)
        return cur.fetchall()


def page_summary():
    """페이지 수, live 수, 종류별 수, url_path 목록."""
    total, live = _rows("SELECT COUNT(*), SUM(CASE WHEN live THEN 1 ELSE 0 END) FROM wagtailcore_page")[0]
    by_type = _rows(
        "SELECT ct.app_label || '.' || ct.model, COUNT(*) FROM wagtailcore_page p "
        "JOIN django_content_type ct ON ct.id = p.content_type_id GROUP BY 1 ORDER BY 1"
    )
    paths = [r[0] for r in _rows("SELECT url_path FROM wagtailcore_page ORDER BY path")]
    return {"total": total, "live": int(live or 0), "by_type": dict(by_type), "url_paths": paths}


def media_summary():
    """그림 수, 그림 파일 경로 목록, 문서 수."""
    images = [r[0] for r in _rows("SELECT file FROM wagtailimages_image ORDER BY id")]
    docs = _rows("SELECT COUNT(*) FROM wagtaildocs_document")[0][0]
    return {"images": len(images), "image_files": images, "documents": docs}
