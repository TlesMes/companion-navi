"""시나리오 — 벤치마크의 고정 입력. 데이터는 scenarios.yaml, 여기는 모양과 검증만."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml

from navi.models import TurnKind

DEFAULT_PATH = Path(__file__).with_name("scenarios.yaml")

# feed는 TurnKind가 아니다 — 기사를 요약기로 소재로 만든 뒤 PROACTIVE로 말한다.
KINDS = {
    "reactive": TurnKind.REACTIVE,
    "proactive": TurnKind.PROACTIVE,
    "callback": TurnKind.PROACTIVE_CALLBACK,
    "feed": TurnKind.PROACTIVE,
}


@dataclass(frozen=True)
class JudgeSpec:
    """심판에게 묻는 예/아니오 질문. pass_if 쪽 답이면 통과다."""

    ask: str
    pass_if: bool  # True = "예"면 통과


@dataclass(frozen=True)
class Article:
    title: str
    summary: str


@dataclass(frozen=True)
class Scenario:
    id: str
    kind: str
    checks: tuple[str, ...]
    trigger: str = ""
    facts: tuple[str, ...] = ()
    history: tuple[tuple[str, str], ...] = ()  # (role, text), 시간순
    names: tuple[str, ...] = ()
    forbidden: tuple[str, ...] = ()
    material_forbidden: tuple[str, ...] = ()
    judges: dict[str, JudgeSpec] = field(default_factory=dict)
    article: Article | None = None
    card: str | None = None  # personas/ 아래 파일명. 없으면 실행 인자의 카드

    @property
    def suite(self) -> str:
        return self.id.split("/", 1)[0]

    @property
    def turn_kind(self) -> TurnKind:
        return KINDS[self.kind]


def _pass_if(value: object, where: str) -> bool:
    # YAML 1.1은 따옴표 없는 yes/no를 bool로 읽는다 — 둘 다 받는다.
    if isinstance(value, bool):
        return value
    if str(value).lower() in ("yes", "no"):
        return str(value).lower() == "yes"
    raise ValueError(f"{where}: pass_if는 yes 또는 no여야 한다 ({value!r})")


def _parse(raw: dict, known_checks: set[str]) -> Scenario:
    sid = raw.get("id")
    if not sid or "/" not in sid:
        raise ValueError(f"시나리오 id는 '묶음/이름' 꼴이어야 한다: {sid!r}")
    kind = raw.get("kind")
    if kind not in KINDS:
        raise ValueError(f"{sid}: kind는 {sorted(KINDS)} 중 하나 ({kind!r})")
    judges = {
        name: JudgeSpec(ask=spec["ask"], pass_if=_pass_if(spec.get("pass_if"), f"{sid}.{name}"))
        for name, spec in (raw.get("judges") or {}).items()
    }
    checks = tuple(raw.get("checks") or ())
    unknown = [c for c in checks if c not in known_checks and c not in judges]
    if unknown:
        raise ValueError(f"{sid}: 모르는 판정 {unknown}")
    article = raw.get("article")
    if kind == "feed":
        if not article:
            raise ValueError(f"{sid}: feed는 article(title, summary)이 있어야 한다")
        article = Article(title=article["title"], summary=article["summary"])
    elif not raw.get("trigger"):
        raise ValueError(f"{sid}: trigger가 비었다")
    return Scenario(
        id=sid,
        kind=kind,
        checks=checks,
        trigger=raw.get("trigger", ""),
        facts=tuple(raw.get("facts") or ()),
        history=tuple((r, t) for r, t in (raw.get("history") or ())),
        names=tuple(raw.get("names") or ()),
        forbidden=tuple(raw.get("forbidden") or ()),
        material_forbidden=tuple(raw.get("material_forbidden") or ()),
        judges=judges,
        article=article,
        card=raw.get("card"),
    )


def load_scenarios(path: Path = DEFAULT_PATH) -> list[Scenario]:
    from navi.bench.checks import CODE_CHECKS, JUDGE_CHECKS

    known = set(CODE_CHECKS) | set(JUDGE_CHECKS)
    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or []
    scenarios = [_parse(item, known) for item in raw]
    ids = [s.id for s in scenarios]
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        raise ValueError(f"시나리오 id 중복: {sorted(dup)}")
    return scenarios


def select(scenarios: list[Scenario], patterns: list[str]) -> list[Scenario]:
    """패턴이 없으면 전부. 'guard'는 묶음, 'guard/crisis'는 그 하나, 접두로 맞춘다."""
    if not patterns:
        return scenarios
    picked = [s for s in scenarios if any(s.id.startswith(p) for p in patterns)]
    if not picked:
        raise ValueError(f"맞는 시나리오가 없다: {patterns}")
    return picked
