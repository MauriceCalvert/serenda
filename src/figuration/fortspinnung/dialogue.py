"""The carrier-swap dialogue -- the running figure MIGRATES between the two
voices so the ear hears them trade the lead (grammar Move 1; bach_prelude_grammar.md
+ the operator readability ruling 2026-07-02).

Each chord one register LEADS (runs the mined-head 16th figure) and the other
FOLLOWS. The follower is a VOICE-LED imitative ANSWER (rung 4, see answer.py):
it echoes the lead's contour on the current chord's tones, chosen to avoid
parallel perfects, at held/sparse density (NEVER broken -- a busy follower loses
which voice leads). The (follower, lead) pitch at each chord's last note is
threaded to the next chord so the answer voice-leads across the whole lead-stretch
(reset at each swap by the caller). Voice 0 is always the high-register part,
voice 1 the low; the running figure is in whichever the schedule assigns to lead.
"""

from fractions import Fraction

from figuration.fortspinnung.answer import render_answer
from figuration.fortspinnung.engine import RegisterProfile
from figuration.fortspinnung.events import PeriodEvent
from figuration.fortspinnung.figure import ride_figure
from figuration.fortspinnung.heads import HeadGesture

FOLLOWER_INTENSITIES: tuple[str, ...] = ("held", "sparse")


def lead_is_high(chord_index: int, chords_per_lead: int) -> bool:
    """Whether the HIGH (soprano) register leads chord ``chord_index``. The lead
    alternates every ``chords_per_lead`` chords, starting high (statement, then
    the low voice answers). ``chords_per_lead`` is sized so each lead stretch
    lasts at least a whole bar (operator readability ruling 2026-07-02:
    "legibility needs at least a whole bar of lead")."""
    assert chords_per_lead >= 1, f"chords_per_lead must be >= 1, got {chords_per_lead}"
    return (chord_index // chords_per_lead) % 2 == 0


def _place(
    mids: list[int], durs: list[Fraction], onset: Fraction, voice: int,
) -> list[PeriodEvent]:
    """Seat the running figure's notes from ``onset`` in ``voice`` (the lead)."""
    out: list[PeriodEvent] = []
    t: Fraction = onset
    for m, d in zip(mids, durs):
        out.append(PeriodEvent(t, d, m, voice))
        t += d
    return out


def render_dialogue_chord(
    *,
    head: HeadGesture,
    pcs: frozenset[int],
    reg: RegisterProfile,
    onset: Fraction,
    span: Fraction,
    high_anchor: int,
    is_high_lead: bool,
    follower: str,
    prev_foll: int | None,
    prev_lead: int | None,
) -> tuple[list[PeriodEvent], int, int]:
    """Both voices for one chord: the lead runs the figure in its register, the
    follower is a voice-led answer in the other. Returns the events plus the
    (follower_midi, lead_midi) at the chord's last follower note, to thread into
    the next chord of the lead-stretch."""
    assert follower in FOLLOWER_INTENSITIES, (
        f"follower intensity must be one of {list(FOLLOWER_INTENSITIES)} "
        f"(broken/running lose the lead), got {follower!r}"
    )
    lead_anchor: int = high_anchor if is_high_lead else reg.bass_anchor
    foll_anchor: int = reg.bass_anchor if is_high_lead else high_anchor
    lead_voice, foll_voice = (0, 1) if is_high_lead else (1, 0)
    mids, durs = ride_figure(head, pcs, lead_anchor, reg)
    lead_events = _place(mids, durs, onset, lead_voice)
    answer_events, next_foll, next_lead = render_answer(
        intensity=follower, pcs=pcs, reg=reg, anchor=foll_anchor, onset=onset,
        span=span, voice=foll_voice, lead_mids=mids, lead_durs=durs,
        prev_foll=prev_foll, prev_lead=prev_lead,
    )
    return lead_events + answer_events, next_foll, next_lead
