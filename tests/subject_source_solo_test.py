"""Isolation tests for the SOLO rung: on-demand product-A composition (no committed library).

`intricacy: solo` composes ONE gesture-first subject per seed (DcpSubjectSource.generate_subject)
and wraps it as a subject-only pair -- no manifest, so the canon family draws a fresh subject with
no sweep (sg_engaging_subjects_solution.md 4.1; operator ruling 2026-09-03). The falsifiers below:
a solo draw reads no manifest (works against an EMPTY library root); an ORDINARY draw never silently
becomes on-demand product A; a pinned stem bypasses the solo route (reads the manifest, refused when
absent).
"""
import dataclasses
from fractions import Fraction
from pathlib import Path

import pytest

from common.constants import INTRICACY_ORDINARY, INTRICACY_SOLO
from common.domain import GeneratedSubjectPair, Subject
from common.testing.dto_builders import a_brief
from subject_source_dcp import DcpSubjectSource
from subject_source_dcp_select import _meets_intricacy


def _solo_brief(*, seed: int, archetype: str = "sequence", n_bars: int = 2, home_key: str = "C"):
    return dataclasses.replace(
        a_brief(mode="minor" if home_key.endswith("m") else "major", home_key=home_key,
                metre=(4, 4), subject_length_bars=n_bars, harmonic_rhythm="bar", seed=seed,
                archetype=archetype, opening_degree=1),
        intricacy=INTRICACY_SOLO)


def check_generate_subject_frames_and_opens_correctly() -> None:
    """A composed product-A subject spans the frame exactly, opens on the brief's opening degree,
    and carries a gesture provenance string -- across archetypes and seeds."""
    src = DcpSubjectSource()
    for archetype in ("sequence", "scalar", "triadic", "balanced"):
        for seed in (1000, 42, 7):
            s: Subject = src.generate_subject(brief=_solo_brief(seed=seed, archetype=archetype))
            assert isinstance(s, Subject)
            assert sum(s.durations) == Fraction(2, 1), f"span {sum(s.durations)} != 2 bars"
            assert s.degrees[0] == 1, f"opened on {s.degrees[0]}, not the opening degree"
            assert s.gesture, "the subject carries no gesture provenance"


def check_generate_subject_is_deterministic_in_seed() -> None:
    """Same brief seed -> byte-identical subject (A005/A008), so the canon draw is reproducible."""
    src = DcpSubjectSource()
    a = src.generate_subject(brief=_solo_brief(seed=1000))
    b = src.generate_subject(brief=_solo_brief(seed=1000))
    assert a == b


def check_solo_route_reads_no_manifest(tmp_path: Path) -> None:
    """The KEY falsifier: a solo draw composes on-demand and reads no committed library -- it works
    against an EMPTY library root with no frame folder at all, and wraps the composed subject as a
    subject-only pair (cs1_transform='solo', no third line)."""
    src = DcpSubjectSource(library_root=tmp_path / "empty")
    pair = src.generate(brief=_solo_brief(seed=1000))
    assert isinstance(pair, GeneratedSubjectPair)
    assert pair.cs1_transform == "solo"
    assert pair.cs2_degrees is None
    subj = src.generate_subject(brief=_solo_brief(seed=1000))
    assert pair.subject_degrees == list(subj.degrees)
    assert pair.subject_pitch_levels == list(subj.pitch_levels)
    assert pair.gesture == subj.gesture


def check_minor_solo_carries_leading_tone(tmp_path: Path) -> None:
    """A minor solo subject carries a leading-tone alteration (Stage E melodic raise) on the pair,
    so the wrapped line is realised with its warranted sharp -- not a bare natural seventh."""
    src = DcpSubjectSource(library_root=tmp_path / "empty")
    pair = src.generate(brief=_solo_brief(seed=1000, home_key="Am"))
    assert pair.subject_alteration is not None and any(pair.subject_alteration)


def check_pinned_stem_bypasses_the_solo_route(tmp_path: Path) -> None:
    """A pinned subject_stem always names a committed row, so intricacy=solo does NOT short-circuit
    -- it reads the manifest and is FALSIFIABLY refused when the frame folder is absent."""
    src = DcpSubjectSource(library_root=tmp_path / "empty")
    pinned = dataclasses.replace(_solo_brief(seed=1000), subject_stem="whatever")
    with pytest.raises(AssertionError, match="no committed DCP subjects"):
        src.generate(brief=pinned)


def check_ordinary_does_not_fall_back_to_on_demand(tmp_path: Path) -> None:
    """FALSIFIABLE (the 'a solo row is refused by an ordinary draw' invariant, on-demand form): only
    `solo` composes on-demand. An `ordinary` brief against an empty library root is REFUSED (no
    manifest) -- it never silently degrades to a subject-only product-A pair."""
    src = DcpSubjectSource(library_root=tmp_path / "empty")
    ordinary = dataclasses.replace(_solo_brief(seed=1000), intricacy=INTRICACY_ORDINARY)
    with pytest.raises(AssertionError, match="no committed DCP subjects"):
        src.generate(brief=ordinary)


def check_meets_intricacy_solo_admits_any_row() -> None:
    """`solo` is the loosest rung: any committed row satisfies it (it needs no CS certificate),
    so an ordinary/complex row is never wrongly filtered out of a (hypothetical) solo pool."""
    assert _meets_intricacy(row={}, level=INTRICACY_SOLO) is True
