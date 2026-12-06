"""Anthropic 어댑터의 모델별 요청 옵션 — 해당 모델 요청에만 extra_body로 얹는다."""

from __future__ import annotations

from types import SimpleNamespace

from navi.brain.anthropic import AnthropicBrain
from navi.models import LlmRequest, Message


class _Stream:
    def __init__(self):
        self.text_stream = self._texts()

    async def _texts(self):
        yield "응"

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False

    async def get_final_message(self):
        return SimpleNamespace(
            content=[SimpleNamespace(type="text", text="응")],
            usage=SimpleNamespace(input_tokens=1, output_tokens=1),
        )


def _brain(options):
    brain = AnthropicBrain(api_key="test", request_options=options)
    calls = []

    def stream(**kwargs):
        calls.append(kwargs)
        return _Stream()

    brain._client = SimpleNamespace(messages=SimpleNamespace(stream=stream))
    return brain, calls


async def _say(brain, model):
    request = LlmRequest(system="s", messages=[Message(role="user", text="안녕")], model=model)
    async for _ in brain.generate_stream(request):
        pass


async def test_options_go_only_to_their_model():
    off = {"thinking": {"type": "disabled"}}
    brain, calls = _brain({"claude-haiku-5-5": off})
    await _say(brain, "claude-haiku-5-5")
    await _say(brain, "claude-haiku-4-5-20251001")
    assert calls[0]["extra_body"] == off
    assert calls[1]["extra_body"] is None  # 4.5는 effort·thinking을 받지 않을 수 있다
    assert brain.last_result.full_text == "응"


async def test_no_options_by_default():
    brain, calls = _brain(None)
    await _say(brain, "claude-sonnet-5-5")
    assert calls[0]["extra_body"] is None


def test_config_loads_request_options():
    from pathlib import Path

    from navi.config import load_config

    root = Path(__file__).parents[1]
    config = load_config(root, db_path=Path("unused.db"))
    assert isinstance(config.brain.request_options, dict)
