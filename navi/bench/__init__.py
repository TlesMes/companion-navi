"""두뇌·프롬프트 벤치마크 하네스 (design/extensions.md X8, checklist H5).

같은 시나리오를 여러 두뇌로 여러 번 돌려 규칙 위반을 세고 표로 낸다. 지금까지는 판단마다
측정 스크립트를 새로 짜고 4~40건을 눈으로 셌다(B6 두뇌 비교, 선제 프레임 순서, 가드레일).
같은 프롬프트도 돌릴 때마다 답이 달라서 그 표본으로는 차이와 잡음을 가르기 어려웠다.

    python -m navi.bench run --target anthropic --target gemini --repeat 5
    python -m navi.bench run --only guard --show-failures
    python -m navi.bench run --target anthropic:claude-sonnet-5-5 --only proactive
    python -m navi.bench run --target anthropic:claude-haiku-5-5+nothink         --options '{"thinking": {"type": "disabled"}}'      # 같은 모델, 요청 옵션만 바꿔
    python -m navi.bench report out/bench/a.jsonl out/bench/b.jsonl

- 시나리오: scenarios.yaml / 판정: checks.py / 실행: runner.py / 집계: report.py
- 요청은 데몬과 같은 Conductor가 조립한다 — 카드·프레임·가드레일을 고치면 그대로 반영된다.
- 프롬프트 버전 비교는 커밋을 바꿔 두 번 돌리고 report에 두 파일을 넘긴다(열이 커밋별로 갈린다).
- 실호출이다. 시작할 때 호출 수를 찍는다. 결과는 out/bench/(gitignore).
- 키는 .env(ANTHROPIC_API_KEY / GEMINI_API_KEY). 심판 기본값은 Haiku.
"""
