"""Falsifiable tests for the mined head-source tables (analyse_subject_geometry._head_source).

The head-source vocabulary must be Bach-only and free of the cross-voice artifact: a homophonic
opening's ~60-semitone jump is an envelope, not a melodic interval, and must never enter the
mined shapes. These pin the filter (composer + octave-leap ceiling) and the table shape.
"""
from __future__ import annotations

import importlib.util
from fractions import Fraction
from pathlib import Path

# analyse_subject_geometry lives in tools/corpus (a flat tool dir, not on the package path),
# so load it by file path like its own CLI is invoked.
_MOD_PATH = Path(__file__).resolve().parents[2] / "tools" / "corpus" / "analyse_subject_geometry.py"
_spec = importlib.util.spec_from_file_location("analyse_subject_geometry", _MOD_PATH)
asg = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(asg)

E = Fraction(1, 8)


def _voice(midis: list[int], dur: Fraction = E):
    onsets = [dur * i for i in range(len(midis))]
    return asg.Voice("major", onsets, midis, [dur] * len(midis))


def _subj(composer: str, midis: list[int]):
    return asg.Subject(composer, "major", (4, 4), _voice(midis), None)


def check_bach_clean_drops_non_bach() -> None:
    subs = [_subj("telemann", [60, 62, 64]), _subj("bach", [60, 62, 64])]
    clean = asg._bach_clean(subs)
    assert [s.composer for s in clean] == ["bach"], "only Bach subjects seed the head source"


def check_bach_clean_drops_over_octave_leap() -> None:
    stepwise = _subj("bach", [60, 62, 64, 65])          # max leap 2 st -> kept
    crossvoice = _subj("bach", [60, 74, 62, 64])        # 60->74 = 14 st -> dropped (artifact)
    clean = asg._bach_clean([stepwise, crossvoice])
    assert stepwise in clean and crossvoice not in clean, "an over-octave jump is a cross-voice artifact"


def check_head_source_emits_n3_to_n6_shapes_and_rhythms() -> None:
    subs = [_subj("bach", [60, 62, 64, 65, 67, 69]) for _ in range(3)]
    hs = asg._head_source(subs)
    assert set(hs["head_shape_top"]) == {"head3", "head4", "head5", "head6"}
    assert set(hs["opening_rhythm_firstN"]) == {"first3", "first4", "first5", "first6"}
    assert hs["n_bach_clean"] == 3
    # the repeated stepwise-up subject gives one dominant head shape and one rhythm string
    assert hs["head_shape_top"]["head3"]["mode"] == "(0, 1, 2)"
    assert hs["opening_rhythm_firstN"]["first3"]["mode"] == "1/8|1/8|1/8"


def check_head_source_bigram_and_position_tables_present() -> None:
    subs = [_subj("bach", [60, 62, 64, 65, 67]) for _ in range(2)]
    hs = asg._head_source(subs)
    # consecutive +1,+1 diatonic steps -> a "1->1" bigram entry exists
    assert "1->1" in hs["signed_diatonic_interval_bigram"]["distribution"]
    pos = hs["note_value_by_position"]
    assert "by_position_sixteenths" in pos and "by_strong_flag" in pos
    assert set(pos["by_strong_flag"]) <= {"strong", "weak"}
