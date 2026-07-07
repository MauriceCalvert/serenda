"""The variation/ground bass-discipline helpers -- the per-bar rhythm, the
seam-safe melodic anchor, and the occasional checked ground-bass 'walk'.

These are the pieces that make the ground model's own (not the gait's): the
fixed ground is sacred, so where a parallel looms the MELODY yields (the anchor
chooser), and the static tread is seasoned by a sparse, COMPUTED bass surprise
(the surprise-bar schedule + the walk-tone chooser). They were carved out of
ground_renderer (M008) and are re-exported there; ground_renderer's render pass
and its passes sibling call them unchanged.
"""

from fractions import Fraction

from common.constants import (
    GROUND_DEGREES,
    GROUND_MELODY_MIN_DURATION,
    GROUND_VARIATION_DENSITY_RANGE,
)
from figuration.figuration_renderer import _walk_parallel
from figuration.gait_renderer import (
    _BASS_CHORD_OFFSETS,
    _CHORD_OFFSETS,
    _CONSONANT_ABOVE_BASS,
    _attacks_all_strong_beats,
)
from theory.rhythm_enumerate import enumerate_rhythm_patterns

# Octave-equivalent intervals above the bass that a parallel perfect is built
# from (unison/octave = 0, fifth/twelfth = 7). The final variation note is kept
# OFF these so the body->cadence seam cannot parallel (see _seam_safe_close).
_SEAM_PERFECT_INTERVALS: frozenset[int] = frozenset({0, 7})


def _variation_rhythm(
    bar_length: Fraction, metre: tuple[int, int], count: int,
    strong_offsets: list[Fraction],
) -> list[Fraction]:
    """A per-bar rhythm of about *count* notes that ATTACKS every strong beat
    (so a fresh chord tone sounds on each, keeping the vertical over the held
    ground bass consonant -- the gait discipline). COMPUTED from the partition
    engine (#0073), never tabled. The densest count that still attacks every
    strong beat wins; among those, the most rhythmically varied (D006). Steps
    down toward the minimum if a count admits no strong-attacking pattern, so
    every cycle yields a legal bar by construction."""
    floor: int = GROUND_VARIATION_DENSITY_RANGE[0]
    for c in range(count, floor - 1, -1):
        cands: list[list[Fraction]] = [
            p for p in enumerate_rhythm_patterns(
                zone_duration=bar_length, metre=metre, zone_onset=Fraction(0),
                zone="fortspinnung", bl=bar_length,
                note_count_range=(c, c),
                min_duration=GROUND_MELODY_MIN_DURATION,
                max_orderings=None, filter_duration_runs=True,
            )
            if _attacks_all_strong_beats(p, strong_offsets)
        ]
        if cands:
            return sorted(
                cands, key=lambda p: (-len(set(p)), -p[0], len(p), p),
            )[0]
    raise AssertionError(
        f"no ground variation rhythm of {floor}..{count} notes attacks every "
        f"strong beat {strong_offsets} of a {metre} bar"
    )


def _ground_anchor(
    base_pos: int,
    target_pos: int,
    prev_bass_midi: int | None,
    prev_mel_midi: int | None,
    this_bass_midi: int,
    inst_low: int,
    inst_high: int,
    pos_midi,
) -> int:
    """The bar's opening melodic anchor: the chord tone nearest the phrase-arch
    target that sounds ABOVE the fixed ground bass and completes no parallel
    perfect across the bar seam (the previous bar's LAST melody note moving into
    this anchor while the ground bass steps prev_bass -> this_bass, D013). The
    ground is sacred -- it must recur bit-identically -- so where a parallel
    looms the MELODY yields, not the bass: the inverse of the gait, whose bass
    adapts to the melody. Within a bar the bass is held, so no parallel can
    arise there; only the bar boundary, where the ground moves, needs guarding."""
    cands: list[int] = sorted(
        {base_pos + o + 7 * oc for o in _CHORD_OFFSETS for oc in (-1, 0, 1)},
        key=lambda p: abs(pos_midi(p) - pos_midi(target_pos)),
    )
    above: list[int] = [
        c for c in cands
        if inst_low <= pos_midi(c) <= inst_high and pos_midi(c) > this_bass_midi
    ]
    pool: list[int] = above if above else cands
    if prev_bass_midi is not None and prev_mel_midi is not None:
        for c in pool:
            if not _walk_parallel(
                prev_bass_midi, prev_mel_midi, this_bass_midi, pos_midi(c),
            ):
                return c
    return pool[0]


def _seam_safe_close(
    final_pos: int,
    bass_midi: int,
    base_pos: int,
    prev_pos: int | None,
    inst_low: int,
    inst_high: int,
    pos_midi,
) -> int:
    """The final variation note before the cadence, kept an IMPERFECT consonance
    (a third/sixth) above the held ground bass. The cadence renderer is a
    template STAMP -- it is seam-blind, so it cannot dodge the incoming vertical;
    and the ground is sacred (it must recur bit-identically), so where a parallel
    looms the MELODY yields, not the bass -- the same discipline as _ground_anchor
    applies to a bar's OPENING, here applied to the body's CLOSING into the
    cadence. A bare octave/unison/fifth close lets the following stamp complete a
    parallel perfect (the ground's V->i seam is a perfect interval on both sides);
    a third/sixth close cannot. A close that is already imperfect is returned
    unchanged (prevention at source, D013 -- never a post-hoc repair). Picks the
    chord tone nearest the walk's own final pitch, preferring not to repeat the
    previous note."""
    if (pos_midi(final_pos) - bass_midi) % 12 not in _SEAM_PERFECT_INTERVALS:
        return final_pos
    cands: list[int] = sorted(
        {base_pos + o + 7 * oc for o in _CHORD_OFFSETS for oc in (-1, 0, 1)},
        key=lambda p: (abs(p - final_pos), p == prev_pos),
    )
    for c in cands:
        m: int = pos_midi(c)
        if (
            inst_low <= m <= inst_high and m > bass_midi
            and (m - bass_midi) % 12 not in _SEAM_PERFECT_INTERVALS
        ):
            return c
    return final_pos


def _bass_surprise_bars(
    cycle_index: int, n_cycles: int, cycle_len: int,
) -> frozenset[int]:
    """The (0-based) bars of this cycle whose ground bass takes an occasional
    'walk' -- the seasoning that livens a passacaglia's otherwise static tread
    (operator steer, 2026-06-23). Sparse and COMPUTED (D005/A005), not every
    cycle: the first two cycles state the plain ground so the ear learns it,
    then every other FULL cycle decorates ONE bar, rotating which root-move it
    walks so the surprise itself varies. The short closing cycle (handed to the
    cadence) and the final bar of any cycle (a cross-cycle seam) are left plain."""
    if cycle_len < len(GROUND_DEGREES):
        return frozenset()
    if cycle_index < 2 or cycle_index % 2 != 0:
        return frozenset()
    return frozenset({(cycle_index // 2) % (cycle_len - 1)})


def _bass_walk_tone(
    bar_start: Fraction,
    bar_length: Fraction,
    strong_offsets: list[Fraction],
    root_pos: int,
    root_midi: int,
    next_root_midi: int,
    mel_at,
    inst_low: int,
    inst_high: int,
    pos_midi,
) -> tuple[int, int] | None:
    """A chord tone struck on the bar's SECOND strong beat that walks the ground
    toward the next bar's root -- the occasional bass surprise. It must be a real
    move (not the held root again), sound below and consonant under the melody
    there, and complete no parallel perfect on either side of the beat (into it
    from the downbeat, and out of it to the next root -- D013). Returns
    (position, midi) or None, in which case the bar keeps its plain held root --
    so the surprise can never introduce a fault (it is prevention at source,
    D008, with a clean fallback)."""
    beat3: Fraction = bar_start + strong_offsets[1]
    mel1: int = mel_at(bar_start)
    mel3: int = mel_at(beat3)
    mel_next: int = mel_at(bar_start + bar_length)
    legal: list[tuple[int, int]] = []
    for o in _BASS_CHORD_OFFSETS:
        for oc in range(-2, 3):
            pos: int = root_pos + o + 7 * oc
            m: int = pos_midi(pos)
            if m < inst_low or m > inst_high or m >= mel3 or m == root_midi:
                continue
            if (mel3 - m) % 12 not in _CONSONANT_ABOVE_BASS:
                continue
            if _walk_parallel(root_midi, mel1, m, mel3):
                continue
            if _walk_parallel(m, mel3, next_root_midi, mel_next):
                continue
            legal.append((pos, m))
    if not legal:
        return None
    # Prefer the tone that walks NEAREST the next root (a connecting step), then
    # the lower one (a bass leans down toward its goal).
    return min(legal, key=lambda t: (abs(t[1] - next_root_midi), t[1]))
