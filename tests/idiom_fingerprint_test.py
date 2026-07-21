"""Falsifiable tests for the figuration idiom-fingerprint checker.

genre_taxonomy.md Phase 2: each figuration idiom carries a distinguishing surface
signature, and the checker must REJECT a render of the wrong idiom. The rejecting
half is the point (CLAUDE.md: a validator ships with a fixture it must reject) --
without it, the checker could be inert and pass everything.
"""

import tempfile
from pathlib import Path

from driver import compose
from figuration.idiom_fingerprint import idiom_fingerprint_faults


def _render(idiom: str) -> list:
    out = Path(tempfile.mkdtemp())
    r = compose(
        brief_dict={"genre": "prelude", "affect": "Freude", "home_key": "C",
                    "tension_curve": "arch", "seed": 42, "idiom": idiom},
        output_dir=out, total_bars=24, trace=False, humanise_profile=None,
    )
    return r.notes


def check_broken_chord_matches_its_own_fingerprint() -> None:
    notes = _render("broken_chord")
    assert idiom_fingerprint_faults(notes=notes, idiom="broken_chord") == []


def check_chromatic_matches_its_own_fingerprint() -> None:
    notes = _render("chromatic")
    assert idiom_fingerprint_faults(notes=notes, idiom="chromatic") == []


def check_chromatic_render_fails_broken_chord_fingerprint() -> None:
    # The falsifiable half: a chromatic render must NOT pass the broken_chord
    # (arpeggiated) fingerprint -- its lead is full of semitone steps.
    notes = _render("chromatic")
    assert idiom_fingerprint_faults(notes=notes, idiom="broken_chord") != []


def check_broken_chord_render_fails_chromatic_fingerprint() -> None:
    # A broken_chord render must NOT pass the chromatic fingerprint -- it has
    # almost no semitone steps.
    notes = _render("broken_chord")
    assert idiom_fingerprint_faults(notes=notes, idiom="chromatic") != []


def check_scalar_matches_its_own_fingerprint() -> None:
    notes = _render("scalar")
    assert idiom_fingerprint_faults(notes=notes, idiom="scalar") == []


def check_walking_bass_matches_its_own_fingerprint() -> None:
    notes = _render("walking_bass")
    assert idiom_fingerprint_faults(notes=notes, idiom="walking_bass") == []


def check_scalar_render_fails_broken_chord_fingerprint() -> None:
    # A scalar run (stepwise) must NOT pass the broken_chord (arpeggiated) check.
    notes = _render("scalar")
    assert idiom_fingerprint_faults(notes=notes, idiom="broken_chord") != []


def check_broken_chord_render_fails_scalar_fingerprint() -> None:
    # A broken_chord render (leaps) must NOT pass the scalar (stepwise) check.
    notes = _render("broken_chord")
    assert idiom_fingerprint_faults(notes=notes, idiom="scalar") != []


def check_unfingerprinted_idiom_abstains() -> None:
    # An idiom with no fingerprint yet (fortspinnung renders via the tower)
    # returns no faults rather than a false rejection.
    notes = _render("broken_chord")
    assert idiom_fingerprint_faults(notes=notes, idiom="fortspinnung") == []
