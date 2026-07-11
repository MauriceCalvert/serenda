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
from figuration.fortspinnung.engine_library import RegisterProfile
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
    pin_pc: int | None = None,
    solo: bool = False,
    follow_from: int | None = None,
    pin_from: int | None = None,
    seam_bass: int | None = None,
    seam_high: int | None = None,
    leap_head: HeadGesture | None = None,
) -> tuple[list[PeriodEvent], int | None, int | None, int, int | None]:
    """Both voices for one chord: the lead runs the figure in its register, the
    follower is a voice-led answer in the other. Returns ``(events, next_foll,
    next_lead, lead_seat, low_seat)``: the follower/lead pitches at the chord's
    last follower note (threaded into the next chord of the lead-stretch), the
    lead figure's seat (its first note; the next ``follow_from``), and the LOW
    part's pinned articulation (the next ``pin_from`` -- None while the low
    part is tacet). The low thread survives carrier swaps: in BWV 779 the bass
    line descends straight through them.

    ``pin_pc`` (the engine's pinned bass) binds whichever part is in the LOW
    register this chord: the lead's figure seats on it, or the follower's first
    note takes it. ``solo`` renders the lead alone -- the opening flourish
    before the second voice enters (Bach opens with the subject solo; the
    partner's first sound is taking it over). ``follow_from``/``pin_from``
    transpose the seats one diatonic step below the previous chord's (the
    rosalia); a pinned low lead threads from ``pin_from``.

    ``leap_head`` (the Rameau pedal_leap idiom; default None = byte-identical)
    changes ONLY the low voice's character: when the LOW voice leads it rides this
    wide-leap arpeggio instead of ``head``, and the follower (the idle voice) is
    forced to the HELD pedal regardless of the leg's configured follower -- so the
    high carrier runs over a sustained low pedal, the low carrier leaps."""
    assert follower in FOLLOWER_INTENSITIES, (
        f"follower intensity must be one of {list(FOLLOWER_INTENSITIES)} "
        f"(broken/running lose the lead), got {follower!r}"
    )
    lead_anchor: int = high_anchor if is_high_lead else reg.bass_anchor
    foll_anchor: int = reg.bass_anchor if is_high_lead else high_anchor
    lead_voice, foll_voice = (0, 1) if is_high_lead else (1, 0)
    low_leads: bool = not is_high_lead
    # The pedal_leap idiom (leap_head set): the LOW carrier rides the wide-leap
    # head; the idle voice holds the pedal. Both guarded on leap_head, so None is
    # byte-identical.
    lead_head: HeadGesture = leap_head if (leap_head is not None and low_leads) else head
    if leap_head is not None:
        follower = "held"
    mids, durs = ride_figure(
        lead_head, pcs, lead_anchor, reg,
        seat_pc=pin_pc if low_leads else None,
        follow_from=pin_from if low_leads and pin_pc is not None else follow_from,
    )
    lead_events = _place(mids, durs, onset, lead_voice)
    if solo:
        return lead_events, None, None, mids[0], mids[0] if low_leads else None
    # The previous chord's vertical (voice 0 high = seam_high, voice 1 low =
    # seam_bass) mapped to THIS chord's follower/lead registers, so the answer's
    # stretch-opening seat is vetoed against the real seam even though the
    # dialogue thread restarts at a swap (#0122).
    seam_foll: int | None = seam_bass if foll_voice == 1 else seam_high
    seam_lead: int | None = seam_high if lead_voice == 0 else seam_bass
    answer_events, next_foll, next_lead = render_answer(
        intensity=follower, pcs=pcs, reg=reg, anchor=foll_anchor, onset=onset,
        span=span, voice=foll_voice, lead_mids=mids, lead_durs=durs,
        prev_foll=prev_foll, prev_lead=prev_lead,
        pin_pc=pin_pc if is_high_lead else None,
        seam_foll=seam_foll, seam_lead=seam_lead,
    )
    low_seat: int = mids[0] if low_leads else answer_events[0].midi
    return lead_events + answer_events, next_foll, next_lead, mids[0], low_seat
