"""Windowed key-area detection (Tier 2, T1). Pure + deterministic.

Ported from the retired `analysis/interpret/keyarea.py`, reading `DecoNote` rows instead of the
excised `NoteRow`. Per-bar duration-weighted pitch-class profiles are smoothed over a bar
window, each bar is assigned its best key, and consecutive same-key bars coalesce into regions.
These are the WINDOW'S areas: `interpret_keyarea_detect.key_areas` keeps only those that sound
their key and last two bars (dcml_programme.md S4) -- the detector the corpus is built with.
The home area is anchored to the CATALOGUE key -- that anchoring is what keeps the tonal spine
tied to an external fact rather than to its own detector.

Two things the re-key forces:

  * BARS ARE FILE-ABSOLUTE, so a movement cut from a combined source is labelled from bar 137.
    Nothing here assumes 1; the window walks whatever bars are present.
  * A NOTE MAY HAVE NO BAR (24 movements, whose metre the corpus refused). Such notes are not
    weighted into any bar profile -- and the caller does not reach this module at all for those
    movements (`interpret_read.bar_range` returns None), because a key area over invented bars
    would be a Tier-2 label resting on a defaulted metre.
"""
from __future__ import annotations

from dataclasses import dataclass

from corpus.tools.canonical.decorate_music import name_to_pc
from corpus.tools.canonical.decorate_read import DecoNote
from corpus.tools.canonical.interpret_keyprofiles import best_key, key_name

_WINDOW_HALF = 2        # bars each side -> a 5-bar smoothing window


@dataclass(frozen=True)
class KeyArea:
    bar_lo: int
    bar_hi: int
    key: str
    mode: str
    confidence: float
    method: str = "detected"       # "detected" | "anchored" (home forced to catalogue)


def bar_weights(notes: list[DecoNote]) -> dict[int, list[float]]:
    """Per bar, each pitch class's sounding duration (a note with no bar weighs nowhere)."""
    weights: dict[int, list[float]] = {}
    for n in notes:
        if n.bar is None:
            continue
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


def window_areas(notes: list[DecoNote]) -> list[KeyArea]:
    """Coalesce per-bar key assignments into key areas (deterministic), unconfirmed."""
    weights = bar_weights(notes)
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
    """Force the opening area to the catalogue home key, spelled the catalogue's way.

    ``method`` stays ``detected`` when the detector already agreed by pitch-class + mode
    (enharmonic spelling aside); otherwise ``anchored`` with low confidence -- the divergent
    opening goes to the verify tail. The label is always the catalogue's, so the faithfulness
    gate compares like for like."""
    if not areas:
        return areas
    head = areas[0]
    head_tonic = name_to_pc(head.key.split()[0])
    matched = head_tonic == cat_tonic and head.mode == cat_mode
    conf = head.confidence if matched else min(head.confidence, 0.05)
    relabelled = KeyArea(head.bar_lo, head.bar_hi, cat_label, cat_mode, conf,
                         method="detected" if matched else "anchored")
    return [relabelled, *areas[1:]]


def whole_movement_key(notes: list[DecoNote]) -> tuple[int, str, float]:
    """Whole-movement best key -- the robust estimate used when the catalogue states none.

    Renamed from `home_key`, which now belongs unambiguously to `decorate_key.home_key`: that
    one READS the catalogue and is Tier 1, this one INFERS and is Tier 2. Two functions of the
    same name doing exactly that different a thing is how a caller ends up anchoring the spine
    to a guess (operator ruling 2026-07-22: a named work takes its home key from the
    catalogue).
    """
    total = [0.0] * 12
    for vec in bar_weights(notes).values():
        for pc in range(12):
            total[pc] += vec[pc]
    return best_key(total)
