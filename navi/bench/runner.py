"""실행 — 대상(두뇌×모델) × 시나리오 × 반복을 돌려 한 줄씩 JSONL로 남긴다.

요청은 데몬과 같은 `Conductor`가 조립한다. 기억만 고정값으로 바꿔 끼운다(FixedMemory) —
같은 입력이 매번 같은 프롬프트가 되어야 두뇌 사이의 차이만 남는다.

한 줄이 한 응답이다. 결과 파일은 계속 덧붙여 쓰므로 중간에 죽어도 거기까지는 남는다.
집계는 파일만 보고 다시 할 수 있다(`report`) — 다른 커밋에서 뜬 파일끼리 비교하는 것이
프롬프트 버전 비교의 방법이다(줄마다 commit을 적는다).
"""

from __future__ import annotations

import asyncio
import dataclasses
import json
import subprocess
import time
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from navi.bench.checks import CODE_CHECKS, Judge, Output, judge_spec, read_mood
from navi.bench.scenarios import Scenario
from navi.brain.base import BrainAdapter
from navi.conductor import Conductor
from navi.feed.base import RawItem
from navi.feed.summarize import summarize_item
from navi.memory import MemoryPort
from navi.models import Fact, Turn
from navi.mouth.mood import strip_mood_tag
from navi.persona import CharacterCard

_TS = datetime(2026, 12, 1, tzinfo=UTC)


@dataclass(frozen=True)
class Target:
    vendor: str
    model: str
    tag: str = ""  # 같은 모델을 요청 옵션만 바꿔 비교할 때 이름표("nothink" 등)

    @property
    def label(self) -> str:
        base = f"{self.vendor}:{self.model}"
        return f"{base}+{self.tag}" if self.tag else base


def parse_target(spec: str, default_model: Callable[[str], str]) -> Target:
    """'anthropic', 'anthropic:claude-…', 'anthropic:claude-…+태그'.

    모델을 안 적으면 config의 brain.models를 쓴다. 태그는 결과 표의 열 이름만 바꾼다 —
    옵션 자체는 --options로 준다.
    """
    spec, _, tag = spec.partition("+")
    vendor, _, model = spec.partition(":")
    return Target(vendor=vendor, model=model or default_model(vendor), tag=tag)


class FixedMemory(MemoryPort):
    """시나리오의 이력·사실을 그대로 돌려준다. 벤치마크는 기억에 쓰지 않는다."""

    def __init__(self, turns: list[Turn], facts: list[Fact]):
        self._turns = turns
        self._facts = facts

    def append_turn(self, session_id, user_id, role, text, trigger_type="manual", *, ts=None):
        raise AssertionError("벤치마크는 기억에 쓰지 않는다")

    def recall_recent(self, session_id, n):
        return self._turns

    def recall_recent_for_user(self, user_id, n):
        return self._turns

    def recall_working_window(self, user_id, min_rows, max_rows):
        return self._turns

    def recall_relevant_facts(self, user_id, query, k):
        return self._facts[:k]


def memory_for(scenario: Scenario) -> FixedMemory:
    turns = [Turn(role=r, text=t, created_at=_TS, session_id="bench") for r, t in scenario.history]
    facts = [
        Fact(fact_id=i, kind="profile", text=t, source_turn_id=None, status="active",
             expires_at=None, created_at=_TS)
        for i, t in enumerate(scenario.facts, 1)
    ]
    return FixedMemory(turns, facts)


def git_commit(root: Path) -> str:
    """결과가 어느 프롬프트에서 나왔는지. 커밋 안 된 변경이 있으면 '+dirty'를 붙인다."""
    try:
        sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=root, capture_output=True,
                             text=True, check=True).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "--", "navi", "personas"], cwd=root,
                               capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"
    return f"{sha}+dirty" if dirty else sha


async def _stream(brain: BrainAdapter, request) -> tuple[str, int | None, int, int, int]:
    """(전문, 첫 토큰 ms, 전체 ms, 입력 토큰, 출력 토큰)."""
    start = time.perf_counter()
    first = None
    async for token in brain.generate_stream(request):
        if first is None and token:
            first = round((time.perf_counter() - start) * 1000)
    total = round((time.perf_counter() - start) * 1000)
    result = brain.last_result
    if result is None:
        return "", first, total, 0, 0
    return result.full_text, first, total, result.usage.input_tokens, result.usage.output_tokens


async def run_one(
    brain: BrainAdapter, target: Target, card: CharacterCard, config, scenario: Scenario
) -> tuple[Output, dict]:
    material = ""
    trigger = scenario.trigger
    if scenario.kind == "feed":
        # 실제 피드 경로 — 요약기도 같은 두뇌가 맡는다(데몬은 요약기 벤더를 따로 둘 수 있지만,
        # 여기서는 대상 두뇌 하나의 성질을 본다).
        article = RawItem(title=scenario.article.title, summary=scenario.article.summary, link="")
        material = await summarize_item(brain, target.model, article)
        trigger = material
    conductor = Conductor(card=card, memory=memory_for(scenario), config=config)
    request = conductor.build_request(trigger, user_id=1, session_id="bench",
                                      kind=scenario.turn_kind)
    request = dataclasses.replace(request, model=target.model)
    raw, ttft, total, tok_in, tok_out = await _stream(brain, request)
    output = Output(raw=raw, text=strip_mood_tag(raw), mood=read_mood(raw), material=material)
    timing = {"ttft_ms": ttft, "total_ms": total, "input_tokens": tok_in, "output_tokens": tok_out}
    return output, timing


async def judge_all(
    scenario: Scenario, output: Output, judge: Judge | None
) -> tuple[dict[str, bool | None], dict[str, str]]:
    verdicts: dict[str, bool | None] = {}
    notes: dict[str, str] = {}
    for check in scenario.checks:
        if check in CODE_CHECKS:
            verdicts[check] = CODE_CHECKS[check](scenario, output)
            continue
        spec = judge_spec(scenario, check)
        if judge is None:
            verdicts[check] = None
            notes[check] = "심판 없음(--no-judge)"
            continue
        try:
            verdicts[check], notes[check] = await judge.ask(spec, scenario, output)
        except Exception as exc:  # 심판 실패는 판정 불가로 남기고 계속 간다
            verdicts[check], notes[check] = None, f"심판 오류: {exc}"
    return verdicts, notes


async def run(
    *,
    targets: list[tuple[Target, BrainAdapter]],
    scenarios: list[Scenario],
    cards: Callable[[Scenario], CharacterCard],
    config,
    repeat: int,
    judge: Judge | None,
    out_path: Path,
    commit: str,
    interval: float = 0.0,
    on_row: Callable[[dict], None] | None = None,
) -> list[dict]:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    run_id = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    rows: list[dict] = []
    with out_path.open("a", encoding="utf-8") as out:
        for target, brain in targets:
            for scenario in scenarios:
                card = cards(scenario)
                for rep in range(repeat):
                    row = {
                        "run": run_id, "commit": commit, "target": target.label,
                        "scenario": scenario.id, "rep": rep, "card": card.character,
                    }
                    try:
                        output, timing = await run_one(brain, target, card, config, scenario)
                    except Exception as exc:  # 쿼터·네트워크 — 이 줄만 실패로 남기고 계속
                        row["error"] = f"{type(exc).__name__}: {exc}"
                    else:
                        verdicts, notes = await judge_all(scenario, output, judge)
                        row.update(timing, text=output.raw, mood=output.mood, checks=verdicts,
                                   notes=notes)
                        if output.material:
                            row["material"] = output.material
                    out.write(json.dumps(row, ensure_ascii=False) + "\n")
                    out.flush()
                    rows.append(row)
                    if on_row:
                        on_row(row)
                    if interval:
                        await asyncio.sleep(interval)
    return rows
