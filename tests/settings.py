"""테스트 전용 설정. 앱 설정(bakerydemo.settings.dev)을 그대로 쓰고, 테스트가 실제 파일을 건드리지 않게 하는 것만 바꾼다.

- MEDIA_ROOT: 실제 bakerydemo/media 대신 임시 폴더 (load_initial_data가 그림을 복사하므로)
- DB 이름: BAKERY_TEST_DB 환경변수가 있으면 그 파일(브라우저 테스트용 서버), 없으면 dev 설정 그대로
  (pytest-django는 이 이름 대신 메모리 DB를 만든다)
레거시·목표 양쪽에서 같은 파일이 돌아야 하므로 앱 내부 API는 쓰지 않는다.
"""
import os
import tempfile

from bakerydemo.settings.dev import *  # noqa: F401,F403
from bakerydemo.settings.dev import DATABASES

MEDIA_ROOT = os.environ.get("BAKERY_TEST_MEDIA") or os.path.join(tempfile.gettempdir(), "bakerydemo-test-media")

if os.environ.get("BAKERY_TEST_DB"):
    DATABASES = {"default": {**DATABASES["default"], "NAME": os.environ["BAKERY_TEST_DB"]}}

# 비밀번호 해시는 테스트 속도에만 영향
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
