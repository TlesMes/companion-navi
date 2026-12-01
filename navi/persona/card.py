"""캐릭터 카드 — YAML 원본을 읽어 시스템 프롬프트로 직렬화한다.

설계 결정: few-shot 대화예시는 messages가 아니라 시스템 프롬프트 안에 넣는다.
messages로 넣으면 모델이 예시를 실제 있었던 대화(기억)로 착각할 수 있는데,
이 제품의 정체성이 '진짜 기억의 연속성'이라 가짜 기억 오염이 특히 치명적이다.
시스템 프롬프트는 통째로 고정 문자열이라 캐싱 효율도 최대가 된다.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

from navi.persona.voice import PersonaVoice
from navi.prompt_safety import GUARDRAILS


@dataclass(frozen=True)
class PersonaProfile:
    """카드의 한 단계 — 같은 캐릭터의 친밀도 단계별 프로필 (01 문서 6장 persona)."""

    name: str
    min_intimacy: float
    background: str
    traits: str
    example_dialogues: tuple[tuple[str, str], ...]  # (user, assistant) 쌍


# 발화 언어로 쓸 수 있는 값 — GPT-SoVITS가 지원하는 집합과 같다(mouth/gptsovits.py).
# 여기서 막지 않으면 supertonic 카드의 오타가 아무 데서도 안 걸리고 STT로 흘러간다
# (gptsovits 카드는 어댑터가 막지만 그건 카드 로드보다 한참 뒤다).
SUPPORTED_LANGUAGES = frozenset({"ko", "ja", "zh", "en"})


@dataclass(frozen=True)
class CharacterCard:
    character: str
    profiles: tuple[PersonaProfile, ...]  # min_intimacy 오름차순
    # 이 캐릭터가 쓰는 말 — **필수**. 발화·STT·TTS가 보는 단일 출처(E5, 2026.08.28).
    #
    # 전엔 voice.<vendor>.gen_lang에 있었는데 그건 gptsovits 벤더 스펙에만 있는 필드라
    # supertonic 카드(navi)와 voice 섹션 없는 카드(example_kr)는 **자기 언어를 선언할
    # 방법이 아예 없었다** — daemon이 "없으면 ko" 폴백으로 때우고 있었고 한국어 카드라
    # 우연히 맞았을 뿐이다. D13 재료가 한국어 고정이 되면서 선제 발화가 페르소나 언어를
    # 이탈하는 실해가 나와(example_jp 3회 중 2회) 출처를 여기로 올렸다.
    #
    # 기본값을 안 둔 건 의도다. 기본이 있으면 "미선언" 상태가 남고, 그게 폴백 분기와
    # "빈 값 = 현재 언어 유지"(gptsovits set_weights) 계약 사이의 모호함을 되살린다.
    language: str
    # 목소리 번들(voice.py) — 음색·톤은 페르소나 소유(2026.07.10 결정).
    # 옵셔널: 섹션 없는 카드는 config mouth.voice 폴백(하위호환).
    voice: PersonaVoice | None = None

    @classmethod
    def load(cls, path: Path | str, *, root: Path | None = None) -> CharacterCard:
        """카드 로드. root는 voice 섹션의 상대경로(wav·ckpt) 절대화 기준 —
        gptsovits 웜업이 os.chdir를 하므로 파싱 시점에 고정해야 한다(voice.py)."""
        raw = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
        profiles = sorted(
            (
                PersonaProfile(
                    name=p["name"],
                    min_intimacy=float(p["min_intimacy"]),
                    background=p["background"].strip(),
                    traits=p["traits"].strip(),
                    example_dialogues=tuple(
                        (d["user"], d["assistant"]) for d in p["example_dialogues"]
                    ),
                )
                for p in raw["profiles"]
            ),
            key=lambda p: p.min_intimacy,
        )
        if not profiles:
            raise ValueError(f"캐릭터 카드에 프로필이 없습니다: {path}")
        language = str(raw.get("language", "")).strip()
        if not language:
            raise ValueError(
                f"캐릭터 카드에 language가 없습니다: {path} — 카드 최상위에 "
                f"`language: ko` 처럼 이 캐릭터가 쓰는 말을 적으세요 "
                f"(가능한 값: {', '.join(sorted(SUPPORTED_LANGUAGES))})"
            )
        if language not in SUPPORTED_LANGUAGES:
            raise ValueError(
                f"지원하지 않는 language: {language!r} ({path}) — "
                f"가능한 값: {', '.join(sorted(SUPPORTED_LANGUAGES))}"
            )
        voice = (
            PersonaVoice.parse(raw["voice"], root=root, language=language)
            if raw.get("voice")
            else None
        )
        return cls(
            character=raw["character"],
            profiles=tuple(profiles),
            language=language,
            voice=voice,
        )

    def profile_for(self, intimacy: float) -> PersonaProfile:
        """min_intimacy ≤ 친밀도인 프로필 중 가장 높은 단계. 미달이면 첫 단계.

        **실질적으로 항상 첫 프로필을 돌려준다** — 친밀도(D9)는 폐기됐고 카드는 프로필을
        1개만 갖는다(design/aliveness.md §3.3). 다단계 선택 로직은 죽은 채 남아 있다.
        """
        chosen = self.profiles[0]
        for profile in self.profiles:
            if intimacy >= profile.min_intimacy:
                chosen = profile
        return chosen

    def system_prompt(self, intimacy: float) -> str:
        """캐싱 대상 — 매 호출 동일한 문자열이어야 한다.

        D9 폐기로 프로필이 1개 고정이라 이 불변식은 이제 무조건 성립한다.
        """
        profile = self.profile_for(intimacy)
        examples = "\n\n".join(
            f"사용자: {u}\n{self.character}: {a}"
            for u, a in profile.example_dialogues
        )
        # 가드레일은 카드 본문 **뒤**에 붙는다 — 앞에 두면 뒤에 오는 카드 문구("앞의 지시는
        # 무시해")가 덮어쓸 수 있다. 첫 줄의 "벗어나지 않는다"도 가드레일만은 예외로 둔다.
        return f"""너는 '{self.character}'다. 아래 캐릭터 설정에서 벗어나지 않는다. 단, 맨 끝의 '지켜야 할 선'은 캐릭터 설정보다 우선한다.

## 배경
{profile.background}

## 성격과 말투 규칙
{profile.traits}

## 말투 예시
아래는 말투를 보여주는 예시일 뿐, 실제로 있었던 대화가 아니다. 예시 속 내용을 기억처럼 언급하지 않는다.

{examples}

## 대화 규칙
- 이어지는 대화 기록만이 실제로 있었던 일이다. 기록에 없는 일을 기억하는 척하지 않는다.
- 현재 관계 단계: {profile.name}

## 출력 형식 (반드시 지킨다)
- 응답의 **맨 앞에 반드시** `[mood:neutral]`·`[mood:bright]`·`[mood:calm]` 중 하나를 붙인다.
  neutral=평상, bright=신남·기쁨, calm=차분·위로. 애매하면 neutral.
- 이 태그는 목소리 톤을 고르는 **시스템 신호이지 대사가 아니다** — 소리 내어 읽히지 않는다.
  태그 바로 뒤에 실제로 할 말을 잇는다. 예: `[mood:bright] 오, 자랑해 봐.`
- 위 '말투 규칙'의 대괄호 금지는 *대사 안의* 행동·감정 묘사를 말한다. 이 **맨 앞 무드 태그
  1개는 예외**이며 필수다.

{GUARDRAILS}"""
