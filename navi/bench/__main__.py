"""python -m navi.bench — 사용법은 navi/bench/__init__.py."""

from __future__ import annotations

import argparse
import asyncio
import dataclasses
import json
import sys
import tempfile
from datetime import UTC, datetime
from pathlib import Path

from navi.bench.checks import CODE_CHECKS, Judge
from navi.bench.report import failures, load_rows, summarize
from navi.bench.runner import git_commit, parse_target, run
from navi.bench.scenarios import DEFAULT_PATH, load_scenarios, select

ROOT = Path(__file__).parents[2]
DEFAULT_JUDGE = "anthropic:claude-haiku-4-5-20251001"


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="python -m navi.bench")
    sub = p.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("run", help="시나리오를 돌려 결과 파일을 남긴다")
    r.add_argument("--target", action="append", default=[],
                   help="vendor 또는 vendor:model (여러 번). 기본: config의 brain.vendor")
    r.add_argument("--only", action="append", default=[],
                   help="시나리오 id 접두(여러 번). 'guard'는 묶음, 'guard/crisis'는 하나")
    r.add_argument("--options", type=json.loads,
                   help="대상 모델 요청에 얹을 벤더 옵션 JSON(config brain.request_options를 덮는다). "
                        "예: '{\"thinking\": {\"type\": \"disabled\"}}' — --target에 +태그를 붙여 구분")
    r.add_argument("--repeat", type=int, default=3)
    r.add_argument("--card", default="navi.yaml", help="personas/ 아래 카드 파일")
    r.add_argument("--judge", default=DEFAULT_JUDGE, help="심판 vendor:model")
    r.add_argument("--no-judge", action="store_true", help="코드 판정만(심판 호출 없음)")
    r.add_argument("--interval", type=float, default=0.0,
                   help="응답 사이 쉬는 초 — gemini 무료 티어 분당 한도용")
    r.add_argument("--scenarios", type=Path, default=DEFAULT_PATH)
    r.add_argument("--out", type=Path, help="결과 JSONL. 기본: out/bench/<시각>.jsonl")
    r.add_argument("--by-scenario", action="store_true", help="표를 시나리오별로 쪼갠다")
    r.add_argument("--show-failures", action="store_true")

    s = sub.add_parser("report", help="결과 파일(여럿 가능)을 다시 집계한다")
    s.add_argument("files", nargs="+", type=Path)
    s.add_argument("--by-scenario", action="store_true")
    s.add_argument("--show-failures", action="store_true")
    return p


def _print_report(rows, by_scenario: bool, show_failures: bool) -> None:
    print(summarize(rows, by_scenario=by_scenario))
    if show_failures:
        print()
        print(failures(rows))


async def _run(args) -> int:
    from navi.brain import create_brain
    from navi.config import load_config
    from navi.persona import CharacterCard

    scenarios = select(load_scenarios(args.scenarios), args.only)
    with tempfile.TemporaryDirectory() as tmp:
        # DB는 열지 않는다 — Config가 경로를 요구할 뿐이라 임시 경로를 준다.
        config = load_config(ROOT, db_path=Path(tmp) / "bench.db")
    specs = args.target or [config.brain.vendor]
    targets = [parse_target(spec, config.brain.model_for) for spec in specs]
    if args.options is not None:
        # 대상 모델에만 얹는다 — 심판은 같은 config로 만들지만 모델이 다르면 옵션이 안 닿는다.
        options = {**config.brain.request_options, **{t.model: args.options for t in targets}}
        config = dataclasses.replace(
            config, brain=dataclasses.replace(config.brain, request_options=options))
    brains = [(t, create_brain(config, vendor=t.vendor)) for t in targets]

    judge = None
    needs_judge = any(c not in CODE_CHECKS for s in scenarios for c in s.checks)
    if needs_judge and not args.no_judge:
        jt = parse_target(args.judge, config.brain.model_for)
        judge = Judge(create_brain(config, vendor=jt.vendor), jt.model)  # 대상과 별도 인스턴스

    cache: dict[str, CharacterCard] = {}

    def cards(scenario):
        name = scenario.card or args.card
        if name not in cache:
            cache[name] = CharacterCard.load(ROOT / "personas" / name, root=ROOT)
        return cache[name]

    per_target = sum(args.repeat * (2 if s.kind == "feed" else 1) for s in scenarios)
    judged = sum(args.repeat * sum(c not in CODE_CHECKS for c in s.checks) for s in scenarios)
    print(f"대상 {len(targets)}개 × 응답 호출 {per_target}회"
          + (f" + 심판 {judged * len(targets)}회({judge.model})" if judge else "")
          + f" — 시나리오 {len(scenarios)}개, 반복 {args.repeat}", file=sys.stderr)

    out = args.out or ROOT / "out" / "bench" / f"{datetime.now(UTC):%Y%m%dT%H%M%SZ}.jsonl"

    def progress(row):
        mark = "오류" if "error" in row else "".join(
            {True: ".", False: "x", None: "?"}[v] for v in row["checks"].values())
        print(f"  {row['target']} {row['scenario']}#{row['rep']} {mark}", file=sys.stderr)

    rows = await run(targets=brains, scenarios=scenarios, cards=cards, config=config,
                     repeat=args.repeat, judge=judge, out_path=out, commit=git_commit(ROOT),
                     interval=args.interval, on_row=progress)
    print(f"결과: {out}", file=sys.stderr)
    _print_report(rows, args.by_scenario, args.show_failures)
    return 0


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if args.cmd == "report":
        _print_report(load_rows(args.files), args.by_scenario, args.show_failures)
        return 0
    return asyncio.run(_run(args))


if __name__ == "__main__":
    sys.exit(main())
