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
`_gait_bass_line`.

The bass seats in the frame's bass band (`two_voice`: the bass part's planning band) around each bar's seated root
(`MelodyFrame.bass_base`). The injected voicer is inert (the line search owns the voicing); `placed` is not read --
the span's seams are guarded inside the search.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import HarmonicGrid
from gait.gait_bass import GaitBassBeat
from gait.gait_bass_priced import priced_line
from common.domain_figure_plan import FigurePlan
from gait.gait_span import _bass_beats
from register.skeleton import key_pos_midi

from surface.surface_beat_bass_price import warning_units
from surface.surface_types import RawNote, RawVoices, SurfaceFrame


def beat_bass(
    *, lead: list[RawNote], span, frame: SurfaceFrame, grid: HarmonicGrid,
    ranges: dict[int, tuple[int, int]], voicer, placed: list = (),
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
    beats: list[GaitBassBeat] = []
    for i in range(span.bars):
        cell: tuple[Fraction, ...] = plan.lower_cells[span.start_bar - 1 + i]
        offsets: list[Fraction] = [sum(cell[:j], Fraction(0)) for j in range(len(cell))]
        bar_start: Fraction = (mf.start_bar - 1 + i) * mf.bar_length
        bar_end: Fraction = bar_start + mf.bar_length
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
    line: list[int] = priced_line(beats=beats, price=warning_units(lead=events, beats=beats, metre=mf.metre))
    return {bass_voice: [(b.onset, b.duration, b.pos_midi(p), (p % 7) + 1) for b, p in zip(beats, line)]}  # lawcheck: L028 diatonic-degree wrap (position -> scale degree), an identity not a clock
