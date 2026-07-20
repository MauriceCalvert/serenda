"""Falsifiable tests for the sectional Form (genre_taxonomy.md Phase 4).

The sectional model's defining behaviour is PER-SECTION IDIOM: the piece CONTRASTS
two block textures (the resolved running idiom against a contrast) and FRAMES +
RETURNS -- the running family opens and closes it, a seed-drawn interior layout
between (seed_must_vary_everything). These pin that the sections genuinely differ,
that a sectional occasion composes fault-clean, and that a section idiom with no
texture is rejected (no silent fallback).
"""

import tempfile
from pathlib import Path

import pytest

from composition_model.sectional import _section_families
from driver import compose


def _compose(genre: str, seed: int = 42, bars: int | None = 32):
    out = Path(tempfile.mkdtemp())
    return compose(
        brief_dict={"genre": genre, "home_key": "C", "seed": seed},
        output_dir=out, total_bars=bars, trace=False, humanise_profile=None,
    )


def check_toccata_composes_fault_clean() -> None:
    r = _compose("toccata")
    errs = [f for f in r.faults if f.severity == "error"]
    assert not errs, f"toccata has hard faults: {[(f.kind, f.detail) for f in errs]}"


def check_sectional_frames_and_contrasts_block_textures() -> None:
    # The sections must genuinely CONTRAST two families and FRAME + RETURN: the
    # running family opens and closes the piece (seed_must_vary_everything replaced
    # the blind i%2 parity alternation with a key-role-anchored, seed-drawn interior
    # layout, so adjacent interior sections MAY share a family -- the frame+contrast
    # is the invariant, not strict alternation).
    r = _compose("toccata")
    families = [fg.figure_family for fg in sorted(r.plan.figurations, key=lambda f: f.start_bar)]
    assert len(set(families)) >= 2, f"sectional did not contrast textures: {families}"
    assert "scalar" in families and "chordal" in families, families
    # The running family (scalar for a toccata) frames the piece and returns to close it.
    assert families[0] == "scalar" and families[-1] == "scalar", families


def check_running_idiom_drives_the_palette() -> None:
    # A chordal-led sectional occasion (overture) opens on the chordal block; a
    # scalar-led one (toccata) opens on scalar -- the resolved idiom is the runner.
    assert _compose("overture").plan.figurations[0].figure_family == "chordal"
    assert _compose("toccata").plan.figurations[0].figure_family == "scalar"


def check_section_family_palette_pairs() -> None:
    # The palette is (running, contrast); contrast is chordal unless the runner is
    # chordal, then scalar -- so the two always differ.
    assert _section_families("scalar") == ("scalar", "chordal")
    assert _section_families("chordal") == ("chordal", "scalar")
    assert _section_families("broken_chord") == ("arpeggio", "chordal")


def check_unrenderable_section_idiom_rejected() -> None:
    # A section idiom with no texture (pedal) is a hard, named error -- not a
    # silent fallback (falsifiable half).
    with pytest.raises(AssertionError, match="no sectional section texture"):
        _section_families("pedal")
