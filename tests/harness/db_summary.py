"""실제 DB 파일의 데이터 요약을 기준값(tests/baseline/data/)과 비교한다. S2(기준점)·S4(최종 회귀)에서 쓴다.

    python tests/harness/db_summary.py bakerydemodb              # 비교. 다르면 종료 코드 1
    python tests/harness/db_summary.py bakerydemodb --print      # 요약만 출력

DB는 읽기만 한다. 목표 판으로 migrate한 복사본을 넘기면 "DB 데이터가 그대로"를 확인할 수 있다.
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    db = Path(sys.argv[1]).resolve()
    if not db.exists():
        print(f"DB 파일이 없다: {db}")
        return 2
    os.environ["BAKERY_TEST_DB"] = str(db)
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "tests.settings")
    import django

    django.setup()
    from tests.support import data

    summary = {"pages": data.page_summary(), "media": data.media_summary()}
    if "--print" in sys.argv:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0
    errors = []
    for name in ("pages", "media"):
        expected = json.loads((ROOT / "tests" / "baseline" / "data" / f"{name}.json").read_text(encoding="utf-8"))
        if summary[name] != expected:
            for key in sorted(set(expected) | set(summary[name])):
                if expected.get(key) != summary[name].get(key):
                    errors.append(f"{name}.{key}: 기준 {expected.get(key)!r} / 지금 {summary[name].get(key)!r}"[:400])
    print(f"{db.name}: 페이지 {summary['pages']['total']}, 그림 {summary['media']['images']}, 문서 {summary['media']['documents']}")
    if errors:
        print("기준값과 다름:")
        for e in errors:
            print("  - " + e)
        return 1
    print("기준값과 같음")
    return 0


if __name__ == "__main__":
    sys.exit(main())
