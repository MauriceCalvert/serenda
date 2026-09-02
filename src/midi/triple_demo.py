# Degree convention: 1-based (tonic=1, leading tone=7)

"""Triple (three-voice) invertible-counterpoint DEMO seating (design S8).

The 2-voice demo shows the double-counterpoint EXCHANGES and strettos of one pair; the
triple shows the COMBINATIONS of three mutually-invertible lines -- the vertical
re-orderings (permutations) of S / CS1 / CS2 that stay clean. The CERTIFICATION (each pair's
invertibility profile, which orderings certify clean, the admission verdict) lives in
counterpoint.certify -- the ONE source, as the 2-voice profile is; this module is the demo's
render seating on top of it, and the .mid demo (subject_demo) and the lean .yaml
(subject_dcp_output) read the same certifier so the demonstration and the recorded verdict
never disagree. The per-clef octave seat is theory.stack_seat (shared with the certifier), so
the rendered arrangement IS the certified one.
"""
from common.domain import GeneratedSubjectPair
from counterpoint.certify import (
    TripleCertification,
    certify_triple,
    triple_alterations,
    triple_lines,
)
from theory.stack_seat import seat_triple

# Line indices within the triple and their render velocities (subject loudest, the two
# countersubjects at the softer inner/bass level -- matching subject_writer_shared).
_LINE_VELS: dict[int, int] = {0: 72, 1: 58, 2: 50}
PAIR_NAMES: dict[tuple[int, int], str] = {
    (0, 1): "S x CS1", (0, 2): "S x CS2", (1, 2): "CS1 x CS2"}
_VOICE_NAMES: tuple[str, ...] = ("S", "CS1", "CS2")


def seated_order(
    pair: GeneratedSubjectPair, order: tuple[int, ...], key: str, metre: tuple[int, int],
) -> list[tuple[float, float, int, int, int]]:
    """One ordering seated for the renderer: *order* is the line indices top-to-bottom.
    Returns raw demo events (onset, duration, midi, CHANNEL = line index, velocity) so a line
    keeps its own track/velocity in every combination. The seating is theory.stack_seat's
    per-clef octave seat -- the same the certifier judges -- so no permutation runs off the
    keyboard (the F7 fix at source, design S8 finding 8c.1)."""
    notes = seat_triple(lines=triple_lines(pair), order=order, key=key, metre=metre,
                        alterations=triple_alterations(pair))
    # note.voice is the REGISTER POSITION; the line at that position is order[position].
    return [(n.onset, n.duration, n.pitch, order[n.voice], _LINE_VELS[order[n.voice]])
            for n in notes]


def triple_capabilities(
    pair: GeneratedSubjectPair, key: str, metre: tuple[int, int],
) -> TripleCertification:
    """Measure the triple: the three per-pair invertibility profiles, the clean deployment
    orderings, and the admission verdict -- delegated to counterpoint.certify (one source)."""
    return certify_triple(pair, key=key, metre=metre)


def order_label(order: tuple[int, ...]) -> str:
    """A human label for an ordering, top-to-bottom (e.g. 'CS2 / S / CS1')."""
    return " / ".join(_VOICE_NAMES[o] for o in order)
