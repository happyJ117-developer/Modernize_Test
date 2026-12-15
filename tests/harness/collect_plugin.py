"""pytest 플러그인: 수집한 테스트의 (노드 ID, 파라미터 ID, 기능 마커)를 JSON으로 쓴다. check_ids.py가 부른다."""
import json
import os


def pytest_collection_finish(session):
    out = os.environ.get("BAKERY_COLLECT_OUT")
    if not out:
        return
    rows = []
    for item in session.items:
        callspec = getattr(item, "callspec", None)
        rows.append({
            "nodeid": item.nodeid,
            "file": item.nodeid.split("::")[0],
            "param_id": callspec.id if callspec else None,
            "features": [m.args[0] for m in item.iter_markers("feature") if m.args],
        })
    with open(out, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
