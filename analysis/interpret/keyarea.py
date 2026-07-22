"""Windowed key-area detection (spec T1). Per-bar duration-weighted pitch-class
profiles are smoothed over a bar window, each bar is assigned its best key, and
consecutive same-key bars coalesce into ``tKeyArea`` regions. The home (bar-1) area is
anchored to / checked against the catalogue key (the faithfulness gate, spec S3).
"""
from __future__ import annotations

from dataclasses import dataclass

from analysis.decoration.music import name_to_pc
from analysis.decoration.rows import NoteRow
from analysis.interpret.keyprofiles import best_key, key_name

_WINDOW_HALF = 2        # bars each side -> a 5-bar smoothing window


@dataclass(frozen=True)
class KeyArea:
    bar_lo: int
    bar_hi: int
    key: str
    mode: str
    confidence: float
    method: str = "detected"       # "detected" | "anchored" (home forced to catalogue)


def _bar_weights(notes: list[NoteRow]) -> dict[int, list[float]]:
    weights: dict[int, list[float]] = {}
    for n in notes:
        vec = weights.setdefault(n.bar, [0.0] * 12)
        vec[n.midi % 12] += n.duration
    return weights


def _bar_key(bar: int, weights: dict[int, list[float]]) -> tuple[int, str, float]:
    window = [0.0] * 12
    for b in range(bar - _WINDOW_HALF, bar + _WINDOW_HALF + 1):
        if b in weights:
            for pc in range(12):
                window[pc] += weights[b][pc]
    return best_key(window)


def key_areas(notes: list[NoteRow]) -> list[KeyArea]:
    """Coalesce per-bar key assignments into key areas (deterministic)."""
    weights = _bar_weights(notes)
    if not weights:
        return []
    bars = sorted(weights)
    labelled = [(b, *_bar_key(b, weights)) for b in bars]
    areas: list[KeyArea] = []
    lo, (_, tonic, mode, conf) = bars[0], (None, *_bar_key(bars[0], weights))
    run_conf = [conf]
    prev_bar = bars[0]
    for b, t, m, c in labelled[1:]:
        if (t, m) == (tonic, mode):
            run_conf.append(c)
            prev_bar = b
            continue
        areas.append(KeyArea(lo, prev_bar, key_name(tonic, mode), mode,
                             round(sum(run_conf) / len(run_conf), 4)))
        lo, tonic, mode, run_conf, prev_bar = b, t, m, [c], b
    areas.append(KeyArea(lo, prev_bar, key_name(tonic, mode), mode,
                         round(sum(run_conf) / len(run_conf), 4)))
    return areas


def anchor_home(areas: list[KeyArea], cat_tonic: int, cat_mode: str,
                cat_label: str) -> list[KeyArea]:
    """Force the opening area to the catalogue home key, spelled the catalogue's way
    (spec S1 anchoring). ``method`` stays ``detected`` when the detector already agreed
    by pitch-class+mode (enharmonic spelling aside); otherwise ``anchored`` with low
    confidence -- the divergent opening goes to the verify tail. The label is always the
    catalogue's, so the faithfulness gate compares like for like."""
    if not areas:
        return areas
    head = areas[0]
    head_tonic = name_to_pc(head.key.split()[0])
    matched = head_tonic == cat_tonic and head.mode == cat_mode
    conf = head.confidence if matched else min(head.confidence, 0.05)
    relabelled = KeyArea(head.bar_lo, head.bar_hi, cat_label, cat_mode, conf,
                         method="detected" if matched else "anchored")
    return [relabelled, *areas[1:]]


def home_key(notes: list[NoteRow]) -> tuple[int, str, float]:
    """Whole-piece best key (the robust home-key estimate for the faithfulness gate)."""
    total = [0.0] * 12
    for vec in _bar_weights(notes).values():
        for pc in range(12):
            total[pc] += vec[pc]
    return best_key(total)
