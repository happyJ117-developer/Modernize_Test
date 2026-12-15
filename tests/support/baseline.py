"""기준값 파일(tests/baseline/) 비교.

S1에서 레거시를 실제로 돌려 --update-baseline 으로 만든 값이 기대값이다. 그 뒤로는 손으로도, 다시 만들어서도 고치지 않는다.
"""
import json
from pathlib import Path

BASELINE = Path(__file__).resolve().parent.parent / "baseline"


def _path(kind, name, ext):
    return BASELINE / kind / f"{name}.{ext}"


def assert_json_baseline(kind, name, data, update):
    """Then: data가 기준값 JSON과 똑같다."""
    path = _path(kind, name, "json")
    if update:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        return
    assert path.exists(), f"기준값이 없다: {path} (S1에서 --update-baseline 으로 만든다)"
    expected = json.loads(path.read_text(encoding="utf-8"))
    assert data == expected, f"기준값과 다르다: {path.relative_to(BASELINE.parent.parent)}"


def baseline_png(name):
    return _path("screenshots", name, "png")
