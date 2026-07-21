"""The carrier-swap dialogue composition model -- the line-engine socket producing MUSIC.

The line_engine_socket (src/realizer/) is a forward-design contract + the carrier-swap follower,
proven by the spike and the E004 fixtures. This model WIRES it into a real compose path: it reuses
the figuration model's spine (key journey, cadences, harmonic grid, spans) and drives the socket over
each span's chord windows -- a broken-chord RUNNER in one register, the echo FOLLOWER answering on its
own side, roles flipping every few bars (the carrier swap). The follower filters every note through
`find_pair_parallels` (the single L017 authority, widen-or-throw), so the two-voice surface is
parallel-clean by construction. A two-part figuration dialogue: a running figure and its shadow.

Deterministic (A005): the runner is a pure arpeggio over the slot's chord tones; the follower's argmin
is pure; the swap schedule is a pure function of bar position. No RNG in the executor.
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from common.domain import FigurationSpec, HarmonicGrid, Note, Scoring
from composition_model.figuration import FigurationModel
from theory.chord_ladder import chord_tone_ladder
from tracer import Tracer

from realizer.realize_degree import degree_in_key
from realizer.realize_dialogue import DialogueWindow, dialogue_notes
from realizer.realize_roles import LineRoles
from realizer.realize_window import ChordWindow, bar_windows

_HIGH_VOICE, _LOW_VOICE = 0, 1
_RUNNER_GRAIN: Fraction = Fraction(1, 8)     # the broken-chord figure's steady subdivision
_RUNNER_HALF: int = 9                        # chord-tone ladder half-width (semitones) around the anchor
_SWAP_BARS: int = 2                          # the carrier flips every _SWAP_BARS bars


def _band_anchor(*, scoring: Scoring, voice: int, high: bool) -> int:
    """The runner's register anchor for a role: high in the voice's upper third, low in its lower."""
    inst = scoring.assignments[voice]
    lo, hi = inst.sounding_low, inst.sounding_high
    return lo + (2 * (hi - lo)) // 3 if high else lo + (hi - lo) // 3


def _make_runner(*, scoring: Scoring, local_key: str):
    """A broken-chord runner: tile the window with the slot's chord tones swept up from the role's
    register anchor -- the figure the follower answers. Pure; seats in the voice's own compass."""
    def runner(win: ChordWindow, roles: LineRoles) -> list:
        anchor: int = _band_anchor(scoring=scoring, voice=roles.voice, high=roles.is_upper)
        ladder: list[int] = chord_tone_ladder(win.slot.chord_pcs, anchor, _RUNNER_HALF)
        assert ladder, f"dialogue runner: no chord tone near {anchor} for {sorted(win.slot.chord_pcs)}"
        rungs: list[int] = sorted(ladder, key=lambda m: (abs(m - anchor), m))[:4]
        rungs.sort()
        span: Fraction = win.win_end - win.win_start
        out: list = []
        onset: Fraction = win.win_start
        k: int = 0
        while onset + _RUNNER_GRAIN <= win.win_end or not out:
            dur: Fraction = min(_RUNNER_GRAIN, win.win_end - onset)
            pitch: int = rungs[k % len(rungs)]
            out.append((onset, dur, pitch, degree_in_key(pitch=pitch, local_key=local_key)))
            onset += dur
            k += 1
            if onset >= win.win_end:
                break
        return out
    return runner


class LineEngineModel(FigurationModel):
    """A carrier-swap dialogue over the figuration spine (line_engine_socket.md). Inherits the spine +
    section planning; only the body render is the socket."""

    name = "line_engine"

    def render_body(
        self, *, brief, plan, pair, scoring: Scoring, bar_length: Fraction, tracer: Tracer,
    ) -> list[Note]:
        notes: list[Note] = []
        carry = None
        for fg in sorted(plan.figurations, key=lambda f: f.start_bar):
            span_notes, carry = self._dialogue_span(
                spec=fg, grid=plan.harmonic_grid, scoring=scoring, bar_length=bar_length, carry=carry,
            )
            # Stamp each span's key so the speller reads the frame off the note (0179).
            notes.extend(
                n if n.local_key is not None else replace(n, local_key=fg.from_key)
                for n in span_notes
            )
            tracer.trace_render_section(spec=fg, notes=span_notes, plan=plan)
        return notes

    def _dialogue_span(self, *, spec: FigurationSpec, grid: HarmonicGrid, scoring: Scoring, bar_length: Fraction, carry):
        """One span: build the scheduled chord windows and drive the socket over them."""
        windows: list[DialogueWindow] = []
        for i in range(spec.bars):
            bar: int = spec.start_bar + i
            lead_high: bool = ((bar - 1) // _SWAP_BARS) % 2 == 0     # the carrier flips every _SWAP_BARS
            for win in bar_windows(bar=bar, bar_length=bar_length, grid=grid):
                windows.append(DialogueWindow(window=win, lead_high=lead_high, intensity="held"))
        return dialogue_notes(
            windows=windows, lead_of=_make_runner(scoring=scoring, local_key=spec.from_key),
            scoring=scoring, harmonic_grid=grid, high_voice=_HIGH_VOICE, low_voice=_LOW_VOICE, carry=carry,
        )
