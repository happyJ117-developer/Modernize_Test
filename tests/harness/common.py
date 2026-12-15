"""하네스 공통: 기능 대장 읽기, 테스트 수집, ID 규칙."""
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
FEATURES = ROOT / "docs" / "modernize" / "features.yaml"
GLOSSARY = ROOT / "docs" / "modernize" / "glossary.md"
TRACE = ROOT / "docs" / "modernize" / "traceability.csv"

FEATURE_RE = re.compile(r"^F-([A-Z]+)-(\d{3})$")
TEST_RE = re.compile(r"T-([A-Z]+)-(\d{3})-([A-Z0-9]+)-(\d{3})")
TEST_FULL_RE = re.compile(r"^T-([A-Z]+)-(\d{3})-([A-Z0-9]+)-(\d{3})$")
TYPE_BY_DIR = {"func": "FUNC", "int": "INT", "e2e": "E2E", "vis": "VIS"}


def load_features():
    return yaml.safe_load(FEATURES.read_text(encoding="utf-8"))["features"]


def load_glossary():
    """glossary.md 표의 DOMAIN·TYPE 값."""
    text = GLOSSARY.read_text(encoding="utf-8")
    domains, types, section = set(), set(), None
    for line in text.splitlines():
        if line.startswith("## "):
            section = line[3:].strip()
        m = re.match(r"^\| `([A-Z0-9]+)` \|", line)
        if m:
            (domains if section == "DOMAIN" else types if section == "TYPE" else set()).add(m.group(1))
    return domains, types


def collect_tests(extra_args=()):
    """pytest로 테스트를 수집(실행 안 함)해서 목록을 돌려준다."""
    fd, out = tempfile.mkstemp(suffix=".json")
    os.close(fd)
    env = {**os.environ, "BAKERY_COLLECT_OUT": out}
    res = subprocess.run(
        [sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "tests.harness.collect_plugin", *extra_args],
        cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if res.returncode not in (0, 5):
        sys.stderr.write(res.stdout[-3000:] + res.stderr[-3000:])
        raise SystemExit("테스트 수집 실패")
    rows = json.loads(Path(out).read_text(encoding="utf-8"))
    os.remove(out)
    return rows


def test_id_of(row):
    """파라미터 ID 안의 테스트 ID (브라우저 접두어 'chromium-' 등은 무시). 0개나 2개 이상이면 None."""
    found = TEST_RE.findall(row["param_id"] or "")
    if len(found) != 1:
        return None
    d, n, t, k = found[0]
    return f"T-{d}-{n}-{t}-{k}"


def dir_type(row):
    parts = row["file"].replace("\\", "/").split("/")
    return TYPE_BY_DIR.get(parts[1]) if len(parts) > 2 and parts[0] == "tests" else None
