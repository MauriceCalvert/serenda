# lawcheck: M008 a prototype for the ear (analysis tool, operator ruling 2026-08-18): one function per law
"""The LAWS of the walking-bass prototype (design_fortspinnung.md S8.13.3, S8.13.5, S8.13.9).

`faults_of` is the verified list (S8.13.5): the weave gate's hard kinds (cadence-scoped kinds relaxed off a cadence),
the veto's hits, and every kind the piece checker reports, less the two the piece standard silences off a cadence,
the surface-end `final_sonority` and the WHOLE-PIECE kinds (S8.13.9 R4: read at piece level, never a local law).
The walk's own laws (N1-N4, the contour law, spacing, consonance on the beat, parallels) are the cheap filters run
before the checker; every one is a statement of S8.13.3.
"""
from __future__ import annotations

from fractions import Fraction

from checker.pair_scope import PAIR_DEFAULT
from checker.piece_checker import check_piece
from common.constants_piece import PAIR_GATE_HARD_KINDS, PIECE_CADENCE_SILENT_OFF_KINDS
from common.domain import Note
from weave.weave_gate import relaxed_kinds
from weave.weave_stamp import stamp_spans
from weave.weave_veto import veto_faults

WHOLE_PIECE: frozenset[str] = frozenset({"part_never_leads", "monotone_pitch_field", "unmarked_handoff",
                                         "bar_shape_repeat", "final_sonority"})
UNCOUNTED: frozenset[str] = WHOLE_PIECE | PIECE_CADENCE_SILENT_OFF_KINDS
CONSONANT: frozenset[int] = frozenset({0, 3, 4, 7, 8, 9})     # above the bass, mod 12 (a fourth is not)
PERFECT: frozenset[int] = frozenset({0, 7})
SPELLED: dict[int, frozenset[int]] = {1: frozenset({1, 2}), 2: frozenset({3, 4}), 3: frozenset({5}), 4: frozenset({7}),
                                      5: frozenset({8, 9}), 7: frozenset({12})}   # diatonic size -> lawful semitones
CIRCLE_SPAN: int = 4        # semitones: "within a third"
CIRCLE_REACH: int = 5       # quavers
LEAP_STEPS: int = 3         # diatonic: a fourth or more
STEP_MAX: int = 2


def faults_of(fr, notes: list[Note]) -> frozenset:
    """The verified list over *notes*, from ONE run of the piece checker: the weave gate's selection of it
    (`weave_gate.gate_faults` filters this same call: its hard kinds, the relaxed ones only inside a cadence span), every
    other kind it reports less UNCOUNTED, and the veto's hits."""
    if not notes:
        return frozenset()
    notes = sorted(notes, key=lambda n: (n.onset, n.voice, n.pitch))
    cx = fr.cx
    spans = stamp_spans(fr.stamps)
    relaxed = relaxed_kinds()
    out: set = set()
    for f in check_piece(notes=notes, metre=cx.metre, voice_ranges=cx.compass, pairs=PAIR_DEFAULT):
        hard = f.kind in PAIR_GATE_HARD_KINDS and (
            f.kind not in relaxed or any(lo <= f.onset < hi for lo, hi in spans))
        if hard or f.kind not in UNCOUNTED:
            out.add((f.kind, f.onset, tuple(f.voices)))
    out |= {("veto", repr(h)) for h in veto_faults(notes=notes, metre=cx.metre, veto=cx.veto)}
    return frozenset(out)


def _cached(fr, notes: list[Note]) -> frozenset:
    key = tuple(sorted((n.onset, n.voice, n.pitch, n.duration) for n in notes))
    cache = fr.__dict__.setdefault("_faults", {})
    if key not in cache:
        cache[key] = faults_of(fr, notes)
    return cache[key]


def added_faults(fr, new: list[Note], ctx: list[Note]) -> frozenset:
    """The faults *new* adds to *ctx* (the context's own faults memoised per frame)."""
    return faults_of(fr, ctx + new) - _cached(fr, ctx) if new else frozenset()


def spelled_ok(d_steps: int, semis: int) -> bool:
    """N4 and the leap law: a step, or a consonant leap within an octave, as spelled (never augmented/diminished)."""
    return semis in SPELLED.get(abs(d_steps), frozenset()) if d_steps else False


def sounding(notes: list[Note], voice: int, t: Fraction) -> Note | None:
    return next((n for n in notes if n.voice == voice and n.onset <= t < n.onset + n.duration), None)


def lowest_upper(uppers: list[Note], t: Fraction) -> int | None:
    pitches = [n.pitch for n in uppers if n.onset <= t < n.onset + n.duration]
    return min(pitches) if pitches else None


def circles(pitches: list[int]) -> list[int]:
    """Indices i where a CIRCLE closes: pitches[i] returns to a pitch within CIRCLE_REACH quavers, everything between
    within CIRCLE_SPAN of it."""
    out: list[int] = []
    for j in range(len(pitches)):
        for i in range(max(0, j - CIRCLE_REACH + 1), j - 1):
            if pitches[i] == pitches[j] and all(abs(p - pitches[i]) <= CIRCLE_SPAN for p in pitches[i + 1:j]):
                out.append(j)
                break
    return out


def step_turns(pos: list[int]) -> list[int]:
    """Indices i where the line turns between two diatonic steps (N1)."""
    ivs = [b - a for a, b in zip(pos, pos[1:])]
    return [i + 1 for i in range(len(ivs) - 1) if abs(ivs[i]) == 1 and abs(ivs[i + 1]) == 1 and ivs[i] * ivs[i + 1] < 0]


def aba_ok(pos: list[int]) -> bool:
    """N2: no a-b-a-b; an a-b-a by step only as a neighbour left by a leap of a fourth or more."""
    for i in range(len(pos) - 3):
        if pos[i] == pos[i + 2] and pos[i + 1] == pos[i + 3]:
            return False
    for i in range(len(pos) - 2):
        if pos[i] == pos[i + 2] and abs(pos[i + 1] - pos[i]) == 1:
            if i + 3 < len(pos) and abs(pos[i + 3] - pos[i + 2]) < LEAP_STEPS:
                return False
    return True


def against_uppers(bass: list[Note], uppers: list[Note], parts: tuple[int, ...], chord_at) -> bool:
    """Consonance on the beat, passing treatment off it, no crossing or meeting, no parallel perfects with either
    upper part (S8.13.3 'against the block'). An upper note that is itself a NON-CHORD tone of its slot (a suspension,
    an appoggiatura, a passing tone: admitted only where it resolves by step, S8.13.9 R7) carries the dissonance
    against the bass, as in Bach; the bass is held consonant with the CHORD tones above it (S8.13.10)."""
    for n in bass:
        low = lowest_upper(uppers, n.onset)
        if low is not None and n.pitch >= low:
            return False
    for i, n in enumerate(bass):
        on_beat = n.onset % Fraction(1, 4) == 0
        for v in parts:
            u = sounding(uppers, v, n.onset)
            if u is None or (u.pitch - n.pitch) % 12 in CONSONANT:  # lawcheck: L028 interval class above the bass
                continue
            if u.pitch % 12 not in chord_at(n.onset):  # lawcheck: L028 pitch class of the upper note
                continue
            if on_beat:
                return False
            if n.pitch % 12 in chord_at(n.onset):  # lawcheck: L028 an off-beat bass CHORD tone: arpeggiation, free
                continue
            prev = bass[i - 1] if i else None
            nxt = bass[i + 1] if i + 1 < len(bass) else None
            if prev is None or nxt is None or abs(n.pitch - prev.pitch) > STEP_MAX or abs(nxt.pitch - n.pitch) > STEP_MAX:
                return False
    for a, b in zip(bass, bass[1:]):
        for v in parts:
            ua, ub = sounding(uppers, v, a.onset), sounding(uppers, v, b.onset)
            if ua is None or ub is None or ua.pitch == ub.pitch or a.pitch == b.pitch:
                continue
            ia, ib = (ua.pitch - a.pitch) % 12, (ub.pitch - b.pitch) % 12  # lawcheck: L028 interval classes
            if ia == ib and ia in PERFECT:
                return False
    return True
