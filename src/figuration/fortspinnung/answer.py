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

from figuration.fortspinnung.engine import RegisterProfile
from figuration.fortspinnung.events import PeriodEvent
from figuration.fortspinnung.figure import chord_tone_ladder

_SIXTEENTH: Fraction = Fraction(1, 16)
# The parallel-perfect veto dominates so PP is ~0 by construction; the echo pull
# (follow the lead's direction -> idiomatic parallel 3rds/6ths) outranks smoothness.
_W_PARALLEL: int = 100
_W_ECHO: int = 3
_W_SMOOTH: int = 1


def _sign(x: int) -> int:
    return (x > 0) - (x < 0)


def _follower_durations(intensity: str, span: Fraction) -> list[Fraction]:
    """The follower's note durations over one chord: one held note, or a
    2-note dyad on the 16th grid (the extra 16th on the earlier note)."""
    if intensity == "held":
        return [span]
    k = int(span / _SIXTEENTH)
    base, extra = divmod(k, 2)
    return [Fraction(base + (1 if j < extra else 0), 16) for j in range(2)]


def _choose_rung(ladder: list[int], foll_prev: int, lead_prev: int, lead_now: int) -> int:
    """The chord-tone rung minimising the soft cost against the lead: a
    parallel-perfect veto + a pull to echo the lead's direction + smoothness from
    the previous follower note. Deterministic argmin over the ascending ladder
    (strict improve -> ties resolve to the lower rung)."""
    lead_dir: int = _sign(lead_now - lead_prev)
    best: int = ladder[0]
    best_cost: int | None = None
    for m in ladder:
        parallel = is_parallel_perfect_pair(lead_prev, foll_prev, lead_now, m)
        cost = (_W_PARALLEL * (1 if parallel else 0)
                + _W_ECHO * abs(_sign(m - foll_prev) - lead_dir)
                + _W_SMOOTH * abs(m - foll_prev))
        if best_cost is None or cost < best_cost:
            best_cost, best = cost, m
    return best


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
) -> tuple[list[PeriodEvent], int, int]:
    """The follower's events under one chord as a voice-led echo of the lead,
    plus the (follower_midi, lead_midi) at its last note for threading into the
    next chord of the lead-stretch. The first note of a stretch (``prev_foll`` is
    None) seats nearest the anchor; later notes are chosen against the lead."""
    ladder = chord_tone_ladder(pcs, anchor, reg.ladder_half)
    assert ladder, f"empty follower ladder for pcs {sorted(pcs)} at anchor {anchor}"
    assert lead_mids, "the answer needs the lead figure to voice-lead against"
    lead_onsets: list[Fraction] = []
    c: Fraction = onset
    for d in lead_durs:
        lead_onsets.append(c)
        c += d

    def lead_at(when: Fraction) -> int:
        sounding = lead_mids[0]
        for k, o in enumerate(lead_onsets):
            if o <= when:
                sounding = lead_mids[k]
        return sounding

    events: list[PeriodEvent] = []
    foll_prev = prev_foll
    lead_before = prev_lead  # the lead note sounding JUST BEFORE the follower attacks
    t: Fraction = onset
    for d in _follower_durations(intensity, span):
        lead_now = lead_at(t)
        if foll_prev is None or lead_before is None:
            rung = min(ladder, key=lambda m: (abs(m - anchor), m))
        else:
            rung = _choose_rung(ladder, foll_prev, lead_before, lead_now)
        events.append(PeriodEvent(t, d, rung, voice))
        foll_prev = rung
        t += d
        lead_before = lead_at(t - _SIXTEENTH)
    return events, foll_prev, lead_mids[-1]
