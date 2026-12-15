"""ID 하네스: 기능·테스트 ID 규칙을 검사하고 docs/modernize/traceability.csv(다대다 매핑)를 만든다. AGENTS.md §5.4

    python tests/harness/check_ids.py          # 검사 + 매핑 파일 생성. 위반이 있으면 종료 코드 1
    python tests/harness/check_ids.py --check  # 매핑 파일이 최신인지도 검사(쓰지 않음)
"""
import collections
import csv
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tests.harness.common import (  # noqa: E402
    FEATURE_RE, TEST_FULL_RE, TRACE, collect_tests, dir_type, load_features, load_glossary, test_id_of,
)


def check(features, rows, domains, types):
    errors = []
    ids = [f.get("id") for f in features]

    # 기능 ID
    for fid, n in collections.Counter(ids).items():
        if n > 1:
            errors.append(f"기능 ID 중복: {fid} ({n}번)")
    for f in features:
        fid = f.get("id") or "(없음)"
        m = FEATURE_RE.match(fid)
        if not m:
            errors.append(f"기능 ID 형식 위반: {fid}")
            continue
        if m.group(1) not in domains:
            errors.append(f"용어 사전에 없는 DOMAIN: {fid}")
        if f.get("domain") != m.group(1):
            errors.append(f"domain 값이 ID와 다름: {fid} domain={f.get('domain')}")
        if f.get("status") not in ("active", "retired"):
            errors.append(f"status는 active/retired 중 하나: {fid}")
    active = {f["id"] for f in features if f.get("status") == "active"}
    retired = {f["id"] for f in features if f.get("status") == "retired"}

    # 테스트 ID
    seen = collections.defaultdict(list)
    covered = set()
    for row in rows:
        where = row["nodeid"]
        tid = test_id_of(row)
        if tid is None:
            errors.append(f"테스트 ID 없음(또는 2개 이상): {where}")
            continue
        seen[tid].append(where)
        d, n, ttype, _ = TEST_FULL_RE.match(tid).groups()
        if ttype not in types:
            errors.append(f"용어 사전에 없는 TYPE: {tid}")
        if dir_type(row) and ttype != dir_type(row):
            errors.append(f"TYPE이 폴더와 다름: {tid} (폴더 {dir_type(row)})")
        if not row["features"]:
            errors.append(f"기능 마커 없음: {tid}")
        primary = f"F-{d}-{n}"
        if primary not in row["features"]:
            errors.append(f"테스트 ID의 기능({primary})이 마커 {row['features']}에 없음: {tid}")
        for fid in row["features"]:
            if fid in retired:
                errors.append(f"retired 기능을 가리킴(재사용 금지): {tid} → {fid}")
            elif fid not in active:
                errors.append(f"끊어진 참조(없는 기능): {tid} → {fid}")
            else:
                covered.add(fid)
    for tid, wheres in seen.items():
        if len(wheres) > 1:
            errors.append(f"테스트 ID 중복: {tid} ({', '.join(wheres)})")
    for fid in sorted(active - covered):
        errors.append(f"누락: 테스트가 없는 active 기능 {fid}")
    return errors


def trace_csv(rows):
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(["test_id", "feature_id", "file"])
    for row in sorted(rows, key=lambda r: (test_id_of(r) or "", r["nodeid"])):
        for fid in sorted(row["features"]):
            w.writerow([test_id_of(row), fid, row["file"]])
    return out.getvalue()


def main():
    only_check = "--check" in sys.argv
    features = load_features()
    domains, types = load_glossary()
    rows = collect_tests()
    errors = check(features, rows, domains, types)
    text = trace_csv(rows)
    if only_check:
        if not TRACE.exists() or TRACE.read_text(encoding="utf-8") != text:
            errors.append(f"매핑 파일이 최신이 아님: {TRACE.name} (check_ids.py 를 --check 없이 돌려 다시 만든다)")
    elif not errors:
        TRACE.write_text(text, encoding="utf-8")

    active = sum(1 for f in features if f.get("status") == "active")
    print(f"기능 {len(features)}개(active {active}), 테스트 {len(rows)}개")
    if errors:
        print(f"위반 {len(errors)}건:")
        for e in errors:
            print("  - " + e)
        return 1
    print("위반 0건" + ("" if only_check else f" · {TRACE.relative_to(TRACE.parents[2])} 갱신"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
