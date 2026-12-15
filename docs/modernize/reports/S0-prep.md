# S0 준비 보고

브랜치 `modernize/s0-prep` · 2026-12-15

## 한 일
- 테스트 도구를 레거시 `.venv`에 설치하고 판을 `requirements/test.txt`에 고정했다. 앱 패키지는 `..\setup\lock-2022.txt`를 제약으로 걸어 바뀌지 않게 했다.
- Playwright용 Chromium(headless shell 159)을 사용자 폴더 `%LOCALAPPDATA%\ms-playwright`에 받았다.
- 기능 명세 체크리스트 `docs/modernize/features.yaml`을 만들었다. 기능 36개, DOMAIN 13개.
- 용어 사전 `glossary.md`와 결정 기록 `decisions.md`를 만들었다.

## 근거
- `kituv.py pip install ... -c lock-2022.txt` 결과: 15개 추가, 앱 패키지 변경 0개.
- `kituv.py pip check -p .venv` 결과: "All installed packages are compatible" (53개).
- 앱 패키지 판은 그대로다: django 4.0.10 · wagtail 2.16.3 · pillow 9.5.0.
- `pytest --version` 결과: 9.2.0.
- DB 조회 결과(기준 데이터): 페이지 31(전부 live), 이미지 37, 문서 0, Site 127.0.0.1:8000.
- features.yaml 검사 결과: ID 형식 위반 0, 중복 0, DOMAIN 불일치 0.

## 안 한 일 · 벗어난 일
- 테스트, 하네스, `pytest.ini`는 S1에서 만든다.
- pytest-django 4.14가 Django 4.0에서 실제로 도는지는 아직 확인하지 않았다. S1의 첫 테스트로 확인한다.

## 다음
S1 기능 고정. 들어가는 조건은 사람이 기능 ID 목록을 승인하는 것이다.

## 질문
1. 기능 ID 목록 36개를 이대로 승인하는가?
2. `F-LOC-003`(지금 영업 중 표시)은 현재 시각에 따라 결과가 바뀐다. 테스트에서 시각을 고정하는 방법을 정해야 한다.
3. `F-NAV-006`(사이드 메뉴·목차)은 실제로 쓰이는 화면이 없을 수 있다. S1에서 확인한 뒤 retired로 돌릴지 정해야 한다.
