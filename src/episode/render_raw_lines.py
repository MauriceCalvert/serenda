"""The episode's RAW lines: every repetition result realised to natural-scale MIDI, before any spelling.

The ONE home (M3a, output/nvoice_parts/m3/design.md S3.4) of two things the emit path and the Device D burst
both read: a rep line's frame (`rep_base_pos`, the seated opening as pitch level 0, #0111 Stage 2.3) and the
R016 truncation at the episode's end. `render_finalise` spells these lines; `pseudo_third` seeds its burst
from them. A leaf module, so `pseudo_third` never imports `render_finalise`, which imports it (the renderer's DAG).
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import EpisodeSpec
from episode.render_grids_pitch import _pl_to_midi
from episode.render_types import RawEpisodeNote, RepetitionResult
from theory.harmony import MAJOR_SCALE_ST, MINOR_SCALE_ST, parse_key


def rep_base_pos(*, open_degree: int, open_octave: int) -> int:
    """A rep line's frame: its seated opening (octave, 1-based degree) as the diatonic position of pitch
    level 0. Read, never re-seated (#0111 Stage 2.3)."""
    return open_octave * 7 + (open_degree - 1)


def episode_raw_lines(
    *,
    results: list[RepetitionResult] | tuple[RepetitionResult, ...],
    spec: EpisodeSpec,
    key: str,
    episode_end: Fraction,
    leader_voices: list[int] | tuple[int, ...],
) -> dict[int, list[RawEpisodeNote]]:
    """Every rep's two lines as raw notes, one list per voice in voice order, each in onset order.

    Pitch: natural-scale MIDI from (pl, base_pos) in the key's OWN mode (#0013). The skeleton's two lines ride
    the episode's PLANNED pair: a rep's follower is the other member of it (`EpisodeSpec.pair_other`, #0156).
    R016: a note starting at or after *episode_end* ends its line's rep; one running past it is truncated."""
    root_pc, key_mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if key_mode == "major" else MINOR_SCALE_ST
    raw: dict[int, list[RawEpisodeNote]] = {}
    for rep_idx, rep in enumerate(results):
        leader_v: int = leader_voices[rep_idx]
        lines: list[tuple[int, tuple[tuple[Fraction, Fraction], ...], tuple[int, ...], int, int]] = [
            (leader_v, rep.upper_grid, rep.upper_pitch_levels, rep.upper_opening_degree, rep.upper_opening_octave),
            (spec.pair_other(leader_v), rep.lower_grid, rep.lower_pitch_levels, rep.lower_opening_degree,
             rep.lower_opening_octave),
        ]
        for voice, grid_positions, pls, open_deg, open_oct in lines:
            base_pos: int = rep_base_pos(open_degree=open_deg, open_octave=open_oct)
            for i, (onset, dur) in enumerate(grid_positions):
                if onset >= episode_end:
                    break
                deg, _oct, midi = _pl_to_midi(pl=pls[i], base_pos=base_pos, root_pc=root_pc, scale=scale)
                actual_dur: Fraction = min(dur, episode_end - onset)
                if actual_dur <= Fraction(0):
                    continue
                raw.setdefault(voice, []).append(RawEpisodeNote(
                    onset=onset, duration=actual_dur, rep=rep_idx, pl=pls[i], base_pos=base_pos, degree=deg,
                    midi=midi))
    return {voice: sorted(items, key=lambda n: n.onset) for voice, items in sorted(raw.items())}
