# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.
"""The mirror-stretto entry renderer (bicinium_genre.md Device C), split out of
entry_renderer_treatments under the M008 size law.

Emits the duetto's mirror stretto: the lead states the prime subject; the CS voice restates the
subject's certified MELODIC INVERSION at spec.delay -- the subject against its own reflection."""
from fractions import Fraction

from common.domain import EntrySpec, GeneratedSubjectPair
from theory.harmony_degrees import melodic_inversion
from counterpoint.stretto_tail import lead_line_alteration, lead_line_with_continuation
from entry.entry_alteration import in_mode_alteration
from entry.entry_renderer_treatments import RawByVoice, _add, _emit_line


def _emit_mirror_stretto(
    *,
    spec: EntrySpec,
    pair: GeneratedSubjectPair,
    lead: int,
    cs_voice: int | None,
    key: str,
    start: Fraction,
    end: Fraction,
) -> RawByVoice:
    """mirror_stretto: the lead states the prime subject; the CS voice restates the subject's
    certified MELODIC INVERSION at spec.delay. The inversion is the pitch-level transform the DCP
    sweep certified against (the SAME one the planner seated the follower octaves over in
    _line_for_voice), NOT the degree-only geometric mirror `_emit_inversion` uses."""
    assert spec.delay is not None, "mirror_stretto entry without delay"
    raw_by_voice: RawByVoice = {}
    # The lead carries on with cs1's tail while its follower finishes past the barline
    # (#0500), identical to the plain stretto's leader. The vertical over the overhang is NOT
    # the pair's -- cs1 was certified against the subject, and this follower sounds its
    # inversion -- so the mirror stretto certifier judges that whole window on this line.
    lead_degrees, lead_durations = lead_line_with_continuation(
        pair=pair, delay=spec.delay, carry=spec.carry)
    # The lead sounds the row's own steps (the subject, then cs1's tail), so it carries their stored alterations in
    # the row's mode, as the mirror certifier judged it (M3c.3); the inverted follower keeps the local degrees.
    _add(raw_by_voice=raw_by_voice, voice=lead, line=_emit_line(
        degrees=lead_degrees,
        durations=lead_durations,
        octaves=spec.octaves[lead],
        key=key, start=start, end=end,
        alteration=in_mode_alteration(home_key=pair.home_key, local_key=key,
                                      alteration=lead_line_alteration(pair=pair, delay=spec.delay)),
    ))
    if cs_voice is not None:
        # The certified MELODIC inversion (pitch-level based -- the SAME transform the planner seated
        # the follower octaves over in _line_for_voice, and the one the DCP sweep certified against).
        inv_degrees, _inv_pitch_levels = melodic_inversion(
            degrees=pair.subject_degrees, pitch_levels=pair.subject_pitch_levels,
            opening_degree=pair.subject_degrees[0])
        _add(raw_by_voice=raw_by_voice, voice=cs_voice, line=_emit_line(
            degrees=inv_degrees,
            durations=pair.subject_durations,
            octaves=spec.octaves[cs_voice],
            key=key, start=start + spec.delay, end=end,
        ))
    return raw_by_voice
