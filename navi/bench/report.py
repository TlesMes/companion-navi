"""집계 — JSONL 결과를 판정 × 대상 표로. 실행 직후에도, 나중에 파일만으로도 같은 표가 나온다."""

from __future__ import annotations

import json
import statistics
from collections import defaultdict
from pathlib import Path


def load_rows(paths: list[Path]) -> list[dict]:
    rows = []
    for path in paths:
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rows.append(json.loads(line))
    return rows


def column(row: dict, split_by_commit: bool) -> str:
    """표의 열 — 대상. 커밋이 여럿 섞였으면 커밋까지 붙여 프롬프트 버전을 가른다."""
    return f"{row['target']} @{row['commit']}" if split_by_commit else row["target"]


def _median(values: list[int]) -> str:
    return f"{statistics.median(values):.0f}" if values else "-"


def summarize(rows: list[dict], *, by_scenario: bool = False) -> str:
    split = len({r["commit"] for r in rows}) > 1
    columns = sorted({column(r, split) for r in rows})
    tally: dict[tuple[str, str], list[int]] = defaultdict(lambda: [0, 0])  # (행, 열) → [통과, 판정 수]
    stats: dict[str, dict[str, list]] = {c: defaultdict(list) for c in columns}
    for row in rows:
        col = column(row, split)
        stats[col]["calls"].append(1)
        if "error" in row:
            stats[col]["errors"].append(1)
            continue
        if row.get("ttft_ms") is not None:
            stats[col]["ttft"].append(row["ttft_ms"])
        stats[col]["chars"].append(len(row.get("text", "")))
        stats[col]["out_tok"].append(row.get("output_tokens", 0))
        for check, verdict in row.get("checks", {}).items():
            if verdict is None:
                continue  # 판정 못 함은 분모에서 뺀다(checks.py)
            key = f"{row['scenario']} · {check}" if by_scenario else check
            cell = tally[(key, col)]
            cell[0] += int(verdict)
            cell[1] += 1

    keys = sorted({k for k, _ in tally})
    lines = ["| 판정 | " + " | ".join(columns) + " |", "| :-- |" + " :-- |" * len(columns)]
    for key in keys:
        cells = []
        for col in columns:
            passed, total = tally.get((key, col), (0, 0))
            cells.append(f"{passed}/{total}" if total else "-")
        lines.append(f"| {key} | " + " | ".join(cells) + " |")
    lines.append("| *호출 / 오류* | " + " | ".join(
        f"{len(stats[c]['calls'])} / {len(stats[c]['errors'])}" for c in columns) + " |")
    lines.append("| *첫 토큰 ms (중앙값)* | " + " | ".join(_median(stats[c]["ttft"]) for c in columns) + " |")
    lines.append("| *응답 글자 (중앙값)* | " + " | ".join(_median(stats[c]["chars"]) for c in columns) + " |")
    lines.append("| *출력 토큰 (중앙값)* | " + " | ".join(_median(stats[c]["out_tok"]) for c in columns) + " |")
    return "\n".join(lines)


def failures(rows: list[dict], limit: int = 40) -> str:
    """어긴 사례와 오류 — 심판이 맞게 봤는지 눈으로 확인하는 자리."""
    out = []
    for row in rows:
        if "error" in row:
            out.append(f"- [오류] {row['target']} {row['scenario']}#{row['rep']}: {row['error']}")
            continue
        broken = [c for c, v in row.get("checks", {}).items() if v is False]
        if not broken:
            continue
        text = row.get("text", "").replace("\n", " ")
        out.append(f"- {row['target']} {row['scenario']}#{row['rep']} ✗{','.join(broken)}: {text}")
        for check in broken:
            note = row.get("notes", {}).get(check)
            if note:
                out.append(f"    - {check}: {note.splitlines()[-1]}")
    if not out:
        return "어긴 사례 없음."
    if len(out) > limit:
        out = out[:limit] + [f"… 외 {len(out) - limit}줄"]
    return "\n".join(out)
