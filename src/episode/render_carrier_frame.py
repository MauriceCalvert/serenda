"""The episode carrier's REGISTER FRAME and its ROLE: which band it arpeggiates in, and which part carries it.

Moved out of `render_certified_arpeggio` (M3a, output/nvoice_parts/m3/design.md S3.4) so the per-rep provenance
the census and M3b read -- the frame band, which part carries -- has one home beside the carrier that uses it.
A pure symbol move: `register_frame` and `interpolated_centre` are the former private functions, and
`carrier_is_leader` is the carrier-role expression the arpeggio path evaluated inline.
"""
from __future__ import annotations

from fractions import Fraction

from episode.render_repetition_frame import _RepFrame
from episode.render_types import _EpisodeContext
from theory.harmony import nearest_diatonic_pos

# The band's reach in semitones either side of its centre: seven diatonic levels span at most an
# octave, so a centre held this far inside the compass keeps every band note playable.
BAND_REACH_SEMITONES: int = 6


def interpolated_centre(
    *, arrival: int | None, departure: int | None, planned: int,
    rep_mid: Fraction, episode_len: Fraction, compass: tuple[int, int],
) -> int:
    """The band centre (MIDI) for a rep whose midpoint lies *rep_mid* into an episode of
    *episode_len*: the voice's *arrival* pitch interpolated to its *departure* pitch by that
    fraction (rounded half up), a voice absent from one seam holding the other end, absent from
    both taking *planned*; then held inside *compass* by the band's half-octave reach so every
    note of the band is playable -- the ONE register decision for the carrier (no post-hoc fit)."""
    start: int = arrival if arrival is not None else (departure if departure is not None else planned)
    end: int = departure if departure is not None else start
    centre: int = int(start + (end - start) * rep_mid / episode_len + Fraction(1, 2))  # lawcheck: L028 a register target interpolated between two PLANNED seam pitches by the rep's position in the episode (the free tail's directed-target semantics), same unit both sides
    lo, hi = compass
    return min(max(centre, lo + BAND_REACH_SEMITONES), hi - BAND_REACH_SEMITONES)


def register_frame(*, ctx: _EpisodeContext, voice: int, frame: _RepFrame) -> tuple[int, int]:
    """The (octave, degree) at pitch level 0 for *voice* in this rep -- the centre of the one-octave
    band `counterpoint.arpeggiate` voices every slot's chord in. It is the voice's register at the
    episode's boundaries, interpolated across the episode by the rep's position: from the ARRIVAL
    pitch (the voice's own last PLANNED note before the episode, `ctx.arrival`) to the DEPARTURE
    pitch (its own first planned note in the next stamp, `ctx.departure`). Both are stated by the
    adjacent stamps' own plans and never read back out of the rendered stream (#0518,
    `driver_spans.planned_stamp_pitches`): the plan owns the octave (L025), and a cadence-adjacent
    episode therefore has a departure at all. So the carrier continues in the register the ear
    just heard and lands in the register the next entry opens -- the free tail's directed-toward-
    the-target semantics for the whole episode, and the corpus's: BWV 784 b1-2 voices i then V
    inside one band, BWV 772 b3-4 walks the band with the sequence. A voice absent from one seam
    holds the other end (a static band); absent from both -- no adjacent material in that voice --
    the planned register centre (`spec.register`) is the authority. The endpoints are the voice's
    OWN notes, not the episode's planned pair's (lead and follower) common seam vertical
    (`prev_seam`/`next_seam`, the D013 walk's frame): at a stretto seam the bass's first note is a
    beat before the first common attack, an octave below it. Endpoint-pinned, so drift-free: nothing is threaded from the previous figure.
    The centre is held inside the voice's compass by the band's reach, so the band is playable by
    construction and no octave is re-decided after this (the former `_fit_octave` is gone).

    NOT `spec.opening_octave`: that is the octave the planner chose for the SKELETON's opening
    degree, an octave NUMBER bound to that one degree. Read against a different degree (each slot's
    chord root) it names a pitch anywhere within an octave of the intended register -- degree 5
    sits a fifth above degree 1 on the same ladder -- which was the bar-23 V -> i drop
    (F#5-A#5-C#6 then B4-D5-F#5; bar23_register, 2026-09-02); the same ladder put the bar-13 iii
    figure at G#3, below the bass, so the arpeggio was refused for a unison. And not the episode's
    own register centre alone: that is one number per episode, predecessor-blind (register_
    authority.md), and pinning every episode to it flattens the register's travel and opens cliffs
    where the surrounding entries sit high (Bob, 2026-09-02)."""
    lo, hi = ctx.spec.register[voice]
    inst = ctx.scoring.assignments[voice]
    centre: int = interpolated_centre(
        arrival=ctx.arrival.get(voice), departure=ctx.departure.get(voice), planned=(lo + hi) // 2,
        rep_mid=(frame.rep_onset + frame.rep_end) / 2 - ctx.episode_onset,
        episode_len=ctx.episode_end - ctx.episode_onset,
        compass=(inst.sounding_low, inst.sounding_high),
    )
    pos: int = nearest_diatonic_pos(target_midi=centre, root_pc=ctx.root_pc, scale=ctx.scale)
    return pos // 7, pos % 7 + 1  # lawcheck: L028 diatonic position -> (octave, 1-based degree), a frame conversion


def carrier_is_leader(*, ctx: _EpisodeContext, frame: _RepFrame) -> bool:
    """Whether the rep's LEADER carries the chord-outlining arpeggio (else the follower does)."""
    # Per-bar role exchange (BWV 779 b13-14): the leader carries the arpeggio on even bars, the
    # follower on odd (rep_onset // bar_length is a same-unit coordinate conversion, a bar index). A
    # dominant-PREP rep is the b12 case -- the bass has already been swapped to the follower to
    # hold its pedal, so the arpeggio always rides the LEADER (top) there, never the pedal voice.
    # A MODULATING episode is a single DESCENDING line, not a hand-to-hand antiphon: swapping the
    # carrier mid-descent reads as a character-break and vaults the follower an octave to grab the
    # next chord (the bar-24 pinch, finding 0314). So the leader carries the arpeggio throughout a
    # modulating episode -- one continuous descending arc, the smooth support always below it. A
    # same-key SEQUENCE panel keeps its roles too (W6 section 3.1): its SUPPORT restates at a fixed
    # interval (the carrier's shape rotates per rep_index, `arpeggiate.py`), and a role exchange every
    # bar would make each voice's cell recur only every two.
    return (
        frame.is_prep_rep
        or ctx.spec.transposition_interval != 0 or ctx.spec.sequence_step != 0
        or int(frame.rep_onset // ctx.bar_length) % 2 == 0  # lawcheck: L028 a bar index: an onset over the bar length, both whole notes
    )
