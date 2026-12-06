"""기억 보기·지우기 (GUI 기억 탭, extensions.md X5) — 단독 모드의 로컬 DB만 다룬다.

연결 모드에서는 대화와 사실이 서버에 있다(G3). 그쪽은 서버의 삭제 API 몫이라 여기서는
만들지 않는다 — 데몬이 연결 모드면 이 객체를 주입하지 않는다.

지우기는 진짜 삭제다(2026.12.07 결정). 되돌리기는 없고 확인은 GUI가 한다.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, datetime

from navi.memory.store import MemoryStore


class MemoryControl:
    def __init__(
        self,
        store: MemoryStore,
        user_id: int,
        *,
        now: Callable[[], datetime] = lambda: datetime.now(UTC),
    ) -> None:
        self._store = store
        self._user_id = user_id
        self._now = now

    def facts(self) -> list[dict]:
        """지금 주입 대상인 사실 — 대체·만료된 건 빼고 최신이 위."""
        facts = self._store.active_facts(self._user_id, self._now().isoformat())
        return [
            {
                "id": f.fact_id,
                "kind": f.kind,
                "text": f.text,
                "created_at": f.created_at.isoformat(),
                "expires_at": f.expires_at.isoformat() if f.expires_at else None,
            }
            for f in reversed(facts)
        ]

    def delete(self, fact_id: int) -> int:
        return self._store.delete_fact(self._user_id, fact_id)

    def forget(self, *, with_turns: bool) -> dict[str, int]:
        return self._store.forget(self._user_id, with_turns=with_turns)
