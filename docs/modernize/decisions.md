# 결정 기록

한 줄에 하나. 지우지 않는다. 뒤집을 때는 새 줄을 쓴다. 형식: `날짜 · 결정 · 이유 · 누가`

- 2026-12-15 · 규칙 원본은 `AGENTS.md`, `CLAUDE.md`는 그것을 불러오기만 한다 · 규칙을 한 곳에서 관리 · 사람
- 2026-12-15 · 테스트 도구(pytest, pytest-django, pytest-playwright, playwright, pyyaml)를 레거시 `.venv`에 추가한다. 앱 패키지는 `..\setup\lock-2022.txt` 제약으로 판을 고정한다 · 레거시에서 기준값을 얻으려면 같은 환경에서 테스트가 돌아야 한다 · 사람 승인
- 2026-12-15 · DOMAIN 13개, TYPE 5개(FUNC·INT·E2E·VIS·REG)를 용어 사전으로 확정 · `glossary.md` · 사람 승인
- 2026-12-15 · 테스트 도구 판을 `requirements/test.txt`에 고정한다(pytest 9.2.0, pytest-django 4.14.0, pytest-playwright 0.10.0, playwright 1.65.3, pyyaml 6.0.4) · 레거시와 목표에서 같은 테스트 도구를 쓰기 위해 · 에이전트
- 2026-12-15 · 기능 ID 36개(`features.yaml` v1) 승인 — S0 나오는 조건 충족 · S0 보고 · 사람 승인
- 2026-12-15 · F-LOC-003은 time-machine(3.5.1)으로 시각을 영업시간 안·밖 두 시점에 고정해 검사한다. 앱 코드는 바꾸지 않는다 · 현재 시각에 따라 결과가 바뀐다 · 사람 승인
- 2026-12-15 · F-NAV-006은 S1에서 쓰이는 화면이 없다고 확인되면 retired로 돌린다(확인 결과는 S1 보고서에) · 유저가 볼 수 없는 기능 · 사람 승인
