# lawcheck: M008 analysis/reporting tool -- one function per statistic, read-then-report
"""Why does the stretto certifier reject? A per-offset rejection census over a committed
DCP frame.

Read-then-report: reads a frame's ``subject_prizes.yaml``, rebuilds every row with
``pair_from_survivor`` and re-walks the certifier's own offset grid, classifying each
candidate delay by the FIRST gate that refuses it. It writes no manifest and promotes
nothing -- the numbers decide W7's option, they are not a dial (operator, 2026-09-19).

The gate's own helpers are imported, private ones included: a probe that re-implemented
the gate would be measuring a different gate. The classification order is
``evaluate_stretto_offset``'s, exactly.

Three passes per row, the three the sweep runs:
  self      subject vs its delayed copy      (viable_stretto_offsets, first half)
  answer    subject vs its tonal answer      (viable_stretto_offsets, second half)
  mirror    subject vs its melodic inversion (viable_inversion_stretto_offsets)

Melodic facts (suspension, resolution) are read off each voice's TRUE diatonic contour --
the row's ``subject_pitch_levels``, the answer's own levels, the inversion's own levels.
Since #0519 the certifier realises the same contour, so the probe's levels and the gate's
MIDI are two readings of one line rather than two different lines.

The suspension admission the probe used to MODEL (#0511's three variants) is now the live
gate's own `subject_checker_suspension.admits_suspension`, imported rather than restated:
the probe's register-based model of which voice is upper was measurably wrong on 164 of
12,878 strong-beat points, which is exactly the class of drift a second implementation
buys. What the variants measured is recorded in #0511 and is not a dial.

Usage:
    .venv/Scripts/python tools/research/probe_stretto_gate.py data/counterpoint/subjects/4-4_2bar_bar_2v
"""
import sys
import argparse
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

# Share the operational helper from the tools directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from blas_caps import cap_blas_threads

cap_blas_threads()   # before the engine (numpy/OpenBLAS) loads

import yaml

from common.domain import GeneratedSubjectPair, IntervalPoint, VoiceEvent
from counterpoint.stretto_tail import StatedLine, companion_line, lead_line, subject_line
from theory.harmony_degrees import answer_pitch_levels, melodic_inversion
from analysis.harmony.stretto_alignment import ALIGNED, align_verdict, note_placements
from theory.metre import is_strong_beat_onset
from subject_generator.subject_checker_pitch import diatonic_positions
from subject_generator.subject_checker_lockstep import (
    checkpoint_positions,
    has_diatonic_lockstep,
)
from subject_generator.subject_checker_suspension import (
    SuspensionVoice,
    admits_suspension,
)
from subject_generator.subject_checker_voices import (
    CHECKER_CS_REGISTER,
    CHECKER_LEAD_REGISTER,
    INVERTIBLE_CONSONANCE_ST,
    build_voice_events,
    compute_interval_sequence,
    detect_parallel_faults,
    find_common_offsets,
    sounding_index,
)
from subject_generator.subject_dcp_frame import PRIZES_MANIFEST
from subject_generator.subject_dcp_render import pair_from_survivor
from subject_generator.subject_dcp_stretto import (
    STRETTO_MIN_QUALITY,
    _MIN_OVERLAP_CHECKS,
    _check_verdict,
    _follower_onsets_aligned,
)
from subject_generator.subject_dcp_stretto_offsets import (
    _leader_onsets,
    viable_stretto_offsets,
)
from subject_generator.subject_dcp_stretto_rank import inversion_stretto_offsets

_TRITONE_ST: int = 6


@dataclass(frozen=True)
class Voice:
    """One realised line, the diatonic contour it was realised from (#0519), and that
    contour's absolute diatonic positions (the unit the lockstep gate reads, #0509)."""
    events: list[VoiceEvent]
    levels: list[int]
    positions: list[int]


def _suspension_voice(voice: Voice) -> SuspensionVoice:
    """The same line in the pair of readings the live suspension rule takes (#0511)."""
    return SuspensionVoice(events=voice.events, positions=voice.positions)


@dataclass(frozen=True)
class StrongPoint:
    """One strong-beat check point, with the facts the census reports about it.
    `sustains` is the bare fact that a voice attacked earlier and is still sounding -- the
    precondition of every suspension; `admitted` is the LIVE gate's own verdict."""
    interval_st: int
    leader_sustains: bool
    follower_sustains: bool
    admitted: bool


def _sustains(voice: Voice, onset: Fraction) -> bool:
    """Is this voice still sounding a note it attacked EARLIER -- i.e. straddling *onset*?
    The bare precondition of every suspension, before any resolution test."""
    return voice.events[sounding_index(events=voice.events, onset=onset)].onset < onset


def _strong_point(*, leader: Voice, follower: Voice, point: IntervalPoint) -> StrongPoint:
    """The facts at one strong-beat check point whose class is not an invertible consonance.

    `admitted` is `admits_suspension` -- the certifier's own rule, imported, never a second
    model of it. The two `sustains` flags stay because they answer the question the numbers
    turn on: a suspension needs a note that straddles the other voice's attack, and most
    rejecting points have no such note in either voice."""
    klass: int = point.interval_st % 12  # lawcheck: L028 pitch-class wrap of a semitone interval (an identity, not a clock)
    return StrongPoint(
        interval_st=klass,
        leader_sustains=_sustains(voice=leader, onset=point.onset),
        follower_sustains=_sustains(voice=follower, onset=point.onset),
        admitted=admits_suspension(
            leader=_suspension_voice(leader), follower=_suspension_voice(follower),
            onset=point.onset, interval_st=klass),
    )


@dataclass(frozen=True)
class OffsetVerdict:
    """One candidate delay: which gate refused it, and what the strong-beat gate saw."""
    reason: str
    strong_rejects: tuple[StrongPoint, ...]
    quality: Fraction
    points: int


def _quality_of(
    *, leader: Voice, follower: Voice, points: list[IntervalPoint],
    metre: tuple[int, int],
) -> Fraction:
    """Quality over the whole overlap, exactly as `evaluate_stretto_offset` counts it: an
    ADMITTED strong-beat suspension falls through to the weak branch, so it lowers quality
    rather than rejecting the offset."""
    consonant: int = 0
    for p in points:
        klass: int = p.interval_st % 12  # lawcheck: L028 pitch-class wrap of a semitone interval (an identity, not a clock)
        strong: bool = is_strong_beat_onset(p.onset, metre)
        _, delta, _ = _check_verdict(
            is_strong=strong, interval_st=klass,
            suspended=strong and klass not in INVERTIBLE_CONSONANCE_ST
            and admits_suspension(
                leader=_suspension_voice(leader), follower=_suspension_voice(follower),
                onset=p.onset, interval_st=klass))
        consonant += delta
    return Fraction(consonant, len(points))


def _overlap_points(
    *, leader: Voice, follower: Voice,
) -> list[IntervalPoint]:
    """The certifier's own check points for this pairing."""
    common: list[Fraction] = find_common_offsets(
        events_a=leader.events, events_b=follower.events)
    return compute_interval_sequence(
        events_a=leader.events, events_b=follower.events, common_offsets=common)


def _strong_dissonances(
    *, points: list[IntervalPoint], metre: tuple[int, int],
) -> list[IntervalPoint]:
    """Every strong-beat check point whose class is not an invertible consonance -- the
    points the strong-beat gate must judge, the admitted suspensions among them."""
    return [
        p for p in points
        if is_strong_beat_onset(p.onset, metre)
        and p.interval_st % 12 not in INVERTIBLE_CONSONANCE_ST  # lawcheck: L028 pitch-class wrap of a semitone interval (an identity, not a clock)
    ]


def _has_weak_tritone(*, points: list[IntervalPoint], metre: tuple[int, int]) -> bool:
    """A tritone on a weak beat, which the gate rejects unconditionally."""
    return any(
        not is_strong_beat_onset(p.onset, metre) and p.interval_st % 12 == _TRITONE_ST  # lawcheck: L028 pitch-class wrap of a semitone interval (an identity, not a clock)
        for p in points)


def _spans(voice: Voice) -> list[tuple[Fraction, Fraction]]:
    """A realised voice as the bare (onset, end) spans the alignment rule reads."""
    return [(e.onset, e.end) for e in voice.events]


def align_reason(leader: Voice, follower: Voice) -> str:
    """WHICH clause of the follower-onset gate refuses, by name
    (analysis.harmony.stretto_alignment -- the same walk, one home for corpus and library)."""
    return align_verdict(leader=_spans(leader), follower=_spans(follower))


def _aligned(*, leader: Voice, follower: Voice, relax_tail: bool) -> bool:
    """The alignment verdict, optionally with the TAIL clause relaxed. The gate refuses a
    follower onset later than the leader's last onset because its lookahead returns nothing,
    although no leader attack remains there to be straddled; `relax_tail` asks what the gate
    would admit if that branch let the note through, leaving the straddle rule untouched."""
    if not relax_tail:
        return align_verdict(leader=_spans(leader), follower=_spans(follower)) == ALIGNED
    placed: dict[str, int] = note_placements(
        leader=_spans(leader), follower=_spans(follower))
    return placed["straddle"] == 0


def classify_offset(
    *, statement: Voice, leader: Voice, follower: Voice, offset: Fraction,
    metre: tuple[int, int], key: str, relax_tail: bool = False,
) -> OffsetVerdict:
    """Classify one delay by the FIRST gate that refuses it, in evaluate_stretto_offset's
    own order, and collect every strong-beat point the current gate rejects on.

    *statement* is the leader's own statement, which the alignment rule reads; *leader* is the
    whole line it plays, the companion tail over the follower's overhang included, which every
    harmonic gate reads (2026-09-22, `counterpoint.stretto_tail.lead_line`)."""
    if not _aligned(leader=statement, follower=follower, relax_tail=relax_tail):
        return OffsetVerdict(
            f"align:{align_reason(leader=statement, follower=follower)}", (), Fraction(0), 0)
    common: list[Fraction] = find_common_offsets(
        events_a=leader.events, events_b=follower.events)
    if len(common) < _MIN_OVERLAP_CHECKS:
        return OffsetVerdict("few_points", (), Fraction(0), len(common))
    points: list[IntervalPoint] = _overlap_points(leader=leader, follower=follower)
    if detect_parallel_faults(
            points=points, treatment="stretto", key=key, stretto_offset=offset):
        return OffsetVerdict("parallel", (), Fraction(0), len(points))
    if has_diatonic_lockstep(
            points_a=checkpoint_positions(
                events=leader.events, positions=leader.positions, common_offsets=common),
            points_b=checkpoint_positions(
                events=follower.events, positions=follower.positions,
                common_offsets=common)):
        return OffsetVerdict("lockstep", (), Fraction(0), len(points))
    facts: tuple[StrongPoint, ...] = tuple(
        _strong_point(leader=leader, follower=follower, point=p)
        for p in _strong_dissonances(points=points, metre=metre))
    quality: Fraction = _quality_of(
        leader=leader, follower=follower, points=points, metre=metre)
    if any(not f.admitted for f in facts):
        return OffsetVerdict("strong_dissonance", facts, quality, len(points))
    if _has_weak_tritone(points=points, metre=metre):
        return OffsetVerdict("weak_tritone", facts, quality, len(points))
    if quality < STRETTO_MIN_QUALITY:
        return OffsetVerdict("quality", facts, quality, len(points))
    return OffsetVerdict("viable", facts, quality, len(points))


def _voice(
    *, degrees: list[int], durations: list[Fraction], levels: list[int],
    offset: Fraction, key: str, register: tuple[int, int], alteration: list[int] | None,
) -> Voice:
    """One realised voice plus its true contour."""
    return Voice(
        events=build_voice_events(
            degrees=list(degrees), pitch_levels=list(levels), durations=list(durations),
            onset_offset=offset, key=key, reference_reg=register, alterations=alteration),
        levels=list(levels),
        positions=diatonic_positions(
            degrees=list(degrees), pitch_levels=list(levels), key=key, register=register),
    )


def _answer_levels(pair: GeneratedSubjectPair) -> list[int]:
    """The answer's TRUE contour, from the system's single source of truth for it
    (theory.harmony_degrees.answer_pitch_levels, #0056) -- the same contour the certifier
    now realises, so probe and gate cannot drift apart."""
    return answer_pitch_levels(
        subject_degrees=list(pair.subject_degrees),
        answer_degrees=list(pair.answer_degrees),
        subject_pitch_levels=list(pair.subject_pitch_levels))


def _follower(
    *, pair: GeneratedSubjectPair, which: str, offset: Fraction,
) -> Voice:
    """The follower voice of one pass, realised at *offset* in the checker's CS register."""
    assert which in ("self", "answer", "mirror"), f"unknown pass {which!r}"
    if which == "self":
        return _voice(
            degrees=list(pair.subject_degrees), durations=list(pair.subject_durations),
            levels=list(pair.subject_pitch_levels), offset=offset, key=pair.home_key,
            register=CHECKER_CS_REGISTER, alteration=pair.subject_alteration)
    if which == "answer":
        return _voice(
            degrees=list(pair.answer_degrees), durations=list(pair.answer_durations),
            levels=_answer_levels(pair), offset=offset, key=pair.home_key,
            register=CHECKER_CS_REGISTER, alteration=pair.answer_alteration)
    inv_degrees, inv_levels = melodic_inversion(
        degrees=pair.subject_degrees, pitch_levels=pair.subject_pitch_levels,
        opening_degree=pair.subject_degrees[0])
    return _voice(
        degrees=inv_degrees, durations=list(pair.subject_durations), levels=inv_levels,
        offset=offset, key=pair.home_key, register=CHECKER_CS_REGISTER, alteration=None)


def walk_pass(
    *, pair: GeneratedSubjectPair, which: str, relax_tail: bool = False,
) -> list[tuple[Fraction, OffsetVerdict]]:
    """Every candidate delay of one pass and its verdict. The delay grid and the half-span
    tightness bound are the offset walker's own (subject_dcp_stretto_offsets)."""
    span: Fraction = sum(pair.subject_durations, Fraction(0))
    statement: Voice = _voice(
        degrees=list(pair.subject_degrees), durations=list(pair.subject_durations),
        levels=list(pair.subject_pitch_levels), offset=Fraction(0), key=pair.home_key,
        register=CHECKER_LEAD_REGISTER, alteration=pair.subject_alteration)
    out: list[tuple[Fraction, OffsetVerdict]] = []
    for offset in _leader_onsets(durations=list(pair.subject_durations)):
        if offset > span / 2:
            break
        # The answer pass keeps the bare statement: no treatment renders an answer follower
        # at a delay, so there is no overhang to judge (subject_dcp_stretto_offsets).
        lead: StatedLine = lead_line(
            subject=subject_line(pair), companion=companion_line(pair), delay=offset)
        leader: Voice = statement if which == "answer" else _voice(
            degrees=list(lead.degrees), durations=list(lead.durations),
            levels=list(lead.pitch_levels), offset=Fraction(0), key=pair.home_key,
            register=CHECKER_LEAD_REGISTER,
            alteration=None if lead.alteration is None else list(lead.alteration))
        follower: Voice = _follower(pair=pair, which=which, offset=offset)
        out.append((offset, classify_offset(
            statement=statement, leader=leader, follower=follower, offset=offset,
            metre=pair.metre, key=pair.home_key, relax_tail=relax_tail)))
    return out


def step_share(levels: list[int]) -> float:
    """The share of adjacent melodic intervals that are a single diatonic STEP -- the line's
    conjunctness, read off the true contour. Bob's "one conjunct step in ten notes" is this
    number, and P5 asks whether the gate selects against it."""
    assert len(levels) > 1, "a one-note line has no melodic interval"
    moves: list[int] = [abs(b - a) for a, b in zip(levels, levels[1:])]
    return sum(1 for m in moves if m == 1) / len(moves)


def _rows(manifest: dict) -> list[dict]:
    """Every distinct survivor row: the ranked `subjects:` span unioned with the full
    `prizes:` span, deduped on subject identity (dcp_rerank_manifest._load_rows)."""
    seen: set[tuple] = set()
    out: list[dict] = []
    for r in (manifest.get("subjects") or []) + (manifest.get("prizes") or []):
        identity: tuple = (
            r["home_mode"], tuple(r["subject_degrees"]),
            tuple(r["subject_durations"]), tuple(r["subject_pitch_levels"]))
        if identity in seen:
            continue
        seen.add(identity)
        out.append(r)
    return out


@dataclass(frozen=True)
class RowCensus:
    """One row's whole census: every pass's candidate delays and their verdicts."""
    stem: str
    step_share: float
    notes: int
    values: int
    invertible_at: tuple[int, ...]
    placements: list[dict[str, int]]
    passes: dict[str, list[tuple[Fraction, OffsetVerdict]]]


def _placements(*, pair: GeneratedSubjectPair) -> list[dict[str, int]]:
    """Every self-pass delay's follower-note placement census (not short-circuited)."""
    span: Fraction = sum(pair.subject_durations, Fraction(0))
    leader: Voice = _voice(
        degrees=list(pair.subject_degrees), durations=list(pair.subject_durations),
        levels=list(pair.subject_pitch_levels), offset=Fraction(0), key=pair.home_key,
        register=CHECKER_LEAD_REGISTER, alteration=pair.subject_alteration)
    out: list[dict[str, int]] = []
    for offset in _leader_onsets(durations=list(pair.subject_durations)):
        if offset > span / 2:
            break
        out.append(note_placements(
            leader=_spans(leader),
            follower=_spans(_follower(pair=pair, which="self", offset=offset))))
    return out


def census_row(*, row: dict, frame: dict, relax_tail: bool = False) -> RowCensus:
    """Rebuild one manifest row and walk all three passes."""
    pair, _brief = pair_from_survivor(row, frame)
    return RowCensus(
        stem=str(row.get("stem") or "?"),
        step_share=step_share(list(pair.subject_pitch_levels)),
        notes=len(pair.subject_degrees),
        values=len(set(pair.subject_durations)),
        invertible_at=tuple(int(d) for d in (row.get("invertible_at") or [])),
        placements=_placements(pair=pair),
        passes={w: walk_pass(pair=pair, which=w, relax_tail=relax_tail)
                for w in ("self", "answer", "mirror")},
    )


def _certified(census: RowCensus) -> tuple[bool, bool]:
    """(self-stretto, mirror-stretto) for one row. A self-stretto needs an offset viable
    against BOTH the delayed copy and the answer -- the sweep's double gate
    (viable_stretto_offsets)."""
    answered: set[Fraction] = {
        off for off, v in census.passes["answer"] if v.reason == "viable"}
    selves: set[Fraction] = {
        off for off, v in census.passes["self"] if v.reason == "viable"}
    mirrors: set[Fraction] = {
        off for off, v in census.passes["mirror"] if v.reason == "viable"}
    return bool(selves & answered), bool(mirrors)


def _reason_table(censuses: list[RowCensus], which: str) -> Counter:
    """The offset-level reason histogram for one pass."""
    table: Counter = Counter()
    for c in censuses:
        for _off, verdict in c.passes[which]:
            table[verdict.reason] += 1
    return table


def _strong_profile(censuses: list[RowCensus]) -> tuple[Counter, Counter, Counter]:
    """(points-per-rejecting-offset, interval class of every strong dissonance the gate met,
    the class of those it ADMITTED as a suspension) over the SELF pass."""
    per_offset: Counter = Counter()
    classes: Counter = Counter()
    admitted: Counter = Counter()
    for c in censuses:
        for _off, verdict in c.passes["self"]:
            if verdict.reason != "strong_dissonance":
                continue
            per_offset[len(verdict.strong_rejects)] += 1
            for sp in verdict.strong_rejects:
                classes[sp.interval_st] += 1
                admitted[sp.interval_st] += int(sp.admitted)
    return per_offset, classes, admitted


def _sustain_profile(censuses: list[RowCensus]) -> Counter:
    """WHY so few strong-beat dissonances are suspensions: at each point of a rejecting
    offset, is either voice SUSTAINING across it at all? A suspension needs a note that
    straddles the other voice's attack, and most points have none in either voice."""
    tally: Counter = Counter()
    for c in censuses:
        for _off, verdict in c.passes["self"]:
            if verdict.reason != "strong_dissonance":
                continue
            for sp in verdict.strong_rejects:
                tally["points"] += 1
                tally["leader sustains"] += int(sp.leader_sustains)
                tally["follower sustains"] += int(sp.follower_sustains)
                tally["neither sustains"] += int(
                    not sp.leader_sustains and not sp.follower_sustains)
                tally["ADMITTED"] += int(sp.admitted)
    return tally


def _reaching(census: RowCensus, which: str) -> int:
    """How many of a row's delays reach the harmony at all (past the alignment gate)."""
    return sum(1 for _o, v in census.passes[which]
               if not v.reason.startswith("align") and v.reason != "few_points")


def _straddle_report(censuses: list[RowCensus]) -> None:
    """HOW MUCH straddling each refused delay actually does. The gate demands ZERO straddles
    across the whole overlap; Bach's own two-voice texture straddles on about a tenth of its
    off-grid notes (data/mined/*/stretto_alignment.yaml), so a long overlap fails a rate he
    exceeds. A delay refused on ONE straddle of many notes is the shape that matters."""
    counts: Counter = Counter()
    off_grid: int = 0
    straddles: int = 0
    for c in censuses:
        for placed in c.placements:
            if not placed["straddle"]:
                continue
            counts[placed["straddle"]] += 1
            off_grid += placed["nested"] + placed["straddle"] + placed["past_last_onset"]
            straddles += placed["straddle"]
    share: float = -1.0 if not off_grid else straddles / off_grid
    print("  -- straddles per REFUSED delay: "
          + ", ".join(f"{n}:{counts[n]}" for n in sorted(counts))
          + f"   (straddles / off-grid follower notes in those delays: {share:.3f})")


def _rhythm_report(censuses: list[RowCensus]) -> None:
    """The mechanism: a subject delayed against a copy of itself lands ON the leader's grid
    at every delay when its notes share ONE value, and off it otherwise. Bach's measured
    invention subjects are 5-of-6 single-valued (data/mined/inventions/stretto_alignment.yaml);
    the operator's 2026-09-15 subject rule requires OURS to use at least two before the close."""
    counts: list[int] = sorted({c.values for c in censuses})
    print("  -- by DISTINCT NOTE VALUES in the subject (the align mechanism)")
    print("     " + "values".ljust(8) + "rows".rjust(6) + "delays".rjust(8)
          + "past align".rjust(12) + "share".rjust(8) + "certified".rjust(11))
    for n in counts:
        rows: list[RowCensus] = [c for c in censuses if c.values == n]
        delays: int = sum(len(c.passes["self"]) for c in rows)
        past: int = sum(_reaching(c, "self") for c in rows)
        cert: int = sum(1 for c in rows if _certified(c)[0])
        share: float = -1.0 if not delays else past / delays
        print(f"     {n:<8d}{len(rows):6d}{delays:8d}{past:12d}{share:8.3f}{cert:11d}")


def _mean(values: list[float]) -> float:
    """Arithmetic mean; an empty series reports -1.0 so it cannot be mistaken for a share."""
    if not values:
        return -1.0
    return sum(values) / len(values)


def _report(*, frame_dir: Path, censuses: list[RowCensus]) -> None:
    """The whole census, printed. L016 sanctioned: a read-then-report CLI's own stdout."""
    print(f"\n=== {frame_dir.name}   rows {len(censuses)}   "
          f"offsets/row {_mean([float(len(c.passes['self'])) for c in censuses]):.1f}")
    for which in ("self", "answer", "mirror"):
        table: Counter = _reason_table(censuses, which)
        print(f"  -- {which} pass: {sum(table.values())} candidate delays")
        for k, n in table.most_common():
            print("     " + k.ljust(20) + f"{n:11d}")
    flags: list[tuple[bool, bool]] = [_certified(c) for c in censuses]
    prizes: int = sum(
        1 for c, (sf, mf) in zip(censuses, flags)
        if sf and mf and 10 in c.invertible_at and 12 in c.invertible_at)
    print("  -- rows certified (self = viable vs BOTH copy and answer): "
          f"self-stretto {sum(1 for s, _ in flags if s)}   "
          f"mirror {sum(1 for _, m in flags if m)}   PRIZE {prizes}")
    per_offset, classes, admitted = _strong_profile(censuses)
    print("  -- strong-beat rejections (self pass): rejecting points per offset "
          + ", ".join(f"{n}:{per_offset[n]}" for n in sorted(per_offset)))
    print("     interval class    " + "".join(f"{c:6d}" for c in sorted(classes)))
    print("     points            " + "".join(f"{classes[c]:6d}" for c in sorted(classes)))
    print("     admitted          " + "".join(f"{admitted[c]:6d}" for c in sorted(classes)))
    sustain: Counter = _sustain_profile(censuses)
    print("     " + "  ".join(f"{k} {sustain[k]}" for k in (
        "points", "neither sustains", "leader sustains", "follower sustains",
        "ADMITTED")))
    reach: list[RowCensus] = [c for c in censuses if _reaching(c, "self") > 0]
    print(f"  -- rows whose delays reach the harmony at all (past align): "
          f"{len(reach)} of {len(censuses)}")
    _straddle_report(censuses)
    _rhythm_report(censuses)
    _step_report(censuses)
    _step_report(reach, label="   [rows past align only]")


def _step_report(censuses: list[RowCensus], label: str = "") -> None:
    """P5: is the gate a step filter? Conjunctness of the rows it certifies against the rest."""
    if not censuses:
        return
    today: list[tuple[bool, bool]] = [_certified(c) for c in censuses]
    has: list[float] = [c.step_share for c, (s, _) in zip(censuses, today) if s]
    hasnt: list[float] = [c.step_share for c, (s, _) in zip(censuses, today) if not s]
    mir: list[float] = [c.step_share for c, (_, m) in zip(censuses, today) if m]
    print(f"  -- step share (adjacent diatonic intervals that are ONE step){label}")
    print(f"     all rows                {_mean([c.step_share for c in censuses]):.3f}"
          f"   (n={len(censuses)})")
    print(f"     rows WITH a self-stretto{_mean(has):8.3f}   (n={len(has)})")
    print(f"     rows WITHOUT one        {_mean(hasnt):8.3f}   (n={len(hasnt)})")
    print(f"     rows with a mirror      {_mean(mir):8.3f}   (n={len(mir)})")


def verify(*, row: dict, frame: dict) -> tuple[int, int]:
    """Falsifiability: the probe's own verdicts must reproduce the live certifier exactly.
    Returns (offsets compared, disagreements) over both the double-gated self walk and the
    mirror walk. A non-zero disagreement means the probe is measuring a different gate."""
    pair, _brief = pair_from_survivor(row, frame)
    census: RowCensus = census_row(row=row, frame=frame)
    live_self: set[Fraction] = {
        r.offset for r in viable_stretto_offsets(
            subject_degrees=pair.subject_degrees,
            subject_pitch_levels=list(pair.subject_pitch_levels),
            subject_durations=pair.subject_durations,
            answer_degrees=pair.answer_degrees,
            answer_pitch_levels=_answer_levels(pair),
            answer_durations=pair.answer_durations,
            metre=pair.metre, key=pair.home_key, companion=companion_line(pair),
            subject_alteration=pair.subject_alteration,
            answer_alteration=pair.answer_alteration)}
    live_mirror: set[Fraction] = {r.offset for r in inversion_stretto_offsets(pair=pair)}
    mine_self: set[Fraction] = {
        off for off, v in census.passes["self"] if v.reason == "viable"
    } & {off for off, v in census.passes["answer"] if v.reason == "viable"}
    mine_mirror: set[Fraction] = {
        off for off, v in census.passes["mirror"] if v.reason == "viable"}
    leader: Voice = _voice(
        degrees=list(pair.subject_degrees), durations=list(pair.subject_durations),
        levels=list(pair.subject_pitch_levels), offset=Fraction(0), key=pair.home_key,
        register=CHECKER_LEAD_REGISTER, alteration=pair.subject_alteration)
    align_bad: int = 0
    for offset, _v in census.passes["self"]:
        follower: Voice = _follower(pair=pair, which="self", offset=offset)
        restated: bool = align_reason(leader=leader, follower=follower) == ALIGNED
        align_bad += int(restated != _follower_onsets_aligned(leader.events, follower.events))
    compared: int = len(census.passes["self"]) + len(census.passes["mirror"])
    return compared, len(live_self ^ mine_self) + len(live_mirror ^ mine_mirror) + align_bad


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Per-offset stretto-gate rejection census over a committed DCP frame")
    parser.add_argument("frame_dir", type=Path, nargs="+",
                        help="committed frame dir(s) holding subject_prizes.yaml")
    parser.add_argument("--relax-tail", action="store_true",
                        help="census with the past_last_onset clause relaxed, to price it")
    parser.add_argument("--verify", action="store_true",
                        help="check the probe reproduces the live certifier, and report only that")
    parser.add_argument("--limit", type=int, default=0,
                        help="census only the first N rows of each frame (0 = all)")
    args = parser.parse_args()
    for frame_dir in args.frame_dir:
        manifest_path: Path = frame_dir / PRIZES_MANIFEST
        assert manifest_path.is_file(), (
            f"no {PRIZES_MANIFEST} in {frame_dir} -- pass a committed frame directory")
        manifest: dict = yaml.load(
            manifest_path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)
        rows: list[dict] = _rows(manifest)
        if args.limit:
            rows = rows[:args.limit]
        if args.verify:
            checked: list[tuple[int, int]] = [
                verify(row=r, frame=manifest["frame"]) for r in rows]
            bad: int = sum(d for _c, d in checked)
            print(f"{frame_dir.name}: {len(rows)} rows, "
                  f"{sum(c for c, _d in checked)} offsets, DISAGREEMENTS {bad}")
            assert bad == 0, (
                f"the probe disagrees with the live certifier on {bad} offsets of "
                f"{frame_dir} -- it is measuring a different gate and its numbers are void")
            continue
        censuses: list[RowCensus] = [
            census_row(row=r, frame=manifest["frame"], relax_tail=args.relax_tail)
            for r in rows]
        _report(frame_dir=frame_dir, censuses=censuses)


if __name__ == "__main__":
    main()
