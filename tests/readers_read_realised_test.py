"""E14 readers_read_realised (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S6): every reader of an entry's parts names the
parts that SOUNDED it, never the planned ``lead_voice`` alone.

The shape is fugue4 Dm 3's bar 28: a stretto planned on part 0 that the weave's fixed stretto geometry led from part 3
(R19). The weave records it and ``driver_weave.sounded_strettos`` writes ``EntrySpec.sounding_parts`` = (3, 0); the
mix's lead timeline and the annotation's entry labels must both name part 3. The admit half: an entry whose plan and
sound agree (no sounding parts recorded) is read on its planned lead."""
from dataclasses import replace
from fractions import Fraction

from annotation.build_running import build_marks_spans
from annotation.tonal import key_area_timeline
from annotation.model import LAYER_THEMATIC
from common.formation_load import load_formation
from common.testing.dto_builders import a_brief, a_entry_spec, a_grid, a_plan, a_slot
from mix.mix_resolve_timeline import _subject_parts as entry_parts

_FOUR = load_formation("keyboard_2")


def _labelled_parts(entry) -> set[int]:
    plan = a_plan(voice_count=4, total_bars=4, entries=[entry], episodes=[], cadences=[],
                  harmonic_grid=a_grid(slots=(a_slot(start=Fraction(0), end=Fraction(4), local_key="C"),)))
    brief = a_brief()
    _marks, spans = build_marks_spans(plan=plan, brief=brief, notes=[], span_marks=(),
                                      key_areas=key_area_timeline(plan, brief), formation=_FOUR)
    return {s.voice for s in spans if s.layer == LAYER_THEMATIC}


_STRETTO = a_entry_spec(bar=1, lead_voice=0, treatment="stretto", delay=Fraction(1, 4))


def check_a_stretto_led_elsewhere_is_labelled_on_the_part_that_led_it() -> None:
    assert _labelled_parts(replace(_STRETTO, sounding_parts=(3, 0))) == {3}


def check_the_mix_reads_the_sounding_parts_of_that_stretto() -> None:
    assert entry_parts(replace(_STRETTO, sounding_parts=(3, 0))) == (3, 0)


def check_an_entry_that_sounded_as_planned_is_read_on_its_planned_lead() -> None:
    assert _labelled_parts(_STRETTO) == {0}
    assert entry_parts(_STRETTO) == (0,)
