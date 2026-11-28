"""The subject DEMONSTRATION renderer -- the default per-subject demo layout.

``build_demo`` lays out the subject and everything it can DO, one labelled section per
capability: the subject alone, the countersubject alone, the UPRIGHT pair, the double-
counterpoint EXCHANGE at each certified interval (8ve / 10th / 12th -- the CS lifted by
its certified diatonic shift so it crosses above the subject, exactly
``counterpoint.certify``'s derivative), the DIRECT stretto at each viable delay, the
MIRROR stretto (subject vs its own melodic inversion) at each viable delay, and the
inverted subject alone. Every section is auto-seated for tessitura (subject_demo_seat).

A stretto section sounds what the certifier judged for every delay it lists. A composed pair's LEADER
plays ``counterpoint.stretto_tail.lead_line`` (W7 spec section 7) -- its statement, then cs1's tail over
the follower's overhang. A SWEPT subject's stretto is the overlap alone (``counterpoint.stretto_truncate``):
the leader is the bare statement and the follower is cut where it ends, so nothing falls into the next bar. A leader that
stopped at its statement showed strettos that sang where the composed piece failed
(``prize_Am_71_05``). The TRIPLE demo's strettos keep the bare statement, because the triple's
composer is the weave, whose stretto (``weave.weave_stretto.stretto_notes``) plays the subject
in both voices over a dwell and carries no companion tail.

This is the ONE source of the section layout: the MIDI/note writers
(``subject_writer_events._build_events``) take its events, the score writer
(``output.subject_demo_pdf``) takes its per-section clefs and labels.
"""
from fractions import Fraction

from common.domain import GeneratedSubjectPair, ResolvedBrief
from counterpoint.certify import derived_notes
from counterpoint.stretto_truncate import stretto_companion, truncated
from counterpoint.stretto_tail import StatedLine, lead_line, subject_line
from midi.subject_demo_seat import (
    CS_ANCHOR_OCT,
    FOLLOW_CHANNEL,
    LEAD_CHANNEL,
    SUBJECT_ANCHOR_OCT,
    V_FOLLOW,
    V_LEAD,
    canonical_key,
)
from midi.subject_demo_devices import emit_device_sections
from midi.subject_demo_timeline import DemoTimeline
from midi.subject_sweep_register import UNMETERED_GESTURE, subject_octave
from midi.triple_demo import order_label, seated_order, triple_capabilities, triple_duet_sections
from theory.harmony import melodic_inversion
from theory.harmony_realise import realise_statement_voices

# re-exported so callers reach the layout, its timeline and its seater from one name.
__all__ = ["DemoTimeline", "build_demo", "canonical_key"]


def _stretto_leader(pair: GeneratedSubjectPair, delay: Fraction) -> dict:
    """The stretto LEADER's line dict: `counterpoint.stretto_tail.lead_line`, the subject and
    then cs1's tail over the follower's overhang, on the subject's contour -- built exactly as
    `planner.entry_planner_lines._line_for_voice` builds it for a composed piece and as the
    stretto certifier judges it, for the self and the mirror stretto alike.

    The demonstration preserves the certified leader's chromatic spelling."""
    companion = stretto_companion(pair)
    line: StatedLine = subject_line(pair) if companion is None else lead_line(
        subject=subject_line(pair), companion=companion, delay=delay)
    return dict(degrees=list(line.degrees), durations=list(line.durations),
                pitch_levels=list(line.pitch_levels), opening_octave=SUBJECT_ANCHOR_OCT,
                alteration=line.alteration,
                channel=LEAD_CHANNEL, velocity=V_LEAD,
                roles=[(0, "Subject (leader)")] + (
                    [] if companion is None else [(len(pair.subject_degrees), "Countersubject")]))


def _follower(pair: GeneratedSubjectPair, *, degrees: list[int], durations: list[Fraction], levels: list[int],
              alteration: list[int] | None, delay: Fraction, **line: object) -> dict:
    """The stretto FOLLOWER's line dict, entering at *delay*. A swept subject's stretto is the overlap alone, so
    its follower stops where the leader's statement ends (`counterpoint.stretto_truncate`); a composed pair's
    follower sounds to its own end."""
    if stretto_companion(pair) is None:
        cut = truncated(StatedLine(degrees=tuple(degrees), durations=tuple(durations), pitch_levels=tuple(levels),
                                   alteration=None if alteration is None else tuple(alteration)),
                        sum(durations, Fraction(0)) - delay)
        degrees, durations, levels = list(cut.degrees), list(cut.durations), list(cut.pitch_levels)
        alteration = None if cut.alteration is None else list(cut.alteration)
    return dict(degrees=degrees, durations=durations, pitch_levels=levels, alteration=alteration, offset=delay,
                channel=FOLLOW_CHANNEL, velocity=V_FOLLOW, **line)


def _emit_developments(
    tl: DemoTimeline, *, pair: GeneratedSubjectPair,
    n: int, s_deg: list[int], s_dur: list[Fraction], s_pl: list[int],
    inv_deg: list[int], inv_pl: list[int],
    shifts: dict[int, int], strettos: list[tuple[Fraction, float]],
    mirrors: list[tuple[Fraction, float]],
) -> None:
    """The invertibility EXCHANGES (one per certified interval), the direct stretto(s),
    the mirror stretto(s) and the inverted-subject solo -- numbered from *n*. In both
    strettos the leader plays its whole composed line (`_stretto_leader`), not the bare
    statement, so the section sounds the window the certifier judged."""
    for interval in sorted(shifts):
        shift: int = shifts[interval]
        deriv = derived_notes(pair=pair, shift=shift, key=tl.home_key)
        tl.realised(f"{n}. Invertible @ {interval} (CS over S, shift {shift})",
                    deriv, chan_by_voice={0: 1, 1: 0},
                    vel_by_voice={0: V_FOLLOW, 1: V_LEAD},
                    roles={1: [(0, "Countersubject")], 0: [(0, "Subject")]})
        n += 1
    for off, q in strettos:
        tl.pair_lines(f"{n}. Direct stretto @ {off} (q={round(float(q), 2)})", lines=[
            _stretto_leader(pair=pair, delay=off),
            _follower(pair, degrees=s_deg, durations=s_dur, levels=s_pl, alteration=pair.subject_alteration,
                      delay=off, opening_octave=SUBJECT_ANCHOR_OCT - 1, roles=[(0, "Subject (follower)")])])
        n += 1
    # The pair's CERTIFIED mirror delays, read like the direct ones above -- never recomputed:
    # a recompute here dropped the subject's alteration and ignored the leader's continuation,
    # so a demo could show a mirror stretto the certifier refused (W7 spec section 7).
    for off, q in mirrors:
        tl.pair_lines(
            f"{n}. Mirror stretto @ {off} (q={round(float(q), 2)})", lines=[
                _stretto_leader(pair=pair, delay=off),
                _follower(pair, degrees=inv_deg, durations=s_dur, levels=inv_pl, alteration=None, delay=off,
                          opening_octave=SUBJECT_ANCHOR_OCT, roles=[(0, "Subject inverted (follower)")])])
        n += 1
    tl.solo(f"{n}. Subject inverted (mirror)", degrees=inv_deg, durations=s_dur,
            pitch_levels=inv_pl, opening_octave=SUBJECT_ANCHOR_OCT,
            channel=LEAD_CHANNEL, velocity=V_LEAD, role="Subject inverted")


V_CS2: int = 50   # the inner/second countersubject sits at the soft inner level


def _build_triple_demo(
    key: str, metre: tuple[int, int], pair: GeneratedSubjectPair,
) -> DemoTimeline:
    """The three-voice triple demonstration (design S8, nvoice_cs2_source.md): each of
    the three invertible lines alone, then the TRIPLE sounding together (S / CS1 / CS2),
    tessitura-seated. The 2-voice S+CS1 developments (exchanges/strettos) are skipped --
    this section family is the raw-triple AUDIBLE PROBE, not the double-counterpoint tour."""
    s_deg, s_pl, s_dur = list(pair.subject_degrees), list(pair.subject_pitch_levels), list(pair.subject_durations)
    c_deg, c_pl, c_dur = list(pair.cs1_degrees), list(pair.cs1_pitch_levels), list(pair.cs1_durations)
    assert pair.cs2_degrees is not None and pair.cs2_durations is not None and pair.cs2_pitch_levels is not None
    x_deg, x_pl, x_dur = list(pair.cs2_degrees), list(pair.cs2_pitch_levels), list(pair.cs2_durations)
    swept = pair.gesture == UNMETERED_GESTURE
    tl = DemoTimeline(home_key=key, metre=metre, natural_minor=swept)
    tl.solo("1. Subject", degrees=s_deg, durations=s_dur, pitch_levels=s_pl,
            opening_octave=subject_octave(key, s_pl) if swept else SUBJECT_ANCHOR_OCT,
            channel=LEAD_CHANNEL, velocity=V_LEAD, role="Subject", seat=not swept)
    tl.solo("2. Countersubject 1", degrees=c_deg, durations=c_dur, pitch_levels=c_pl,
            opening_octave=SUBJECT_ANCHOR_OCT, channel=FOLLOW_CHANNEL, velocity=V_FOLLOW,
            role="Countersubject 1")
    tl.solo("3. Countersubject 2", degrees=x_deg, durations=x_dur, pitch_levels=x_pl,
            opening_octave=CS_ANCHOR_OCT, channel=2, velocity=V_CS2, role="Countersubject 2")
    # The COMBINATIONS: every vertical ordering of the three lines that certifies clean
    # (the home order first) -- the triple-counterpoint analogue of the 2-voice exchange.
    caps = triple_capabilities(pair=pair, key=key, metre=metre)
    n: int = 4
    for order in caps.clean_orders:
        label = (f"{n}. Triple (S / CS1 / CS2)" if order == (0, 1, 2)
                 else f"{n}. Combination: {order_label(order)}")
        tl.preseated(label, seated_order(pair=pair, order=order, key=key, metre=metre),
                     roles={0: [(0, "Subject")], 1: [(0, "Countersubject 1")],
                            2: [(0, "Countersubject 2")]})
        n += 1
    n = triple_duet_sections(tl=tl, pair=pair, first=n)
    # The SUBJECT's strettos (direct against a delayed copy, and against its own melodic
    # inversion) -- the subject is the pinned prize subject, so these are its capability. The
    # leader plays the bare statement: the triple composes through the weave, whose stretto has
    # no companion tail (module docstring), unlike the 2-voice demo's `_stretto_leader`.
    for off, _ov, q in pair.stretto_offsets:
        tl.pair_lines(f"{n}. Direct stretto @ {off} (q={round(float(q), 2)})", lines=[
            dict(degrees=s_deg, durations=s_dur, pitch_levels=s_pl,
                 opening_octave=SUBJECT_ANCHOR_OCT, channel=LEAD_CHANNEL, velocity=V_LEAD,
                 roles=[(0, "Subject (leader)")]),
            dict(degrees=s_deg, durations=s_dur, pitch_levels=s_pl,
                 opening_octave=SUBJECT_ANCHOR_OCT - 1, channel=FOLLOW_CHANNEL,
                 velocity=V_FOLLOW, offset=off, alteration=pair.subject_alteration, roles=[(0, "Subject (follower)")])])
        n += 1
    inv_deg, inv_pl = melodic_inversion(degrees=s_deg, pitch_levels=s_pl, opening_degree=s_deg[0])
    for off, _ov, q in pair.inversion_stretto_offsets:
        tl.pair_lines(f"{n}. Mirror stretto @ {off} (q={round(float(q), 2)})", lines=[
            dict(degrees=s_deg, durations=s_dur, pitch_levels=s_pl,
                 opening_octave=SUBJECT_ANCHOR_OCT, channel=LEAD_CHANNEL, velocity=V_LEAD,
                 roles=[(0, "Subject (leader)")]),
            dict(degrees=inv_deg, durations=s_dur, pitch_levels=inv_pl,
                 opening_octave=SUBJECT_ANCHOR_OCT, channel=FOLLOW_CHANNEL,
                 velocity=V_FOLLOW, offset=off,
                 roles=[(0, "Subject inverted (follower)")])])
        n += 1
    return tl


def build_demo(pair: GeneratedSubjectPair, brief: ResolvedBrief) -> DemoTimeline:
    """Lay out the full subject demonstration for *pair*. *brief* is accepted for a
    stable signature with the old writer, but the layout is a pure function of the pair
    (its lines, its certified invertibility shifts and stretto offsets)."""
    _ = brief  # the demo is a function of the pair alone; kept for signature parity
    key: str = canonical_key(pair.home_key)
    metre: tuple[int, int] = tuple(pair.metre)
    if pair.cs2_degrees is not None:
        return _build_triple_demo(key=key, metre=metre, pair=pair)
    s_deg, s_pl = list(pair.subject_degrees), list(pair.subject_pitch_levels)
    s_dur = list(pair.subject_durations)
    c_deg, c_pl = list(pair.cs1_degrees), list(pair.cs1_pitch_levels)
    c_dur = list(pair.cs1_durations)
    shifts: dict[int, int] = {int(iv): int(sh) for iv, sh in pair.inversion_shifts}
    strettos: list[tuple[Fraction, float]] = [(o, q) for o, _ov, q in pair.stretto_offsets]
    inv_deg, inv_pl = melodic_inversion(degrees=s_deg, pitch_levels=s_pl,
                                        opening_degree=s_deg[0])
    swept = pair.gesture == UNMETERED_GESTURE
    tl = DemoTimeline(home_key=key, metre=metre, natural_minor=swept)
    tl.solo("1. Subject", degrees=s_deg, durations=s_dur, pitch_levels=s_pl,
            opening_octave=subject_octave(key, s_pl) if swept else SUBJECT_ANCHOR_OCT,
            channel=LEAD_CHANNEL, velocity=V_LEAD, role="Subject", seat=not swept)
    tl.solo("2. Countersubject", degrees=c_deg, durations=c_dur, pitch_levels=c_pl,
            opening_octave=CS_ANCHOR_OCT, channel=FOLLOW_CHANNEL, velocity=V_FOLLOW,
            role="Countersubject")
    upright = realise_statement_voices(voices=[
        (s_deg, s_dur, s_pl, SUBJECT_ANCHOR_OCT, pair.subject_alteration),
        (c_deg, c_dur, c_pl, CS_ANCHOR_OCT, pair.cs1_alteration),
    ], key=key, metre=metre)
    tl.realised("3. Upright (S over CS)", upright,
                chan_by_voice={0: 0, 1: 1}, vel_by_voice={0: V_LEAD, 1: V_FOLLOW},
                roles={0: [(0, "Subject")], 1: [(0, "Countersubject")]})
    _emit_developments(
        tl, pair=pair, n=4, s_deg=s_deg, s_dur=s_dur, s_pl=s_pl,
        inv_deg=inv_deg, inv_pl=inv_pl,
        shifts=shifts, strettos=strettos,
        mirrors=[(o, q) for o, _ov, q in pair.inversion_stretto_offsets])
    if swept:
        emit_device_sections(tl, pair=pair)   # the transform devices: only the swept subjects' demos carry them
    return tl
