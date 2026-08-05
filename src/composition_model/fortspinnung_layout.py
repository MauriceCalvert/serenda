"""Fortspinnung phase/section LAYOUT -- where the head, the wheel and its spans sit.

Split out of `fortspinnung.py` under M008 (#0176): the `form: fortspinnung` rework
(fortspinnung_rework.md fixes 1-3) roughly doubled that module by adding this cluster of
pure helpers beside the model. Every function here is pure (A008), so the extraction is a
move and nothing else -- `fortspinnung_form_test.py` gates it.

Names used by the model become PUBLIC on the way out, matching the sibling convention
(`fortspinnung_subject_draw.draw_seatable_subject`); the rest stay private to this module.
"""
from __future__ import annotations

from dataclasses import replace

from common.constants import BASS_IDIOM_DEFAULT, BASS_IDIOM_PEDAL_LEAP
from common.domain import FigurationSpec, GestureCell
from planner.harmonic_grammar import DOMINANT_CLOSE
from planner.key_planner import key_at_bar
from planner.phrase_plan import plan_phrased_body
from rng import RngSource


# Phase bar budgets. A SHORT Vordersatz head frames a long spinning wheel body; the
# wheel takes the remainder up to the terminal cadence (which owns [body_end+1, total]).
_HEAD_BARS: int = 4
_MIN_WHEEL_BARS: int = 4          # the wheel must have room to travel AND to carrier-swap
# The HEAD states the Vordersatz as a tiled statement cell (spun_gesture, unchanged); the
# WHEEL spins the developmental fort zone as a THREADED circle-of-fifths rosalia over an
# active bass (spun_thread, design 4) -- the surface the poor per-bar-re-anchored
# spun_gesture could not produce (design 3).
_HEAD_FAMILY: str = "spun_gesture"
_THREAD_FAMILY: str = "spun_thread"
# The Vordersatz head cell (I-IV-V-I) and the descending-fifths wheel (I IV vii iii vi
# ii V), tiled to each phase's length. The head founds the key; the wheel is the body's
# developmental engine.
_HEAD_CELL: tuple[int, ...] = (1, 4, 5, 1)              # I-IV-V-I (design 3)
_WHEEL_STATIONS: tuple[int, ...] = (1, 4, 7, 3, 6, 2, 5)  # I IV vii iii vi ii V
# The WHEEL is split into carrier-swap SPANS (fortspinnung_rework.md fix 2): a span
# opens at every key-journey boundary (so its from_key matches the modulating grid) AND
# whenever it reaches _MAX_SWAP_BARS, so the running figure TRADES hands (the A1 echange-
# de-mains) instead of spinning one long "same idiom" block (operator audition 2026-07-19).
# A span shorter than _MIN_TRADE_SPAN_BARS holds the prior lead -- a trade needs room (D005).
_MAX_SWAP_BARS: int = 6
_MIN_TRADE_SPAN_BARS: int = 2

def _tiled(cell: tuple[int, ...], bars: int) -> tuple[int, ...]:
    return tuple(cell[i % len(cell)] for i in range(bars))


def _wheel_progression(
    *, wheel_start: int, bars: int, key_journey: list[tuple[int, str]], rng: "RngSource",
) -> tuple[int, ...]:
    """The wheel's roots over *bars*, walked by the grammar and closing on the DOMINANT: the
    wheel delivers V to the cadence stamp and never presents the tonic as the terminal body bar
    (no premature resolution / double cadence, design 4.1).

    It was `_WHEEL_STATIONS` -- the full seven-station descending-fifths cycle -- phase-aligned so
    the last bar landed on V. That made the ENTIRE wheel one unbroken circle chain, which is the
    fabric the harmonic-grammar campaign measured and replaced: Bach's circle chains run a mean of
    1.22 barlines and 60.9% of his movements contain none at all, so a wheel-length chain is
    outside the whole corpus, whose longest single chain anywhere is 6 (re-measured on the
    beat-aligned column, campaign section 5.22; the retired figures were 1.39 and 60.6%, and the
    conclusion is unchanged). The wheel keeps its name and its job -- a long spinning developmental
    body delivering V -- and stops being a single sequence to get there.

    It is PHRASED (campaign step 3b), and it is the one caller where the phrase plan reads a
    MODULATING journey: the wheel's spans are already cut at every key boundary, so its phrases
    are cut at the same places and each one closes in the key its own span sounds in. A wheel that
    changes key without arriving is a re-labelling; a wheel that closes before it changes is a
    modulation, which is the only interior close D017 names as unambiguously idiomatic."""
    assert bars >= 1, f"wheel needs >= 1 bar, got {bars}"
    degrees, _phrases = plan_phrased_body(
        start_bar=wheel_start, bars=bars, key_journey=key_journey, rng=rng,
        terminal_close=DOMINANT_CLOSE,
    )
    return degrees


def _span(
    *, start_bar: int, bars: int, key: str, progression: tuple[int, ...],
    lead_role: str, family: str, bass_idiom: str = BASS_IDIOM_DEFAULT,
) -> FigurationSpec:
    """A HEAD (spun_gesture) or WHEEL (spun_thread) span. The subject-derived material
    (``spun_cell`` for the HEAD, ``spin_model`` for the WHEEL) is left None here -- the
    planner draws it in build_spans (A005) and fills it before rendering. ``bass_idiom``
    (the Rameau pedal_leap port) rides only the WHEEL spans; the HEAD keeps the default."""
    return FigurationSpec(
        start_bar=start_bar, bars=bars, from_key=key, lead_voice=0,
        progression=progression, figure_family=family, lead_role=lead_role,
        bass_idiom=bass_idiom,
    )


def fill_material(
    fg: FigurationSpec, *, cell: GestureCell, spin_model: GestureCell,
) -> FigurationSpec:
    """Fill a phase span with its subject-derived material: the WHEEL (spun_thread) carries
    the fort ``spin_model``; the HEAD (spun_gesture) carries the kopfmotiv ``spun_cell``.
    Early-return dispatch (A001) -- phase_spans emits only these two families."""
    if fg.figure_family == _THREAD_FAMILY:
        return replace(fg, spin_model=spin_model)
    return replace(fg, spun_cell=cell)


def _wheel_placements(
    *, wheel_start: int, body_end: int, key_journey: list[tuple[int, str]],
) -> list[tuple[int, int, str]]:
    """The WHEEL split into ``(start_bar, bars, key)`` spans over [wheel_start, body_end].
    A new span opens at every key-journey boundary -- so each span sounds in ONE local
    key (its ``from_key`` = ``key_at_bar`` matches the modulating grid, resolving the annotation
    seam, fortspinnung_rework.md fix 1) -- AND whenever a span reaches ``_MAX_SWAP_BARS``, so
    the figure trades hands within a long key region (the A1 echange-de-mains, fix 2). Mirrors
    figuration._figuration_spans' key-run split, generalised with the length cap. Deterministic
    (A005): a pure function of the key_journey and the bar budgets."""
    placements: list[tuple[int, int, str]] = []
    seg_start: int = wheel_start
    seg_key: str = key_at_bar(key_journey=key_journey, bar=wheel_start)
    for bar in range(wheel_start + 1, body_end + 1):
        key: str = key_at_bar(key_journey=key_journey, bar=bar)
        if key != seg_key or bar - seg_start >= _MAX_SWAP_BARS:
            placements.append((seg_start, bar - seg_start, seg_key))
            seg_start, seg_key = bar, key
    placements.append((seg_start, body_end + 1 - seg_start, seg_key))
    return placements


def _swap_roles(placements: list[tuple[int, int, str]]) -> list[str]:
    """The carrier-swap lead role per WHEEL span: open bright (soprano) and flip the hand
    at each span long enough to host a running passage (>= ``_MIN_TRADE_SPAN_BARS``); a
    too-short span holds the prior lead (a trade needs room, D005). The hand-to-hand trade
    is the A1 signature -- shared concept with figuration._assign_lead_roles."""
    roles: list[str] = []
    current: str = "soprano"
    for i, (_s, bars, _k) in enumerate(placements):
        if i > 0 and bars >= _MIN_TRADE_SPAN_BARS:
            current = "bass" if current == "soprano" else "soprano"
        roles.append(current)
    return roles


def _relief_index(placements: list[tuple[int, int, str]], roles: list[str]) -> int:
    """The WHEEL span that carries the pedal_leap RELIEF -- the calm 'eye of the storm'
    (a sustained pedal under the spinning figure), the corpus's contrast device
    (rameau_clavecin form_dossier S2). The INTERIOR, SOPRANO-led span nearest the piece's
    middle: soprano-led so pedal_leap renders a calm sustained pedal (a bass-led span would
    leap wide instead), and choosing an already-soprano span keeps the carrier-swap intact
    (forcing a bass span to soprano would strand a 3-span soprano run). Returns -1 (no
    relief) when the wheel is a single span, or has no interior soprano. Deterministic (A005)."""
    if len(placements) < 2:
        return -1
    lo: int = placements[0][0]
    hi: int = placements[-1][0] + placements[-1][1]
    mid: int = lo + (hi - lo) // 2
    # interior = every span but the terminal-V close; soprano-led so the relief is a pedal.
    cands: list[int] = [
        i for i in range(len(placements) - 1) if roles[i] == "soprano"
    ]
    if not cands:
        return -1
    return min(cands, key=lambda i: abs(placements[i][0] - mid))


def _wheel_spans(
    *, wheel_start: int, body_end: int, key_journey: list[tuple[int, str]], bass_idiom: str,
    content_rng: RngSource,
) -> list[FigurationSpec]:
    """The WHEEL as key-aligned, carrier-swapped spun_thread spans. The progression is computed
    ONCE over the whole wheel (its last degree the dominant at body_end) and SLICED per span, so
    the terminal body bar still stands on V (no premature tonic / double cadence). Most spans
    ride the DEFAULT active bass (the interesting follower, fix 3); when ``bass_idiom`` is
    pedal_leap ONE interior span carries it as a soprano-led sustained-pedal relief (fix 3).

    The wheel no longer needs `home_key`: the walk reads its key per PHRASE off the same
    ``key_journey`` the placements are cut from, so the harmony and the spans cannot disagree
    about which key a bar is in -- which they could when one read the journey and the other the
    home key."""
    wheel: tuple[int, ...] = _wheel_progression(
        wheel_start=wheel_start, bars=body_end - wheel_start + 1,
        key_journey=key_journey, rng=content_rng)
    placements: list[tuple[int, int, str]] = _wheel_placements(
        wheel_start=wheel_start, body_end=body_end, key_journey=key_journey)
    roles: list[str] = _swap_roles(placements)
    relief: int = (
        _relief_index(placements, roles) if bass_idiom == BASS_IDIOM_PEDAL_LEAP else -1)
    spans: list[FigurationSpec] = []
    cursor: int = 0
    for i, (start, bars, key) in enumerate(placements):
        progression: tuple[int, ...] = wheel[cursor:cursor + bars]
        cursor += bars
        is_relief: bool = i == relief
        # The relief is a (soprano-led) sustained pedal -- the calm eye of the storm; every other
        # span keeps its carrier-swap role and the default active descending-fifths bass. The
        # relief span is already soprano (chosen by _relief_index), so the swap is unbroken.
        spans.append(_span(
            start_bar=start, bars=bars, key=key, progression=progression,
            lead_role=roles[i], family=_THREAD_FAMILY,
            bass_idiom=BASS_IDIOM_PEDAL_LEAP if is_relief else BASS_IDIOM_DEFAULT))
    return spans


def phase_spans(
    *, home_key: str, body_end: int, key_journey: list[tuple[int, str]],
    content_rng: RngSource, bass_idiom: str = BASS_IDIOM_DEFAULT,
) -> list[FigurationSpec]:
    """The phase-bank over body bars [1, body_end]: the HEAD (Vordersatz, home key) then the
    WHEEL as key-aligned carrier-swap spans following the modulating ``key_journey``. The
    terminal cadence owns [body_end + 1, total]. The HEAD founds the home key (the journey
    opens home, so it never straddles the first key boundary -- asserted)."""
    wheel_start: int = _HEAD_BARS + 1
    wheel_total: int = body_end - _HEAD_BARS
    assert wheel_total >= _MIN_WHEEL_BARS, (
        f"fortspinnung: {body_end} body bars leave {wheel_total} for the wheel (need "
        f">= {_MIN_WHEEL_BARS}); ask for more total bars (the wheel needs room to spin "
        f"the descending fifths and to carrier-swap before the cadence)"
    )
    assert key_at_bar(key_journey=key_journey, bar=_HEAD_BARS) == home_key, (
        f"fortspinnung: the HEAD (bars 1-{_HEAD_BARS}) straddles the first key boundary -- "
        f"key_at_bar({_HEAD_BARS})={key_at_bar(key_journey=key_journey, bar=_HEAD_BARS)!r} "
        f"!= home {home_key!r}; the piece is too short for the journey's first region."
    )
    spans: list[FigurationSpec] = [_span(
        start_bar=1, bars=_HEAD_BARS, key=home_key,
        progression=_tiled(_HEAD_CELL, _HEAD_BARS), lead_role="soprano",
        family=_HEAD_FAMILY)]
    spans += _wheel_spans(
        wheel_start=wheel_start, body_end=body_end, key_journey=key_journey,
        bass_idiom=bass_idiom, content_rng=content_rng)
    # Contiguity + exact tiling of [1, body_end]: every span abuts the last from bar 1.
    bar: int = 1
    for sp in spans:
        assert sp.start_bar == bar, (
            f"fortspinnung: span at bar {sp.start_bar} is not contiguous (expected {bar})"
        )
        bar += sp.bars
    assert bar == body_end + 1, (
        f"fortspinnung: phases covered to bar {bar - 1}, expected {body_end}"
    )
    return spans
