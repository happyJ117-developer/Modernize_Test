"""화면 비교. 기준 스크린샷(tests/baseline/screenshots/)과 지금 화면을 픽셀로 비교한다.

판정 기준 (결정 기록 2026-12-15):
- 크기(가로·세로 픽셀)가 같아야 한다 → 레이아웃이 그대로인가
- 색 차이가 DIFF_LEVEL보다 큰 픽셀이 전체의 MAX_RATIO 이하 → 그림 축소 방식·글꼴 렌더링의 미세한 차이는 허용
실패하면 tests/.artifacts/ 에 지금 화면과 차이 그림을 남긴다(git 무시).
"""
from pathlib import Path

from PIL import Image, ImageChops

from tests.support.baseline import baseline_png

DIFF_LEVEL = 40        # 0~255, 픽셀 하나의 채널 차이
MAX_RATIO = 0.005      # 0.5%
ARTIFACTS = Path(__file__).resolve().parent.parent / ".artifacts"


def take(page, url, width, height):
    page.set_viewport_size({"width": width, "height": height})
    page.goto(url, wait_until="networkidle")
    page.evaluate("document.fonts.ready")
    return page.screenshot(full_page=True, animations="disabled", caret="hide")


def assert_same_screen(name, png_bytes, update):
    path = baseline_png(name)
    if update:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(png_bytes)
        return
    assert path.exists(), f"기준 스크린샷이 없다: {path}"
    ARTIFACTS.mkdir(exist_ok=True)
    actual_path = ARTIFACTS / f"{name}.actual.png"
    actual_path.write_bytes(png_bytes)
    expected = Image.open(path).convert("RGB")
    actual = Image.open(actual_path).convert("RGB")
    assert actual.size == expected.size, f"{name}: 화면 크기 {actual.size} != 기준 {expected.size} (레이아웃이 달라짐)"
    diff = ImageChops.difference(expected, actual).convert("L")
    changed = sum(diff.histogram()[DIFF_LEVEL + 1:])
    ratio = changed / (actual.size[0] * actual.size[1])
    if ratio > MAX_RATIO:
        diff.point(lambda v: 255 if v > DIFF_LEVEL else 0).save(ARTIFACTS / f"{name}.diff.png")
    assert ratio <= MAX_RATIO, f"{name}: 다른 픽셀 {ratio:.3%} > {MAX_RATIO:.1%} (차이 그림: tests/.artifacts/)"
    actual_path.unlink()
