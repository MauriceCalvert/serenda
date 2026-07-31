"""The voice-led imitative answer (rung 4): the follower echoes the lead's
contour on the current chord's tones, chosen to avoid parallel perfect 5ths/8ves
against the lead -- a SOLVED light counter-voice, not a transposed copy (grammar
non-negotiable #2: a shifted duplicate yields dead parallel octaves).

Purpose-built in the ladder/MIDI representation: the episode soft-cost solver is
degree-indexed + natural-minor and does not fit this per-chord, harmonic-minor,
metre-less need (routing the V chord through it would flatten the raised leading
tone). We reuse the model-neutral IDEAS -- the canonical D013 parallel-perfect
predicate (L017), a contour pull toward the lead, and smoothness -- realised in
this model's own representation. The follower stays LIGHTER than the lead
(held/sparse note counts), preserving the operator's readability rule.
"""

from fractions import Fraction

from checker.piece_checker import is_parallel_perfect_pair

from figuration.fortspinnung.engine_library import RegisterProfile
from figuration.fortspinnung.events import PeriodEvent
from figuration.fortspinnung.figure import chord_tone_ladder
from figuration.fortspinnung.grain import SIXTEENTH

# The parallel-perfect veto dominates so PP is ~0 by construction; the echo pull
# (follow the lead's direction -> idiomatic parallel 3rds/6ths) outranks smoothness.
_W_PARALLEL: int = 100
_W_ECHO: int = 3
_W_SMOOTH: int = 1


def _sign(x: int) -> int:
    return (x > 0) - (x < 0)


def lead_sampler(lead_mids: list[int], lead_durs: list[Fraction], onset: Fraction):
    """A sampler returning the lead MIDI sounding at any time: the last note whose
    onset is <= the query (the opening note before the first onset). Public:
    the walking-bass engine (bass_engines.py) shares it for its D013 veto."""
    onsets: list[Fraction] = []
    c: Fraction = onset
    for d in lead_durs:
        onsets.append(c)
        c += d

    def lead_at(when: Fraction) -> int:
        sounding = lead_mids[0]
        for k, o in enumerate(onsets):
            if o <= when:
                sounding = lead_mids[k]
        return sounding
    return lead_at


def _follower_durations(intensity: str, span: Fraction) -> list[Fraction]:
    """The follower's note durations over one chord: one held note, or a
    2-note dyad on the 16th grid (the extra 16th on the earlier note)."""
    if intensity == "held":
        return [span]
    assert span >= 2 * SIXTEENTH, (
        f"a sparse (2-note) follower needs span >= 2/16, got {span}; use held for a shorter chord"
    )
    k = int(span / SIXTEENTH)
    base, extra = divmod(k, 2)
    return [Fraction(base + (1 if j < extra else 0), 16) for j in range(2)]


def _own_side(ladder: list[int], lead_window: list[int], high_follower: bool) -> list[int]:
    """The ladder rungs strictly on the follower's own register side of the lead
    ACROSS the note's whole duration -- above the lead's highest note if the
    follower is the upper voice, else below its lowest -- so the voices never
    cross. Throws if the anchors overlap so far that no rung fits (fix at source:
    widen the anchor gap; no silent fallback)."""
    if high_follower:
        cands = [m for m in ladder if m > max(lead_window)]
    else:
        cands = [m for m in ladder if m < min(lead_window)]
    assert cands, (
        f"no chord-tone rung on the follower's {'high' if high_follower else 'low'} "
        f"side of the lead {sorted(set(lead_window))} -- the register anchors overlap"
    )
    return cands


def _choose_rung(cands: list[int], foll_prev: int, lead_prev: int, lead_now: int) -> int:
    """The candidate rung minimising the soft cost against the lead: a
    parallel-perfect veto + a pull to echo the lead's direction + smoothness from
    the previous follower note. Deterministic argmin over the ascending candidates
    (strict improve -> ties resolve to the lower rung)."""
    lead_dir: int = _sign(lead_now - lead_prev)
    best: int = cands[0]
    best_cost: int | None = None
    for m in cands:
        parallel = is_parallel_perfect_pair(lead_prev, foll_prev, lead_now, m)
        cost = (_W_PARALLEL * (1 if parallel else 0)
                + _W_ECHO * abs(_sign(m - foll_prev) - lead_dir)
                + _W_SMOOTH * abs(m - foll_prev))
        if best_cost is None or cost < best_cost:
            best_cost, best = cost, m
    return best


def _seat_answer(
    cands: list[int], anchor: int,
    seam_lead: int | None, seam_foll: int | None, lead_now: int,
) -> int:
    """The stretch-OPENING follower seat: the rung nearest the anchor, but dodging
    a parallel perfect against the previous chord's vertical across the stretch
    seam (#0122). The dialogue answer restarts melodically at a swap, so
    ``prev_foll``/``prev_lead`` are reset -- but the D013 parallel is a physical
    constraint that still spans the seam, so the seat is vetoed against the real
    previous vertical (``seam_lead`` over ``seam_foll``) threaded from the prior
    chord. Falls back to the bare nearest-anchor rung when the seam is unknown or
    every rung parallels (D012) -- byte-identical to the former seat there."""
    ordered = sorted(cands, key=lambda m: (abs(m - anchor), m))
    if seam_lead is not None and seam_foll is not None:
        clean = [m for m in ordered
                 if not is_parallel_perfect_pair(seam_lead, seam_foll, lead_now, m)]
        if clean:
            return clean[0]
    return ordered[0]


def render_answer(
    *,
    intensity: str,
    pcs: frozenset[int],
    reg: RegisterProfile,
    anchor: int,
    onset: Fraction,
    span: Fraction,
    voice: int,
    lead_mids: list[int],
    lead_durs: list[Fraction],
    prev_foll: int | None,
    prev_lead: int | None,
    pin_pc: int | None = None,
    seam_foll: int | None = None,
    seam_lead: int | None = None,
) -> tuple[list[PeriodEvent], int, int]:
    """The follower's events under one chord as a voice-led echo of the lead,
    plus the (follower_midi, lead_midi) at its last note for threading into the
    next chord of the lead-stretch. The first note of a stretch (``prev_foll`` is
    None) seats nearest the anchor; later notes are chosen against the lead.
    ``pin_pc`` (the engine's pinned bass, passed only when the follower is the
    LOW voice) restricts the chord's FIRST follower note to that pitch class, so
    a stepwise engine's bass line survives the dialogue."""
    ladder = chord_tone_ladder(pcs, anchor, reg.ladder_half)
    assert ladder, f"empty follower ladder for pcs {sorted(pcs)} at anchor {anchor}"
    assert lead_mids, "the answer needs the lead figure to voice-lead against"
    lead_at = lead_sampler(lead_mids, lead_durs, onset)
    high_follower: bool = voice == 0
    events: list[PeriodEvent] = []
    foll_prev = prev_foll
    lead_before = prev_lead  # the lead note sounding JUST BEFORE the follower attacks
    t: Fraction = onset
    for j, d in enumerate(_follower_durations(intensity, span)):
        lead_now = lead_at(t)
        window = [lead_at(t + Fraction(k, 16)) for k in range(max(1, int(d / SIXTEENTH)))]
        cands = _own_side(ladder, window, high_follower)  # no voice crossing
        if j == 0 and pin_pc is not None:
            cands = [m for m in cands if m % 12 == pin_pc]
            assert cands, (
                f"the engine pins the bass to pitch class {pin_pc} but no such "
                f"chord-tone rung sits below the lead -- widen the register gap "
                f"or fix the engine's bass degree"
            )
        if foll_prev is None or lead_before is None:
            rung = _seat_answer(cands, anchor, seam_lead, seam_foll, lead_now)
        else:
            rung = _choose_rung(cands, foll_prev, lead_before, lead_now)
        events.append(PeriodEvent(t, d, rung, voice))
        foll_prev = rung
        t += d
        lead_before = lead_at(t - SIXTEENTH)
    return events, foll_prev, lead_mids[-1]
