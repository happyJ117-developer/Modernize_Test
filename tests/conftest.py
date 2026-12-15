"""공통 준비(Given)와 실행 환경.

- 테스트 DB: 세션마다 한 번 migrate + load_initial_data 로 "기준 데이터"를 만든다. 각 테스트는 트랜잭션 안에서 돌고 끝나면 되돌린다.
- site_client / api_client: 화면과 API를 부르는 클라이언트.
- live_site: 브라우저 테스트(E2E·VIS)용 실제 서버. 별도 프로세스로 임시 DB 파일에 기준 데이터를 만들어 띄운다.
- --update-baseline: 기준값 파일(tests/baseline/)을 지금 결과로 다시 쓴다. S1(레거시)에서만 쓴다. AGENTS.md §2.
"""
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
TESTS = ROOT / "tests"
TYPE_BY_DIR = {"func": "func", "int": "int", "e2e": "e2e", "vis": "vis"}


def pytest_addoption(parser):
    parser.addoption(
        "--update-baseline",
        action="store_true",
        default=False,
        help="기준값 파일을 지금 결과로 다시 쓴다 (S1 레거시에서만)",
    )
    parser.addoption(
        "--features",
        default="",
        help="쉼표로 구분한 기능 ID. 그 기능을 가리키는 테스트만 실행한다 (select_tests.py가 쓴다)",
    )


def pytest_collection_modifyitems(config, items):
    """TYPE 마커를 폴더로 붙이고(tests/func → func 등), --features 가 있으면 그 기능의 테스트만 남긴다."""
    wanted = {f.strip() for f in config.getoption("--features").split(",") if f.strip()}
    keep, drop = [], []
    for item in items:
        rel = Path(str(item.fspath)).resolve().relative_to(TESTS)
        kind = TYPE_BY_DIR.get(rel.parts[0]) if len(rel.parts) > 1 else None
        if kind:
            item.add_marker(getattr(pytest.mark, kind))
        features = {m.args[0] for m in item.iter_markers("feature") if m.args}
        (keep if not wanted or features & wanted else drop).append(item)
    if drop:
        config.hook.pytest_deselected(items=drop)
    # DB를 쓰는 테스트(FUNC·INT)를 먼저, 브라우저 테스트(E2E·VIS)를 뒤에 돌린다.
    # Playwright가 세션 동안 이벤트 루프를 남겨 두어, 그 뒤의 DB 접근을 Django가 SynchronousOnlyOperation으로 막기 때문이다.
    order = {"func": 0, "int": 1, "e2e": 2, "vis": 3}
    keep.sort(key=lambda it: order.get(Path(str(it.fspath)).resolve().relative_to(TESTS).parts[0], 9))
    items[:] = keep


@pytest.fixture(scope="session")
def update_baseline(request):
    return request.config.getoption("--update-baseline")


# ── 테스트 DB에 기준 데이터 ──────────────────────────────────────────


def _reset_media_root():
    from django.conf import settings

    shutil.rmtree(settings.MEDIA_ROOT, ignore_errors=True)
    os.makedirs(settings.MEDIA_ROOT, exist_ok=True)


@pytest.fixture(scope="session")
def django_db_setup(django_db_setup, django_db_blocker):
    """pytest-django가 만든 빈 테스트 DB에 기준 데이터(load_initial_data)를 넣는다."""
    from django.core.management import call_command

    _reset_media_root()
    with django_db_blocker.unblock():
        call_command("load_initial_data", verbosity=0)


@pytest.fixture
def site_client(db, client):
    """Given: 기준 데이터가 들어 있는 사이트를 부르는 HTTP 클라이언트."""
    return client


@pytest.fixture
def api_client(db, client):
    """Given: 기준 데이터가 들어 있는 사이트의 API를 부르는 클라이언트. .get_json(path) → (status, json)"""

    class ApiClient:
        def get_json(self, path):
            res = client.get(path, HTTP_ACCEPT="application/json")
            try:
                data = res.json()
            except ValueError:
                data = None
            return res.status_code, data

    return ApiClient()


# ── 브라우저 테스트용 실제 서버 ─────────────────────────────────────


def _free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _manage(env, *args):
    subprocess.run(
        [sys.executable, str(ROOT / "manage.py"), *args, "--settings=tests.settings"],
        cwd=ROOT, env=env, check=True, stdout=subprocess.DEVNULL,
    )


@pytest.fixture(scope="session")
def live_site():
    """Given: 기준 데이터로 막 띄운 사이트의 주소 (예: http://127.0.0.1:54321)."""
    work = Path(tempfile.mkdtemp(prefix="bakerydemo-live-"))
    env = {
        **os.environ,
        "BAKERY_TEST_DB": str(work / "db.sqlite3"),
        "BAKERY_TEST_MEDIA": str(work / "media"),
        "PYTHONIOENCODING": "utf-8",
    }
    _manage(env, "migrate", "--noinput")
    _manage(env, "load_initial_data")
    port = _free_port()
    proc = subprocess.Popen(
        [sys.executable, str(ROOT / "manage.py"), "runserver", f"127.0.0.1:{port}",
         "--noreload", "--settings=tests.settings"],
        cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    url = f"http://127.0.0.1:{port}"
    try:
        for _ in range(100):
            try:
                urllib.request.urlopen(url + "/", timeout=2)
                break
            except Exception:
                if proc.poll() is not None:
                    raise RuntimeError("테스트 서버가 시작하지 못했다")
                time.sleep(0.2)
        else:
            raise RuntimeError("테스트 서버가 20초 안에 응답하지 않았다")
        yield url
    finally:
        proc.terminate()
        proc.wait(timeout=10)
        shutil.rmtree(work, ignore_errors=True)
