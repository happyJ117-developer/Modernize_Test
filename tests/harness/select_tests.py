"""변경 영향 테스트만 골라 실행한다. AGENTS.md §5.3

    python tests/harness/select_tests.py --base main            # 고른 기능과 이유만 보여 준다
    python tests/harness/select_tests.py --base main --run      # 고른 테스트를 실행한다
    python tests/harness/select_tests.py --base main --run -- -x   # -- 뒤는 pytest에 넘긴다

바뀐 파일 = git diff <base>...HEAD + 아직 커밋 안 한 변경 + 새 파일.
- 기능의 sources 글롭에 걸리면 → 그 기능의 테스트
- 바뀐 테스트 파일 → 그 파일의 테스트가 가리키는 기능
- 영향을 가늠할 수 없는 공통 파일(설정, 의존성, 공통 템플릿·정적 파일, 테스트 공통 코드) 또는 어느 기능에도 안 걸리는 앱 파일 → 전체
- 문서(docs/, *.md)만 바뀌면 → 없음
"""
import fnmatch
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tests.harness.common import ROOT, collect_tests, load_features  # noqa: E402

GLOBAL = [
    "bakerydemo/settings/*", "bakerydemo/urls.py", "bakerydemo/templates/base.html",
    "bakerydemo/templates/includes/*", "bakerydemo/static/*", "requirements/*", "requirements.txt",
    "manage.py", "pytest.ini", "tests/conftest.py", "tests/settings.py", "tests/support/*",
    "bakerydemo/*/migrations/*", "bakerydemo/base/fixtures/*",
]
IGNORE = ["docs/*", "*.md", ".gitignore", ".gitattributes", "tests/baseline/*", "tests/harness/*"]


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True).stdout


def changed_files(base):
    names = set(git("diff", "--name-only", f"{base}...HEAD").split())
    names |= set(git("diff", "--name-only", "HEAD").split())
    names |= set(git("ls-files", "--others", "--exclude-standard").split())
    return sorted(n.replace("\\", "/") for n in names)


def match(path, patterns):
    return any(fnmatch.fnmatch(path, p) for p in patterns)


def select(base):
    features = [f for f in load_features() if f.get("status") == "active"]
    rows = collect_tests()
    chosen, reasons, full = set(), [], []
    for path in changed_files(base):
        if match(path, IGNORE):
            continue
        if match(path, GLOBAL):
            full.append(path)
            continue
        if path.startswith("tests/") and path.endswith(".py"):
            hit = {fid for r in rows if r["file"] == path for fid in r["features"]}
            chosen |= hit
            reasons.append(f"{path} → {', '.join(sorted(hit)) or '(테스트 없음)'}")
            continue
        hit = {f["id"] for f in features if match(path, f.get("sources") or [])}
        if hit:
            chosen |= hit
            reasons.append(f"{path} → {', '.join(sorted(hit))}")
        elif path.startswith("bakerydemo/"):
            full.append(path)
    return chosen, reasons, full


def main():
    args = sys.argv[1:]
    passthru = args[args.index("--") + 1:] if "--" in args else []
    args = args[: args.index("--")] if "--" in args else args
    base = args[args.index("--base") + 1] if "--base" in args else "main"
    chosen, reasons, full = select(base)
    for r in reasons:
        print("  " + r)
    if full:
        print("전체 실행 — 영향을 가늠할 수 없는 변경: " + ", ".join(full))
        pytest_args = []
    elif not chosen:
        print("실행할 테스트 없음 (문서·하네스만 바뀜)")
        return 0
    else:
        print(f"선별 실행 — 기능 {len(chosen)}개: {', '.join(sorted(chosen))}")
        pytest_args = ["--features", ",".join(sorted(chosen))]
    if "--run" not in args:
        return 0
    return subprocess.run([sys.executable, "-m", "pytest", *pytest_args, *passthru], cwd=ROOT).returncode


if __name__ == "__main__":
    sys.exit(main())
