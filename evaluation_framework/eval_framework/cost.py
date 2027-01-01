"""Compute efficiency and cost.

RTF = processing wall time / audio duration (lower is faster; < 1 is faster than real time).
Cost per minute of output = sum(stage costs) / output minutes.

Prices are NOT stored as constants: project rule says paid-service prices must be read
from the official price page on the day of measurement. Pass a price table that carries
its source URL and access date; the function refuses a row without them.
"""
from __future__ import annotations

from typing import Iterable


def rtf(wall_s: float, audio_s: float) -> float:
    if audio_s <= 0:
        raise ValueError("audio duration must be > 0")
    return wall_s / audio_s


def stage_costs(usage: Iterable[dict], prices: dict[str, dict]) -> dict:
    """usage rows: {stage, item, quantity, unit}; prices[item] = {usd_per_unit, unit, source, accessed}."""
    total, rows = 0.0, []
    for u in usage:
        p = prices.get(u["item"])
        if p is None:
            raise KeyError(f"no price for {u['item']}")
        if not p.get("source") or not p.get("accessed"):
            raise ValueError(f"price for {u['item']} lacks source URL / access date")
        if p["unit"] != u["unit"]:
            raise ValueError(f"unit mismatch for {u['item']}: {p['unit']} vs {u['unit']}")
        c = u["quantity"] * p["usd_per_unit"]
        total += c
        rows.append({**u, "usd": c, "source": p["source"], "accessed": p["accessed"]})
    return {"total_usd": total, "rows": rows}


def cost_per_minute(total_usd: float, output_audio_s: float) -> float:
    return total_usd / (output_audio_s / 60.0)


def compute_summary(stage_times: dict[str, float], audio_s: float, hardware: str) -> dict:
    """stage_times: wall seconds per stage on *one* stated hardware (never mix machines)."""
    total = sum(stage_times.values())
    return {"hardware": hardware, "audio_s": audio_s,
            "rtf_per_stage": {k: rtf(v, audio_s) for k, v in stage_times.items()},
            "rtf_total": rtf(total, audio_s),
            "bottleneck": max(stage_times, key=stage_times.get) if stage_times else None}
