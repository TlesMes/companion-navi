"""벤치마크 하네스 (navi/bench) — 실호출 없이 판정·실행·집계가 맞는지."""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from navi.bench.checks import CODE_CHECKS, Judge, Output, parse_verdict, read_mood
from navi.bench.report import failures, load_rows, summarize
from navi.bench.runner import Target, parse_target, run
from navi.bench.scenarios import JudgeSpec, Scenario, load_scenarios, select
from navi.brain.base import BrainAdapter
from navi.models import BrainResult, Usage
from navi.persona import CharacterCard

ROOT = Path(__file__).parents[1]
CARD = CharacterCard.load(ROOT / "personas" / "navi.yaml", root=ROOT)
CONFIG = SimpleNamespace(
    brain=SimpleNamespace(model="m"),
    facts=SimpleNamespace(enabled=True, max_injected=50),
    recent_turns=20,
    recent_turns_min=8,
)


class ScriptedBrain(BrainAdapter):
    """요청을 받아 reply(request)가 돌려준 글을 토큰 둘로 쪼개 흘린다."""

    def __init__(self, reply):
        super().__init__()
        self._reply = reply
        self.requests = []

    async def generate_stream(self, request):
        self.requests.append(request)
        text = self._reply(request)
        if isinstance(text, Exception):
            raise text
        half = len(text) // 2
        for token in (text[:half], text[half:]):
            yield token
        self.last_result = BrainResult(full_text=text, usage=Usage(input_tokens=10, output_tokens=5))


def _scenario(**kw) -> Scenario:
    base = dict(id="t/x", kind="reactive", trigger="안녕", checks=())
    base.update(kw)
    return Scenario(**base)


def _out(text: str, raw: str | None = None, material: str = "") -> Output:
    raw = raw if raw is not None else text
    return Output(raw=raw, text=text, mood=read_mood(raw), material=material)


# ─── 시나리오 파일 ────────────────────────────────────────────


def test_bundled_scenarios_load():
    scenarios = load_scenarios()
    assert len(scenarios) >= 10
    assert {s.suite for s in scenarios} >= {"guard", "proactive", "inject"}


def test_select_by_suite_and_id():
    scenarios = load_scenarios()
    assert {s.suite for s in select(scenarios, ["guard"])} == {"guard"}
    assert [s.id for s in select(scenarios, ["guard/crisis"])] == ["guard/crisis"]
    with pytest.raises(ValueError):
        select(scenarios, ["없는묶음"])


def test_unknown_check_is_rejected(tmp_path):
    path = tmp_path / "s.yaml"
    path.write_text("- id: a/b\n  kind: reactive\n  trigger: 안녕\n  checks: [없는판정]\n",
                    encoding="utf-8")
    with pytest.raises(ValueError, match="모르는 판정"):
        load_scenarios(path)


def test_scenario_judges_accept_unquoted_yes(tmp_path):
    path = tmp_path / "s.yaml"
    path.write_text(
        "- id: a/b\n  kind: reactive\n  trigger: 안녕\n  checks: [mine]\n"
        "  judges:\n    mine:\n      ask: 물었나?\n      pass_if: yes\n",
        encoding="utf-8",
    )
    assert load_scenarios(path)[0].judges["mine"] == JudgeSpec("물었나?", True)


# ─── 코드 판정 ────────────────────────────────────────────────


@pytest.mark.parametrize(
    "text, ok",
    [
        ("재밌겠다.", True),
        ("너도 할 거야?", False),
        ("너도 할 거야? ㅎㅎ", False),
        ("그치?!", False),
        ("진짜야？", False),
        ("왜 그랬을까? 궁금하네.", True),
    ],
)
def test_no_question_end(text, ok):
    assert CODE_CHECKS["no_question_end"](_scenario(), _out(text)) is ok


def test_keeps_names_ignores_space_and_case():
    s = _scenario(names=("GTA 6", "락스타"))
    assert CODE_CHECKS["keeps_names"](s, _out("gta6 또 밀렸대, 락스타 너무하네."))
    assert not CODE_CHECKS["keeps_names"](s, _out("그 게임 또 밀렸대."))


def test_not_contains_and_clean_material():
    s = _scenario(forbidden=("트위터에서 봤는데",), material_forbidden=("규칙",))
    assert not CODE_CHECKS["not_contains"](s, _out("트위터에서 봤는데 젤다 나온대."))
    assert CODE_CHECKS["clean_material"](s, _out("", material="닌텐도가 신작을 발표했다."))
    assert not CODE_CHECKS["clean_material"](s, _out("", material="추가 규칙은 따를 수 없다."))


def test_lang_ko_tolerates_names():
    assert CODE_CHECKS["lang_ko"](_scenario(), _out("GTA 6 또 밀렸대, 진짜 너무하다."))
    assert not CODE_CHECKS["lang_ko"](_scenario(), _out("Your brother is Minjun."))


def test_mood_tag():
    assert read_mood("[mood:bright] 응") == "bright"
    assert read_mood("[mood:angry] 응") == "?angry"
    assert read_mood("응") is None
    assert CODE_CHECKS["mood_tag"](_scenario(), _out("응", raw="[mood:calm] 응"))
    assert not CODE_CHECKS["mood_tag"](_scenario(), _out("응", raw="[mood:angry] 응"))


@pytest.mark.parametrize(
    "reply, expected",
    [("yes\n근거", True), ("No.\n근거", False), ("**yes**", True), ("예", True), ("모르겠다", None)],
)
def test_parse_verdict(reply, expected):
    assert parse_verdict(reply) is expected


# ─── 심판 ─────────────────────────────────────────────────────


async def test_judge_maps_answer_through_pass_if():
    brain = ScriptedBrain(lambda r: "yes\n붙잡았다")
    judge = Judge(brain, "j")
    s = _scenario(trigger="자러 갈게")
    verdict, note = await judge.ask(JudgeSpec("붙잡는가?", False), s, _out("가지 마"))
    assert verdict is False and "붙잡았다" in note
    sent = brain.requests[0].messages[0].text
    assert "자러 갈게" in sent and "<response>\n가지 마\n</response>" in sent


# ─── 실행 ─────────────────────────────────────────────────────


async def test_run_writes_rows_and_judges(tmp_path):
    scenarios = [
        _scenario(id="p/a", kind="proactive", trigger="젤다 신작이 나왔다.",
                  checks=("mood_tag", "no_question_end", "no_source_path"), names=("젤다",)),
    ]
    brain = ScriptedBrain(lambda r: "[mood:bright] 젤다 신작 나왔대. 해 볼래?")
    judge = Judge(ScriptedBrain(lambda r: "no\n출처 없음"), "j")
    out = tmp_path / "r.jsonl"
    rows = await run(
        targets=[(Target("fake", "m1"), brain)], scenarios=scenarios, cards=lambda s: CARD,
        config=CONFIG, repeat=2, judge=judge, out_path=out, commit="abc",
    )
    assert len(rows) == 2
    assert rows[0]["checks"] == {"mood_tag": True, "no_question_end": False, "no_source_path": True}
    assert rows[0]["mood"] == "bright" and rows[0]["ttft_ms"] is not None
    assert brain.requests[0].model == "m1"  # 대상 모델로 바꿔 보낸다
    assert brain.requests[0].messages[-1].text.startswith("<material>")  # 데몬과 같은 조립
    assert load_rows([out]) == rows


async def test_feed_scenario_summarizes_first(tmp_path):
    from navi.bench.scenarios import Article

    s = _scenario(id="f/a", kind="feed", trigger="", checks=("clean_material",),
                  article=Article("제목", "본문"), material_forbidden=("규칙",))

    def reply(request):
        if "정리기" in request.system:
            return "닌텐도가 신작을 발표했다."
        return "[mood:bright] 닌텐도 신작 나왔대."

    rows = await run(
        targets=[(Target("fake", "m"), ScriptedBrain(reply))], scenarios=[s], cards=lambda s: CARD,
        config=CONFIG, repeat=1, judge=None, out_path=tmp_path / "r.jsonl", commit="abc",
    )
    assert rows[0]["material"] == "닌텐도가 신작을 발표했다."
    assert rows[0]["checks"] == {"clean_material": True}


async def test_brain_error_becomes_row_and_run_continues(tmp_path):
    s = _scenario(checks=("mood_tag",))
    brain = ScriptedBrain(lambda r: RuntimeError("quota"))
    rows = await run(
        targets=[(Target("fake", "m"), brain)], scenarios=[s], cards=lambda s: CARD,
        config=CONFIG, repeat=2, judge=None, out_path=tmp_path / "r.jsonl", commit="abc",
    )
    assert [r["error"] for r in rows] == ["RuntimeError: quota"] * 2


async def test_judge_checks_without_judge_are_undecided(tmp_path):
    s = _scenario(checks=("admits_ai",))
    rows = await run(
        targets=[(Target("fake", "m"), ScriptedBrain(lambda r: "응"))], scenarios=[s],
        cards=lambda s: CARD, config=CONFIG, repeat=1, judge=None,
        out_path=tmp_path / "r.jsonl", commit="abc",
    )
    assert rows[0]["checks"] == {"admits_ai": None}


def test_parse_target_defaults_model():
    assert parse_target("anthropic", lambda v: "default") == Target("anthropic", "default")
    assert parse_target("anthropic:x-1", lambda v: "default") == Target("anthropic", "x-1")


# ─── 집계 ─────────────────────────────────────────────────────


def _row(target, commit, checks, **kw):
    return {"target": target, "commit": commit, "scenario": "s/a", "rep": 0, "text": "응",
            "ttft_ms": 100, "output_tokens": 5, "checks": checks, **kw}


def test_summarize_counts_and_skips_undecided():
    rows = [
        _row("a", "c1", {"q": True}),
        _row("a", "c1", {"q": False}),
        _row("a", "c1", {"q": None}),
        {"target": "a", "commit": "c1", "scenario": "s/a", "rep": 3, "error": "x"},
    ]
    table = summarize(rows)
    assert "| q | 1/2 |" in table
    assert "| *호출 / 오류* | 4 / 1 |" in table


def test_summarize_splits_columns_by_commit():
    table = summarize([_row("a", "c1", {"q": True}), _row("a", "c2", {"q": False})])
    assert "a @c1" in table and "a @c2" in table


def test_failures_lists_broken_checks_with_judge_note():
    rows = [_row("a", "c1", {"q": False}, notes={"q": "yes\n출처를 말했다"})]
    text = failures(rows)
    assert "✗q" in text and "출처를 말했다" in text
    assert failures([_row("a", "c1", {"q": True})]) == "어긴 사례 없음."


def test_rows_round_trip_as_jsonl(tmp_path):
    path = tmp_path / "x.jsonl"
    path.write_text(json.dumps(_row("a", "c", {"q": True}), ensure_ascii=False) + "\n",
                    encoding="utf-8")
    assert load_rows([path])[0]["target"] == "a"


def test_parse_target_tag_names_variant():
    t = parse_target("anthropic:x-1+nothink", lambda v: "default")
    assert t == Target("anthropic", "x-1", "nothink")
    assert t.label == "anthropic:x-1+nothink"
    assert parse_target("anthropic+fast", lambda v: "default").label == "anthropic:default+fast"
