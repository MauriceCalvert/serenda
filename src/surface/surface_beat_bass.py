"""`beat_bass` -- the left hand that MOVES on the beat (surface_algebra.md S4.4; scarlatti_genre.md S2.7, S4 G3).

One chord tone on each onset of the bar's planned LEFT-HAND CELL (`FigurePlan.lower_cells`, drawn from the corpus's
left-hand bars: 3/8 three 8ths 40%, a held bar 25%, quarter + 8th 14%, six 16ths 14%), laid as ONE legal line over the
span by the gait's own search (`gait.gait_bass._gait_bass_line`: a chord tone below the lead, consonant
under it, parallel-clean, imperfect at both span seams, the piece's first sonority on its root), with the MOTION
preference (`GaitBassBeat.prefer_motion`): the bar's first pulse prefers the root, every pulse prefers a pitch other
than the bass before it, nearest first. The gait ranks the root first on every pulse, which is the one-pitch drum Bob
named (G1); measured, a left-hand bar of one repeated pitch is 14% of the corpus's 3/8 bars. `bass_line` -- the root
re-struck on each pulse -- is that drum by construction.

PRICED (G3d.2p, `docs/Tier3_Design/scarlatti_grips/design_g3d2.md` S4.3, operator ruling G-3): the line is the
least-WARNING legal line (`gait.gait_bass_priced.priced_line`), each note priced by the checker's `beat_octaves` and
`metric_parallels` arrivals it decides against the lead (`surface.surface_beat_bass_price`); among the least-warning
lines, the motion preference above orders the choice. Legality is the gait's, unchanged; the gait itself keeps
`_gait_bass_line`. The line is hard on the checker's `literal_repeat` (an ERROR, #528): a prefix whose last note
completes a three-copy loop of the bass placed so far is refused (`surface.surface_beat_bass_loops`).

The bass seats in the frame's bass band (`two_voice`: the bass part's planning band) around each bar's seated root
(`MelodyFrame.bass_base`). The injected voicer is inert (the line search owns the voicing); the span's seams are
guarded inside the search, and `placed` is read only for its bass, the stream the loop refusal continues.
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from common.domain import HarmonicGrid, Note
from common.domain_presence import PresenceRest
from checker.piece_checker_sonority import steps_on_any
from gait.gait_bass import GaitBassBeat
from gait.gait_bass_priced import priced_line
from common.domain_figure_plan import FigurePlan
from gait.gait_span import _bass_beats
from register.skeleton import key_pos_midi
from theory.grid_harmony import slot_at
from theory.harmony_scale import parse_key

_DOMINANT_SEMITONES: int = 7   # the dominant's root above the tonic

from surface.surface_beat_bass_loops import loop_refusal, sounding_notes
from surface.surface_beat_bass_price import warning_units
from surface.surface_types import RawNote, RawVoices, SurfaceFrame


def _closes_authentically(*, grid: HarmonicGrid, last: Fraction, end: Fraction) -> bool:
    """Whether the span's last pulse sounds its key's dominant and the bar after the span opens on a TONIC-function
    slot in that key -- an authentic close across the barline (a downbeat arrival's)."""
    if end >= grid.slots[-1].end:
        return False
    here, after = slot_at(grid=grid, onset=last), slot_at(grid=grid, onset=end)
    tonic_pc, _mode = parse_key(here.local_key)
    return (here.root_pc == (tonic_pc + _DOMINANT_SEMITONES) % 12  # lawcheck: L028 pitch class plus an interval, mod 12
            and after.start == end and after.function == "T" and after.local_key == here.local_key)


def _leaps_on(*, events: list[RawNote], at: Fraction, pitch: int) -> bool:
    """Whether the lead strikes *pitch* at *at* and its next attack lies no step from it (`GaitBassBeat.mel_leaps_on`):
    the checker's own step-on test (`steps_on_any`), a last note leaping by definition."""
    if not any(e[0] == at and e[2] == pitch for e in events):
        return False
    after: list[Fraction] = sorted({e[0] for e in events if e[0] > at})
    return not steps_on_any(nxt=tuple(e[2] for e in events if after and e[0] == after[0]), pitch=pitch)


def beat_bass(
    *, lead: list[RawNote], span, frame: SurfaceFrame, grid: HarmonicGrid,
    ranges: dict[int, tuple[int, int]], voicer, placed: list = (), rests: tuple[PresenceRest, ...] = (),
    following: list[Note] = (),
) -> RawVoices:
    """The moving bass under *lead* (module docstring), as the frame's single accompaniment voice."""
    assert len(frame.acc_voices) == 1, (
        f"beat_bass is ONE bass line under the lead; the register layout gives {len(frame.acc_voices)} accompaniment "
        f"voices -- declare `register: two_voice`")
    plan: FigurePlan | None = span.figure_plan
    assert plan is not None, (
        f"beat_bass strikes on the piece's planned left-hand cells (spec.figure_plan.lower_cells) and the planner drew "
        f"none for the span at bar {span.start_bar} (planner.figure_plan) -- fix the planner, never default a rhythm")
    mf = frame.melody_frame
    bass_voice: int = frame.acc_voices[0]
    lo, hi = ranges[bass_voice]
    events: list[RawNote] = sorted(lead)
    segments: list[list[GaitBassBeat]] = [[]]
    beats = segments[-1]
    for i in range(span.bars):
        cell: tuple[Fraction, ...] = plan.lower_cells[span.start_bar - 1 + i]
        offsets: list[Fraction] = [sum(cell[:j], Fraction(0)) for j in range(len(cell))]
        bar_start: Fraction = (mf.start_bar - 1 + i) * mf.bar_length
        bar_end: Fraction = bar_start + mf.bar_length
        silent = any(r.part == bass_voice and r.start <= bar_start < r.end for r in rests)
        if silent:
            if beats:
                beats = []
                segments.append(beats)
            continue
        pos_midi = key_pos_midi(mf.local_keys[i])
        mel_bar: list[RawNote] = [e for e in events if bar_start <= e[0] < bar_end]
        assert mel_bar and mel_bar[0][0] == bar_start, (
            f"beat_bass needs the lead to strike bar {mf.start_bar + i}'s downbeat (its first pulse's vertical); "
            f"the deployment left it {mel_bar[:1]}")
        beats.extend(_bass_beats(
            i=i, n=span.bars, bar_start=bar_start, bar_end=bar_end, strong_offsets=offsets, mel_bar=mel_bar,
            mel_events=events, bass_base_pos=mf.bass_base[i], target_midi=pos_midi(mf.bass_base[i]),
            inst_low=lo, inst_high=hi, pos_midi=pos_midi, prefer_motion=True,
        ))
    return {bass_voice: _lines(segments=segments, events=events, frame=mf, grid=grid, bars=span.bars, placed=placed,
                               following=following, voice=bass_voice)}


def _lines(*, segments: list[list[GaitBassBeat]], events: list[RawNote], frame, grid: HarmonicGrid, bars: int,
           placed: list[Note], following: list[Note], voice: int) -> list[RawNote]:
    """Each segment's line, in order. The compass is the SOUNDING pitch's: each pulse knows the natural pcs its slot
    raises (GaitBassBeat.raised_pcs); and the keys the right hand strikes while the pulse holds, which the left hand may
    not hold (struck_over). The literal-loop refusal reads the bass placed so far (#528): the piece's (the spans and
    stamps before this span, when they run up to it), then each earlier segment's; the last segment continues into the
    stamp that follows, when the bass sounds up to it."""
    span_start: Fraction = (frame.start_bar - 1) * frame.bar_length
    span_end: Fraction = span_start + bars * frame.bar_length
    abuts: bool = bool(placed) and max(n.onset + n.duration for n in placed) == span_start
    context: list[Note] = [n for n in placed if n.voice == voice] if abuts else []
    out: list[RawNote] = []
    for segment in (s for s in segments if s):
        last: bool = segment is segments[-1]
        reaches: bool = last and segment[-1].onset + segment[-1].duration == span_end
        notes, sounded = _placed_bass(
            beats=segment, events=events, frame=frame, grid=grid, last_segment=last, context=context,
            after=[n for n in following if n.voice == voice] if reaches else [], voice=voice)
        out.extend(notes)
        context = context + sounded
    return out


def _placed_bass(*, beats: list[GaitBassBeat], events: list[RawNote], frame, grid: HarmonicGrid, last_segment: bool,
                 context: list[Note], after: list[Note], voice: int) -> tuple[list[RawNote], list[Note]]:
    beats = [replace(b, raised_pcs=slot_at(grid=grid, onset=b.onset).raised_natural_pcs,
                     struck_over=frozenset(e[2] for e in events if b.onset < e[0] < b.onset + b.duration),
                     mel_leaps_on=_leaps_on(events=events, at=b.onset, pitch=b.mel_midi))
             for b in beats]
    # A span that hands its dominant to a DOWNBEAT ARRIVAL (periodic.build_spans' dominant close; templates.yaml
    # `arrivo_*`) closes AUTHENTICALLY across its barline: V -> I with the dominant's ROOT in the bass, by definition of
    # the close. Its last pulse plants that root (the screen: a leading-tone bass doubled the right hand's 7 -> 1 into
    # every arrival, beat octaves C#5/C#3 -> D5/D3).
    end = beats[-1].onset + beats[-1].duration
    if last_segment and _closes_authentically(grid=grid, last=beats[-1].onset, end=end):
        beats[-1] = replace(beats[-1], require_root=True)
    line: list[int] | None = priced_line(
        beats=beats, price=warning_units(lead=events, beats=beats, metre=frame.metre),
        refuse=loop_refusal(beats=beats, context=context, after=after, voice=voice, metre=frame.metre,
                            bar_length=frame.bar_length))
    assert line is not None, (
        f"every legal bass line of the span from onset {beats[0].onset} loops one cell three times (the checker's "
        f"literal_repeat, an ERROR, #528) -- the lead and harmony leave the left hand no other line; revisit the "
        f"span's harmonic rhythm or the lead, never a looping bass (L021)")
    return ([(b.onset, b.duration, b.pos_midi(p), (p % 7) + 1) for b, p in zip(beats, line)],  # lawcheck: L028 diatonic-degree wrap (position -> scale degree), an identity not a clock
            sounding_notes(beats=beats, line=line, voice=voice))
