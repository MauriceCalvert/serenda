"""Byte-identity guard focused on the COUNTERSUBJECT CP-SAT solver paths.

WHY A SECOND GUARD (subject_generator_decomposition.md sec 7.1)
--------------------------------------------------------------
``byte_identity_guard_test.py`` pins one input per composition-model / forces
path -- broad coverage, but only ONE imitative-with-countersubject input
(``invention_C_42``) plus one 3-voice consort (``sinfonia_C_42``). The
upcoming contributor refactor moves COUNTERSUBJECT-specific CP-SAT blocks out
of the generic solver, and CP-SAT is ORDER-SENSITIVE: re-ordered constraint
emission can change the solved CS and therefore the engraved ``.note``. Two
imitative inputs are too few to exercise the CS solver's order-fragile paths
across seeds.

This module adds CS-heavy inputs -- fugue / invention / sinfonia across
several seeds and keys -- so the CS solver's reachable, order-sensitive blocks
are pinned by the guard. When the refactor lands, ANY change to CS constraint
emission order that perturbs a solved CS fails one of these goldens.

WHAT EACH INPUT PROVABLY EXERCISES (cite: src/subject_generator/solver.py)
--------------------------------------------------------------------------
Every CS solve here runs through ``_solve_best_cs_safe`` ->
``solve_pitch_sequence`` with TWO fixed voices (subject+answer for CS1,
subject+cs1 for CS2), so each input pins:
  * Step 2 multi-fixed-voice strong-beat consonance (solver.py ~:288-339) --
    the ``consonant_cs_degrees`` gate over BOTH fixed voices (double
    counterpoint, #0056).
  * Step 8 pairwise parallel-perfect forbidden-assignments over each fixed
    voice (solver.py ~:516-542) -- order-sensitive ``add_forbidden_assignments``.
  * The C04 variable-intervals strong-beat exclusion (solver.py ~:306-318)
    whenever ``compute_variable_intervals`` is non-empty for the genre.
Genres with ``stretto != "none"`` additionally pin:
  * Step 8b stretto-compatibility forbidden-assignments (solver.py ~:547-578)
    -- the incoming-subject parallel ban, emitted per overlapping CS index
    pair (order-sensitive).
``sinfonia`` (voice_count 3, inversion_distances [7,7]) additionally pins the
CS2 solve (generate.py ~:423-436) -- a SECOND ``generate_countersubject``
against [subject, cs1].

WHAT #0092 MADE REACHABLE (was: unreachable): when this guard was written the
suspension reification and the strong-beat-dissonance price were DEAD on the
live path -- the reification gated on a SINGLE fixed voice (every live CS solve
carries two) and the SBD weight shipped at 0 -- so both were proven only by the
model-level snapshot (cs_solver_model_snapshot_test.py), which drives the solver
directly. #0092 restored both on the LIVE path: the reification generalised to
the two-fixed-voice CS (it leans on the subject, ``fixed_voices[0]``) and
``data/rules/cs_weights.yaml`` now ships ``suspension_individual_bonus`` 40 /
``suspension_chain_bonus`` 60 / ``strong_beat_dissonance_penalty`` 25 (all > 0).
So a live CS solve can now reify a prepared suspension, and these end-to-end
goldens pin whatever it emits; the model-level snapshot still ADDITIONALLY pins
the order-fragile constraint emission directly.

The render path, ``.note`` rationale (A005), and regeneration mechanism are
IDENTICAL to byte_identity_guard_test.py -- this module reuses that contract,
adding only CS-focused inputs:

    SERENDA_REGEN_GOLDENS=1 python -m pytest tests/cs_byte_identity_guard_test.py
"""

import os
from dataclasses import dataclass
from pathlib import Path

import pytest

from driver import compose


@dataclass(frozen=True)
class CsGuardInput:
    """One CS-focused canonical render. ``brief`` is the resolved brief dict;
    ``total_bars`` mirrors the brief default (None)."""

    label: str
    brief: dict
    total_bars: int | None

    @property
    def golden_name(self) -> str:
        return f"{self.label}.note"


# The trace_name (hence .note filename) is "{genre}_{home_key}_{seed}". Labels
# below MUST match that exactly. Keys/seeds are chosen distinct from the
# existing byte_identity goldens (invention_C_42, sinfonia_C_42) so neither
# guard's goldens collide. Every entry was confirmed to COMPOSE through the
# public compose() API before inclusion (the pipeline must produce a .note;
# fugue_2/Am/42 was tried and REJECTED -- it aborts in the entry planner with
# an overlapping-entries assertion, a separate pipeline defect flagged out of
# band, not a viable guard input).
#
#   genre      key  seed   CS path provably exercised (beyond the shared core)
#   ---------  ---  ----   ------------------------------------------------
#   invention  C    7      stretto=expected: Step 8b stretto ban (CS1)
#   invention  G    42     same, different key -> different consonance gate
#   fugue_2    Cm   7      stretto=required: Step 8b always armed (CS1); minor
#   full       C    7      stretto=expected, major (CS1)
#   sinfonia   C    7      voice_count 3: CS2 solve vs [subject, cs1]
#   sinfonia   Em   42     CS2 solve, minor key, different consonance gate
#   sinfonia   G    7      CS2 solve, major non-C key
CS_GUARD_INPUTS: tuple[CsGuardInput, ...] = (
    CsGuardInput(
        label="invention_C_7",
        brief={"genre": "invention", "affect": "Freude",
               "home_key": "C", "tension_curve": "arch", "seed": 7},
        total_bars=None,
    ),
    CsGuardInput(
        label="invention_G_42",
        brief={"genre": "invention", "affect": "Freude",
               "home_key": "G", "tension_curve": "arch", "seed": 42},
        total_bars=None,
    ),
    CsGuardInput(
        label="fugue_2_Cm_7",
        brief={"genre": "fugue_2", "affect": "Klage",
               "home_key": "Cm", "tension_curve": "arch", "seed": 7},
        total_bars=None,
    ),
    CsGuardInput(
        label="full_C_7",
        brief={"genre": "full", "affect": "Full",
               "home_key": "C", "tension_curve": "arch", "seed": 7},
        total_bars=None,
    ),
    CsGuardInput(
        label="sinfonia_C_7",
        brief={"genre": "sinfonia", "affect": "Freude",
               "home_key": "C", "tension_curve": "arch", "seed": 7},
        total_bars=None,
    ),
    CsGuardInput(
        label="sinfonia_Em_42",
        brief={"genre": "sinfonia", "affect": "Klage",
               "home_key": "Em", "tension_curve": "arch", "seed": 42},
        total_bars=None,
    ),
    CsGuardInput(
        label="sinfonia_G_7",
        brief={"genre": "sinfonia", "affect": "Freude",
               "home_key": "G", "tension_curve": "arch", "seed": 7},
        total_bars=None,
    ),
)

# Determinism double-render (TASK 2) is the expensive case -- it renders an
# input TWICE. To prove run-to-run determinism on every reachable CS path
# WITHOUT doubling the slow 3-voice renders, the double-render covers a
# representative subset: one of each CS shape -- a 2-voice CS1 (invention),
# the stretto=required CS1 (fugue_2), and one 3-voice CS2 (sinfonia). The
# byte-identity case above already re-renders ALL inputs once against their
# goldens, so the remaining inputs are not un-checked -- only their
# *self-consistency across two renders* is sampled rather than exhausted.
CS_DETERMINISM_INPUTS: tuple[CsGuardInput, ...] = (
    CS_GUARD_INPUTS[0],  # invention_C_7  -- 2-voice CS1
    CS_GUARD_INPUTS[2],  # fugue_2_Cm_7   -- stretto=required CS1
    CS_GUARD_INPUTS[4],  # sinfonia_C_7   -- 3-voice CS2
)

GOLDEN_DIR: Path = Path(__file__).resolve().parent / "golden" / "byte_identity"


def _render_note_bytes(item: CsGuardInput, out_dir: Path) -> bytes:
    """Render ``item`` to its engraved ``.note`` and return the raw bytes.

    Deterministic by construction: ``humanise_profile=None`` keeps the render
    on the mechanical (pre-humanisation) side of the engraving boundary, and
    ``trace=False`` suppresses the trace writer -- exactly the contract
    byte_identity_guard_test.py uses, so the two guards pin the same artifact."""
    result = compose(
        brief_dict=dict(item.brief),
        output_dir=out_dir,
        total_bars=item.total_bars,
        trace=False,
        humanise_profile=None,
    )
    assert result.note_path is not None, (
        f"{item.label}: compose did not write a .note (output_dir was passed; "
        f"this should never be None) -- the guard cannot snapshot nothing"
    )
    expected: Path = out_dir / item.golden_name
    assert result.note_path == expected, (
        f"{item.label}: expected .note at {expected} but compose wrote "
        f"{result.note_path}; the trace_name '{{genre}}_{{home_key}}_{{seed}}' "
        f"no longer matches this input's label -- fix the CsGuardInput.label"
    )
    return result.note_path.read_bytes()


def _golden_path(item: CsGuardInput) -> Path:
    return GOLDEN_DIR / item.golden_name


def check_regenerate_cs_goldens(tmp_path: Path) -> None:
    if not os.environ.get("SERENDA_REGEN_GOLDENS"):
        pytest.skip("set SERENDA_REGEN_GOLDENS=1 to (re)write the CS goldens")
    GOLDEN_DIR.mkdir(parents=True, exist_ok=True)
    for item in CS_GUARD_INPUTS:
        data: bytes = _render_note_bytes(item=item, out_dir=tmp_path / item.label)
        _golden_path(item).write_bytes(data)


@pytest.mark.parametrize("item", CS_GUARD_INPUTS, ids=lambda i: i.label)
def check_cs_engraved_note_is_byte_identical(
    item: CsGuardInput, tmp_path: Path,
) -> None:
    golden: Path = _golden_path(item)
    assert golden.exists(), (
        f"{item.label}: golden {golden} is missing. Generate it once with "
        f"SERENDA_REGEN_GOLDENS=1 python -m pytest "
        f"tests/cs_byte_identity_guard_test.py"
    )
    expected: bytes = golden.read_bytes()
    actual: bytes = _render_note_bytes(item=item, out_dir=tmp_path / item.label)
    assert actual == expected, (
        f"{item.label}: the engraved .note changed -- the re-render is NOT "
        f"byte-identical to tests/golden/byte_identity/{item.golden_name}. "
        f"If this is an UNINTENDED side effect of the countersubject "
        f"contributor refactor, the refactor altered the CS solve (likely a "
        f"changed CP-SAT emission order): fix the refactor. If the music "
        f"change is INTENDED and reviewed, regenerate with "
        f"SERENDA_REGEN_GOLDENS=1 in the SAME commit."
    )


# ---------------------------------------------------------------------------
# End-to-end determinism proof (TASK 2): each CS input must render BYTE-
# IDENTICAL twice in the same process. A005 guarantees this, but proving it
# NOW means a later flake is attributable to the refactor, not pre-existing
# non-determinism in the CS paths. Renders each input twice and compares; does
# NOT need the golden, so it runs even before goldens are committed.
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("item", CS_DETERMINISM_INPUTS, ids=lambda i: i.label)
def check_cs_render_is_deterministic_twice(
    item: CsGuardInput, tmp_path: Path,
) -> None:
    first: bytes = _render_note_bytes(item=item, out_dir=tmp_path / f"{item.label}_a")
    second: bytes = _render_note_bytes(item=item, out_dir=tmp_path / f"{item.label}_b")
    assert first == second, (
        f"{item.label}: two renders of the SAME brief produced different "
        f".note bytes -- the countersubject path is NON-deterministic "
        f"run-to-run (an A005 violation). A later refactor flake could not be "
        f"distinguished from this; fix the non-determinism before relying on "
        f"the CS guard."
    )


# ---------------------------------------------------------------------------
# Falsifiability self-test (CLAUDE.md). Mirrors the parent guard: a one-byte
# mutation of a real golden must be detected by the exact equality the guard
# relies on. Uses the first CS input's golden; never touches it on disk.
# ---------------------------------------------------------------------------


def check_cs_guard_rejects_one_byte_mutation() -> None:
    item: CsGuardInput = CS_GUARD_INPUTS[0]
    golden: Path = _golden_path(item)
    assert golden.exists(), (
        f"falsifiability self-test needs the {item.label} golden present; "
        f"generate goldens first (SERENDA_REGEN_GOLDENS=1)"
    )
    good: bytes = golden.read_bytes()
    assert len(good) > 0, f"{golden} is empty -- nothing to mutate"
    idx: int = len(good) // 2
    flipped: int = good[idx] ^ 0x01
    mutated: bytes = good[:idx] + bytes([flipped]) + good[idx + 1:]
    assert len(mutated) == len(good), "one-byte mutation must preserve length"
    assert mutated != good, (
        "the one-byte mutation produced identical bytes -- the guard's "
        "equality check would not detect a single-byte CS regression"
    )
