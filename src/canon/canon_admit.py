# Degree convention: 1-based. Duration convention: whole-note units.

"""Draw-time feasibility (spec section 11, design section 4.5): does a subject's own images
under every image map -- seated toward each voice's compass centre -- sound clean against
each other over the subject's span? Generalises `weave_stretto` to arbitrary maps.

For a wide delay (the subject shorter than the lag, the shipped octave canon) the images do
not overlap, so a subject admits trivially: the real feasibility of the whole piece is the
solver's (a budget refusal drives the redraw, `canon_draw`). For a stretto lag (delay <
span) this is the true filter -- a subject whose overlapping images clash is not this
canon's subject (L021). Pure.
"""

from weave.weave_gate import Band, is_clean
from weave.weave_note import to_notes
from weave.weave_place import seatable, seat_octave_for

from canon.canon_image import images
from common.domain_canon import CanonSpec
from weave.weave_line import WeaveLine


def admits(
    *, subject: WeaveLine, spec: CanonSpec, key: str, metre: tuple[int, int],
    compass: dict[int, Band],
) -> bool:
    """True iff every image of `subject` seats in its voice's compass and the images sound
    clean together over the subject's span."""
    placed = []
    for v in spec.voices:
        if v.kind != "image":
            continue
        band = compass[v.voice]
        if not seatable(line=subject, key=key, level=v.map.level, band=band):
            return False
        seat = seat_octave_for(line=subject, key=key, level=v.map.level, band=band,
                               centre=(band[0] + band[1]) // 2)
        placed += images(line=subject, key=key, seat_octave=seat, m=v.map, voice=v.voice,
                         span=subject.total, role="S", body_end=None)
    return is_clean(notes=to_notes(placed, key), metre=metre, compass=compass)
