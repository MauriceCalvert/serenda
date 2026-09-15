"""The woven body's substitute-on-refuse loop, split out of ``driver`` (M008).

The woven 3-voice sinfonia (``weave.weave_realise``) honestly refuses a subject whose complex does not
admit the seed's itinerary; the loop then substitutes the next pool subject against the same plan
(operator ruling 2026-08-31).
"""
import dataclasses
import logging

from common.domain import FormalPlan, GeneratedSubjectPair, Note, ResolvedBrief, Scoring
from composition_model.base import CompositionModel
from driver_pipeline import _draw_pair
from tracer import Tracer
from weave import weave_realise
from weave.weave_complex import pair_material

_logger: logging.Logger = logging.getLogger(__name__)

# The honest-refuse backstop for the woven substitution loop: at most this many pool subjects are
# tried before the compose refuses (operator ruling 2026-08-31). It is set ABOVE any current frame's
# consort+arch pool, so the loop -- which breaks at the FIRST assembling subject -- reaches this cap
# only when the WHOLE pool refuses the seed's journey (a genuine refuse, "choose another seed"), never
# because the cap is too low. The draw offset wraps mod the pool, so exhaustion is real, not an index.
_WEAVE_SUBSTITUTION_CAP: int = 256


def _weave_body_substituting(
    *, brief: ResolvedBrief, plan: FormalPlan, pair: GeneratedSubjectPair,
    scoring: Scoring, model: CompositionModel, all_notes: list[Note], tracer: Tracer,
) -> GeneratedSubjectPair:
    """Weave the body, SUBSTITUTING the next pool subject when the weaver honestly refuses the current
    one (operator ruling 2026-08-31: ~40% of the certified triples do not admit a given seed's weave
    itinerary). The plan is FORM -- the entry schedule, key journey and arc, all pair-invariant across
    the frame -- so it is REUSED across the substitution (the weaver reads material from the complex,
    and a planned device it cannot deploy it substitutes plainly); only the drawn MATERIAL advances,
    via the brief's ``draw_offset``. The first pair (offset 0) is tried as passed; on a ``None`` refuse
    the loop re-draws ``pool[(seed+k)%len]`` and re-weaves, until one assembles or the pool is
    exhausted (the honest refuse, now automated instead of a bare 'choose another seed').

    A draw whose weave MATERIAL (``weave_complex.pair_material``) already refused is not woven again:
    the pool's answer-clean walk (``subject_source_dcp_select._select_row``) lands several draw offsets
    on one row, and the weave is deterministic (A005), so the same material against the same plan and
    scoring can only refuse again (finding #0376: seed 7 drew one subject at offsets 0, 1 and 2).

    Returns the pair that PLAYED -- the substitute when one was drawn -- and traces each substitution,
    so the piece names the subject it actually sounds (the ``L1 Subject`` line, the .brief's
    ``drawn_subject``)."""
    refused: set[tuple] = set()
    for attempt in range(_WEAVE_SUBSTITUTION_CAP):
        material: tuple = pair_material(pair)
        repeat: bool = material in refused
        if repeat:
            _logger.info(
                "weave: the subject at draw_offset %d repeats one that already refused the "
                "itinerary; not woven again (the weave is deterministic)", attempt)
        notes: list[Note] | None = None if repeat else weave_realise.realise_notes(
            pair=pair, scoring=scoring, plan=plan)
        if notes is not None:
            if attempt:
                _logger.info(
                    "weave: the draw-offset-0 subject refused the itinerary; substituted the subject "
                    "at draw_offset %d (form reused, material advanced)", attempt)
            all_notes.extend(notes)
            return pair
        refused.add(material)
        pair = _draw_pair(
            model=model, brief=dataclasses.replace(brief, draw_offset=attempt + 1), tracer=tracer)
        assert pair is not None, "the imitative model always draws a pair on the woven path"
    assert False, (
        f"weave: no subject in the frame's pool admits the itinerary for seed {brief.seed} within "
        f"{_WEAVE_SUBSTITUTION_CAP} substitutions -- the frame needs weave-admissible subjects, or "
        f"choose another seed")
