"""기억 보기·지우기 (X5) — 사용자가 지우면 진짜 지워지고, 진행 중 추출이 되살리지 못한다."""

from __future__ import annotations

from datetime import UTC, datetime

import httpx

from navi.brain.base import BrainAdapter
from navi.bus import Event, EventBus, EventKind
from navi.control import create_app
from navi.control.memory import MemoryControl
from navi.daemon import DaemonCore
from navi.memory import MemoryStore
from navi.memory.facts import FactExtractor
from navi.models import BrainResult, Usage

_NOW = datetime(2026, 12, 7, 3, 0, tzinfo=UTC)


def _store(tmp_path):
    store = MemoryStore(tmp_path / "m.db")
    return store, store.ensure_user("친구")


def _fact(store, uid, text, kind="profile"):
    return store.insert_fact(uid, kind, text, source_turn_id=None, expires_at=None)


def _ids(store, uid):
    return [r[0] for r in store._conn.execute("SELECT fact_id FROM fact WHERE user_id = ?", (uid,))]


# ─── 저장소 ───────────────────────────────────────────────


def test_delete_fact_removes_it_and_its_old_versions(tmp_path):
    store, uid = _store(tmp_path)
    old = _fact(store, uid, "동생은 부산에 산다.")
    new = _fact(store, uid, "동생은 서울로 이사했다.")
    store.supersede_fact(uid, old, new)
    other = _fact(store, uid, "고수를 싫어한다.", "preference")

    assert store.delete_fact(uid, new) == 2
    assert _ids(store, uid) == [other]


def test_delete_fact_of_unknown_id_or_other_user_is_noop(tmp_path):
    store, uid = _store(tmp_path)
    fid = _fact(store, uid, "개발자다.")
    assert store.delete_fact(uid, 9999) == 0
    assert store.delete_fact(uid + 1, fid) == 0
    assert _ids(store, uid) == [fid]


def test_forget_facts_only_keeps_turns_and_moves_cursor(tmp_path):
    store, uid = _store(tmp_path)
    turns = [store.append_turn("s", uid, "user", t) for t in ("안녕", "동생 이름은 민지야")]
    _fact(store, uid, "동생 이름은 민지다.")

    counts = store.forget(uid, with_turns=False)

    assert counts == {"facts": 1}
    assert _ids(store, uid) == []
    assert len(store.recall_recent_for_user(uid, 10)) == 2
    # 커서 뒤에 남은 대화가 나중에 다시 사실이 되지 않게
    assert store.fact_cursor(uid) == turns[-1]


def test_forget_with_turns_clears_conversation_and_callbacks(tmp_path):
    store, uid = _store(tmp_path)
    store.append_turn("s", uid, "user", "면접 봤어")
    _fact(store, uid, "면접을 봤다.", "ongoing")
    store.set_fact_cursor(uid, 1)
    store.insert_candidate(source="memory", topic_key="면접", summary="면접 어땠는지", dedup_key="m:1",
                           fetched_at=_NOW.isoformat(), published_at=None, expires_at=None)
    store.insert_candidate(source="rss", topic_key="게임", summary="젤다 신작", dedup_key="r:1",
                           fetched_at=_NOW.isoformat(), published_at=None, expires_at=None)

    counts = store.forget(uid, with_turns=True)

    assert counts == {"facts": 1, "turns": 1, "callbacks": 1}
    assert store.recall_recent_for_user(uid, 10) == []
    assert store.fact_cursor(uid) == 0
    assert [c.source for c in store.fresh_candidates(10, _NOW.isoformat())] == ["rss"]


# ─── 진행 중 추출이 지운 기억을 되살리지 않는다 ───────────────


class _ForgetDuringCall(BrainAdapter):
    """추출기 대역 — 답을 내기 전에 사용자가 기억을 지운다."""

    def __init__(self, store, uid):
        super().__init__()
        self._store, self._uid = store, uid

    async def generate_stream(self, request):
        self._store.forget(self._uid, with_turns=True)
        reply = "[fact:profile] 사용자의 동생 이름은 민지다."
        self.last_result = BrainResult(full_text=reply, usage=Usage(0, 0))
        yield reply


async def test_extraction_in_flight_is_dropped_after_forget(tmp_path):
    store, uid = _store(tmp_path)
    for line in ("동생 이름은 민지야", "부산 살아"):
        store.append_turn("s", uid, "user", line)
    extractor = FactExtractor(store=store, user_id=uid, extractor=_ForgetDuringCall(store, uid),
                              model="m", min_new_user_turns=2)

    assert await extractor.maybe_extract(_NOW) == 0
    assert _ids(store, uid) == []
    assert store.fact_cursor(uid) == 0  # forget이 정한 커서를 덮지 않는다


# ─── 컨트롤 플레인 ─────────────────────────────────────────


def _client(tmp_path, *, connected=False):
    # TestClient는 앱을 다른 스레드에서 돌려 SQLite 커넥션 규약에 걸린다. 실제로는 uvicorn이
    # 데몬 루프 위에서 돌므로 같은 스레드에서 부르는 ASGI 전송이 실물에 가깝다.
    store, uid = _store(tmp_path)
    bus = EventBus()
    core = DaemonCore(bus=bus, transcribe=None, run_turn=None, tick_interval=999, stop_poll=999)
    memory = None if connected else MemoryControl(store, uid, now=lambda: _NOW)
    app = create_app(core=core, bus=bus, memory=memory,
                     server_url="http://srv" if connected else None)
    client = httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://t")
    return client, store, uid, core


async def test_facts_endpoint_lists_newest_first(tmp_path):
    client, store, uid, _ = _client(tmp_path)
    _fact(store, uid, "개발자다.")
    _fact(store, uid, "보리차를 마신다.", "preference")

    facts = (await client.get("/facts")).json()["facts"]

    assert [f["text"] for f in facts] == ["보리차를 마신다.", "개발자다."]
    assert facts[0]["kind"] == "preference" and facts[0]["expires_at"] is None


async def test_delete_endpoint(tmp_path):
    client, store, uid, _ = _client(tmp_path)
    fid = _fact(store, uid, "개발자다.")

    assert (await client.delete(f"/facts/{fid}")).json() == {"deleted": 1}
    assert (await client.delete(f"/facts/{fid}")).status_code == 404


async def test_forget_with_turns_also_clears_chat_events(tmp_path):
    client, store, uid, core = _client(tmp_path)
    store.append_turn("s", uid, "user", "안녕")
    for kind in (EventKind.HEARD, EventKind.WAKE, EventKind.RESPONSE):
        core.state.record(Event(kind, 0.0, {"text": "안녕"}))

    r = await client.post("/facts/forget", json={"with_turns": True})

    assert r.json()["turns"] == 1
    assert [e.kind for e in core.state.last_events] == [EventKind.WAKE]


async def test_connected_mode_says_memory_is_on_the_server(tmp_path):
    client, *_ = _client(tmp_path, connected=True)
    r = await client.get("/facts")
    assert r.status_code == 503 and "서버" in r.json()["detail"]
