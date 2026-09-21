"""WHICH line each voice of an entry sounds, ready for the register plan to place.

`entry_planner_lines._line_for_voice` is the one statement of the treatment -> line mapping and
this reads it rather than re-deriving it (A007). It adds the one case that module answers
elsewhere: an INVERTED lead sounds the subject mirrored about its opening pitch
(`_inversion_octaves`), so neither its degrees nor its pitch levels are the subject's, and a
register plan handed the forward line would place an entry whose realised line reaches the other
way.
"""
from common.domain import GeneratedSubjectPair
from planner.entry_planner_lines import _line_for_voice

_INVERSION: str = "inversion"
_DIATONIC_DEGREES: int = 7


def entry_line(
    *, pair: GeneratedSubjectPair, treatment: str, voice_is_lead: bool,
) -> tuple[list[int], list[int]]:
    """The (degrees, pitch_levels) this voice sounds under *treatment*.

    The mirror is `_inversion_octaves`': degree d reflects to ``2*anchor - d`` about the
    subject's opening degree, and pitch level pl to ``2*pl0 - pl`` about its opening level."""
    degrees, pitch_levels = _line_for_voice(
        treatment=treatment, pair=pair, voice_is_lead=voice_is_lead,
    )
    if not (voice_is_lead and treatment == _INVERSION):
        return degrees, pitch_levels
    anchor: int = pair.subject_degrees[0]
    level: int = pitch_levels[0]
    return (
        [((2 * anchor - d - 1) % _DIATONIC_DEGREES) + 1 for d in degrees],
        [2 * level - pl for pl in pitch_levels],
    )
