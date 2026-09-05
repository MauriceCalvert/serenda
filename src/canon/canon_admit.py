# Degree convention: 1-based. Duration convention: whole-note units.

"""Draw-time feasibility (spec section 11, design section 4.5): does a subject's own images
under every image map -- seated toward each voice's planned centre -- sound clean against
each other over the subject's span? Generalises `weave_stretto` to arbitrary maps.

For a wide delay (the subject shorter than the lag, the shipped octave canon) the images do
not overlap, so a subject admits trivially: the real feasibility of the whole piece is the
solver's (a budget refusal drives the redraw, `canon_draw`). For a stretto lag (delay <
span) this is the true filter -- a subject whose overlapping images clash is not this
canon's subject (L021). Pure.

The refusal is REPORTED, not merely counted (#0354, L031's D003 corollary): a subject that
seats nowhere in the instrument and a subject that clashes with its own image are different
problems with different fixes, and one shared "canon_admit" line named neither.
"""

from weave.weave_gate import Band, gate_faults
from weave.weave_note import to_notes
from weave.weave_place import seatable, seat_octave_for

from canon.canon_image import images
from common.domain_canon import CanonSpec
from weave.weave_line import WeaveLine


def refusal(
    *, subject: WeaveLine, spec: CanonSpec, key: str, metre: tuple[int, int],
    compass: dict[int, Band], centres: dict[int, int],
) -> str | None:
    """Why `subject` cannot found this canon -- naming WHICH gate refused it -- or None when
    every image seats in its voice's compass and the images sound clean together."""
    placed = []
    for v in spec.voices:
        if v.kind != "image":
            continue
        band = compass[v.voice]
        if not seatable(line=subject, key=key, level=v.map.level, band=band):
            return (f"no seat -- v{v.voice}@{v.map.level:+d} fits no octave of the compass "
                    f"{band}, so the subject is wider than the instrument")
        seat = seat_octave_for(line=subject, key=key, level=v.map.level, band=band,
                               centre=centres[v.voice])
        placed += images(line=subject, key=key, seat_octave=seat, m=v.map, voice=v.voice,
                         span=subject.total, role="S", body_end=None)
    faults = gate_faults(notes=to_notes(placed, key), metre=metre, compass=compass)
    if faults:
        return (f"images clash -- the subject is not consonant with its own image at this "
                f"preset's (delay, interval, inversion): {faults[0].kind}")
    return None
