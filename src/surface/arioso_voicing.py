"""Chordal-pulse triad voicing for the arioso accompaniment (arioso_prelude.md S4.3).

Seat the bar's chord as three diatonic positions (upper-inner, lower-inner, bass):
the bass is the chord ROOT low (near `_ARIOSO_BASS_TARGET_MIDI`, 43, below the gait's
foundation seat target); the two inner voices are chord tones seated
strictly BELOW the melody (subordinate, L025 explicit octave) and ABOVE the bass,
voice-led to the previous bar's inner voices (nearest position). On the
descending-fifths circle spine adjacent chords share a common tone, so
nearest-position voice-leading keeps the inner motion smooth and largely oblique
(the parallel-safe path). The checker (find_pair_parallels) is the final authority on
any residual parallel.
"""

from common.domain import HarmonicSlot
from register.skeleton import PosMidi, root_degree_in_frame, _voice_octave
from theory.grid_harmony import natural_scale_pcs

# The arioso bass sits LOW (a keyboard left-hand bass) so the melody (a high singing
# tessitura) and two inner voices have a clear register gap above it. Lower than the
# gait's foundation seat target (data/seat_targets/gait_2v.yaml, 52) because
# harpsichord4 shares one wide range across all four voices -- the separation is the
# renderer's to enforce (L004).
_ARIOSO_BASS_TARGET_MIDI: int = 43   # G2 -- a low left-hand bass, wide gap under the inner voices


def chord_tone_degrees(*, slot: HarmonicSlot, local_key: str) -> list[int]:
    """The chord's tones as 1-based degrees of *local_key*: the natural chord tones
    plus any GENUINE raised leading tone (a chord pc a semitone above a natural degree
    whose raise is NOT itself a natural scale pc, e.g. G# over the natural G in a
    dominant). Unlike theory.chord_degrees_in_frame this does NOT add the spurious
    'degree just below a natural chord tone' (B for an A-C-E chord, because C == B+1) --
    that would seat a non-chord-tone the spelling layer never raises."""
    pcs: tuple[int, ...] = natural_scale_pcs(key=local_key)
    scale: set[int] = set(pcs)
    direct: list[int] = [d for d in range(1, 8) if pcs[d - 1] in slot.chord_pcs]
    raised: list[int] = [
        d for d in range(1, 8)
        if d not in direct
        and (pcs[d - 1] + 1) % 12 in slot.chord_pcs
        and (pcs[d - 1] + 1) % 12 not in scale
    ]
    return sorted(direct + raised)


def _seat_degree(
    *, degree: int, local_key: str, target_midi: int, inst_low: int, inst_high: int,
) -> int:
    """A chord degree's diatonic position (octave*7 + degree-1) seated nearest
    *target_midi* on the instrument -- the family register primitive (L025)."""
    octave: int = _voice_octave(
        root_degree=degree, frame_key=local_key, target_midi=target_midi,
        max_offset=0, inst_low=inst_low, inst_high=inst_high,
    )
    return octave * 7 + (degree - 1)


# How many octave placements of a chord tone the candidate search offers per voice --
# more octaves give the parallel veto room to dodge an octave/fifth with the melody.
_SEAT_OCTAVES: int = 2


def _seats_in_range(
    *, degree: int, local_key: str, lo: int, hi: int, pos_midi: PosMidi,
) -> list[int]:
    """Up to _SEAT_OCTAVES octave positions of *degree* strictly inside (lo, hi),
    highest first (closest to the melody -- the preferred close voicing)."""
    out: list[int] = []
    for octave in range(8, -1, -1):
        pos: int = octave * 7 + (degree - 1)
        m: int = pos_midi(pos)
        if lo < m < hi:
            out.append(pos)
            if len(out) >= _SEAT_OCTAVES:
                break
    return out


def _lead_cost(
    *, cand: tuple[int, int, int], prev_midi: tuple[int, int, int] | None,
    pos_midi: PosMidi,
) -> int:
    """The voice-leading cost of a candidate: the total semitone motion of the three
    voices from the previous bar's voicing (0 for the first bar). Minimising this keeps
    common tones and moves the rest by the smallest step -- on the descending-fifths
    spine that is oblique/contrary motion, which is parallel-free by construction."""
    if prev_midi is None:
        return 0
    return sum(abs(pos_midi(p) - m) for p, m in zip(cand, prev_midi))


def candidate_voicings(
    *, slot: HarmonicSlot, local_key: str, degrees: list[int], mel_min: int,
    ranges: dict[int, tuple[int, int]], pos_midi: PosMidi,
    prev_midi: tuple[int, int, int] | None,
) -> list[tuple[int, int, int]]:
    """The candidate (upper-inner v1, lower-inner v2, bass v3) voicings for the bar's
    chord, ORDERED BY VOICE-LEADING COST from the previous bar's voicing (smoothest
    first) -- the smoothest voicing holds common tones and moves the rest by step, so
    it is parallel-poor by construction; the accompaniment loop then takes the first
    that the find_pair_parallels veto confirms clean. Each position is seated inside its
    own voice's sounding range (harpsichord4 splits v1/v2 to the right hand, v3 left)."""
    root: int = root_degree_in_frame(slot=slot, frame_key=local_key)
    tones: list[int] = sorted(set(degrees))
    inner_order: list[int] = [t for t in tones if t != root] + [root]
    bass_order: list[int] = [root] + [t for t in tones if t != root]
    out: list[tuple[int, int, int]] = []
    seen: set[tuple[int, int, int]] = set()
    for bass_deg in bass_order:
        bass_pos: int = _seat_degree(
            degree=bass_deg, local_key=local_key, target_midi=_ARIOSO_BASS_TARGET_MIDI,
            inst_low=ranges[3][0], inst_high=ranges[3][1],
        )
        for hi_deg in inner_order:
            for hi in _seats_in_range(
                degree=hi_deg, local_key=local_key, lo=ranges[1][0], hi=mel_min,
                pos_midi=pos_midi,
            ):
                for lo_deg in inner_order:
                    for lo in _seats_in_range(
                        degree=lo_deg, local_key=local_key, lo=ranges[2][0],
                        hi=min(pos_midi(hi), ranges[2][1]), pos_midi=pos_midi,
                    ):
                        cand: tuple[int, int, int] = (hi, lo, bass_pos)
                        if cand not in seen:
                            seen.add(cand)
                            out.append(cand)
    assert out, (
        f"no voicing candidate for the {local_key!r} chord (degrees {tones}) below the "
        f"melody ({mel_min}) within the hand ranges {ranges}; lift the melody tessitura "
        f"or lower the bass, do not fold"
    )
    out.sort(key=lambda c: _lead_cost(cand=c, prev_midi=prev_midi, pos_midi=pos_midi))
    return out
