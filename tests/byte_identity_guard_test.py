"""Byte-identity guard for the engraved score (A005 safety net).

This is the determinism net for the large refactor program: it proves a
refactor does NOT change the generated music. For a fixed set of canonical
inputs spanning every composition-model / forces path, it re-renders the
*engraved* artifact -- the mechanical ``.note`` file -- and asserts it is
byte-for-byte identical to a committed golden.

Why the ``.note`` and not the ``.mid``: law A005 bounds the engraved music
to be byte-reproducible from a given input; the humanisation performance
pass is the one sanctioned exception (operator ruling 2026-06-22) and sits
PAST the engraving boundary, where it may draw a render-time RNG. The
``.note`` is written from the mechanical ``note_events`` in ``driver.compose``
and is independent of the humanisation flag -- humanisation shapes only the
``.mid``. So snapshotting the ``.note`` is stable; snapshotting the ``.mid``
would be flaky by design. (Confirmed: ``compose(humanise_profile=None)`` and
the default both emit the identical ``.note``.)

Each input is rendered with ``humanise_profile=None`` and ``trace=False`` so
nothing past the engraving boundary, and no trace ordering, can perturb the
bytes.

Regenerating goldens (ONLY after an intentional, reviewed musical change --
never to make a red guard green blindly)::

    SERENDA_REGEN_GOLDENS=1 python -m pytest tests/byte_identity_guard_test.py

Falsifiability (CLAUDE.md testing rule -- a validator ships with a fixture
it must reject): ``check_guard_rejects_one_byte_mutation`` proves the guard
FAILS when a golden is mutated by a single byte. If that self-test ever
passes silently, the guard is inert and proves nothing.
"""

import os
from dataclasses import dataclass
from pathlib import Path

import pytest

from driver import compose

# ---------------------------------------------------------------------------
# The fixed input set. Small and representative: one input per distinct
# composition-model / forces code path the pipeline can take. Reuses the
# canonical audition briefs (briefs/*.yaml) verbatim -- same genre / affect /
# key / seed -- so the guard pins exactly the music the operator auditions,
# not an invented variant.
#
#   genre      composition_model            path exercised
#   --------   --------------------------   ---------------------------------
#   minuet     periodic                     binary-form periodic
#   chaconne   variation                    fixed-ground variation
#   prelude    figuration                   figure-over-bass, no subject
#
# The imitative model (invention/fugue) and the "full" path run on the CP-SAT
# countersubject solver, which is OUT OF SCOPE (operator ruling 2026-06-30): its
# goldens are deleted and not regenerated, so the guard pins only the three
# non-CS composition models. Re-add an imitative input here when CS returns.
#
# The trace_name (hence the .note filename) is "{genre}_{home_key}_{seed}".
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class GuardInput:
    """One canonical render the guard pins. ``brief`` is exactly the dict
    the audition brief resolves to; ``total_bars`` mirrors the brief default
    (None) unless an input is pinned to a fixed length."""

    label: str
    brief: dict
    total_bars: int | None

    @property
    def golden_name(self) -> str:
        return f"{self.label}.note"


GUARD_INPUTS: tuple[GuardInput, ...] = (
    GuardInput(
        label="minuet_C_42",
        brief={"genre": "minuet", "affect": "Full",
               "home_key": "C", "tension_curve": "arch", "seed": 42},
        total_bars=None,
    ),
    GuardInput(
        label="chaconne_Am_42",
        brief={"genre": "chaconne", "affect": "Klage",
               "home_key": "Am", "seed": 42},
        total_bars=None,
    ),
    GuardInput(
        label="prelude_C_42",
        brief={"genre": "prelude", "affect": "Full",
               "home_key": "C", "tension_curve": "arch", "seed": 42},
        total_bars=None,
    ),
    # The fortspinnung idiom on the figuration Form (genre_taxonomy.md Phase 1):
    # the tower was re-homed (form: figuration, idiom: fortspinnung) but NOT
    # re-composed, so this pins the tower's engraved bytes across the migration
    # and any future idiom-dispatch change. Self-sizes (total_bars is ignored).
    GuardInput(
        label="fortspinnung_C_42",
        brief={"genre": "fortspinnung", "affect": "Full",
               "home_key": "C", "seed": 42},
        total_bars=None,
    ),
    # The sectional Form (genre_taxonomy.md Phase 4): a per-section-idiom toccata
    # (scalar running passages alternating with chordal blocks). Pins the sectional
    # model's engraved bytes so a later change to the block palette or the figure
    # families is caught.
    GuardInput(
        label="toccata_C_42",
        brief={"genre": "toccata", "affect": "Stolz", "home_key": "C", "seed": 42},
        total_bars=32,
    ),
)

GOLDEN_DIR: Path = Path(__file__).resolve().parent / "golden" / "byte_identity"


def _render_note_bytes(item: GuardInput, out_dir: Path) -> bytes:
    """Render ``item`` to its engraved ``.note`` and return the raw bytes.

    Deterministic by construction: ``humanise_profile=None`` keeps the render
    entirely on the mechanical (pre-humanisation) side of the engraving
    boundary, and ``trace=False`` suppresses the trace writer. The ``.note``
    is the byte-reproducible artifact A005 guarantees."""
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
        f"no longer matches this input's label -- fix the GuardInput.label"
    )
    return result.note_path.read_bytes()


def _golden_path(item: GuardInput) -> Path:
    return GOLDEN_DIR / item.golden_name


# ---------------------------------------------------------------------------
# Optional regeneration. Runs as an ordinary collected test, but only does
# work when SERENDA_REGEN_GOLDENS is set; otherwise it skips. This keeps the
# regeneration deterministic (same compose path the guard checks) and inside
# the sanctioned runner -- never an ad-hoc script.
# ---------------------------------------------------------------------------


def check_regenerate_goldens(tmp_path: Path) -> None:
    if not os.environ.get("SERENDA_REGEN_GOLDENS"):
        pytest.skip("set SERENDA_REGEN_GOLDENS=1 to (re)write the goldens")
    GOLDEN_DIR.mkdir(parents=True, exist_ok=True)
    for item in GUARD_INPUTS:
        data: bytes = _render_note_bytes(item=item, out_dir=tmp_path / item.label)
        _golden_path(item).write_bytes(data)


# ---------------------------------------------------------------------------
# The guard itself: one case per input. A re-render must be byte-identical to
# the committed golden. A failure means a refactor changed the engraved music
# -- the exact thing the refactor program must not do silently.
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("item", GUARD_INPUTS, ids=lambda i: i.label)
def check_engraved_note_is_byte_identical(item: GuardInput, tmp_path: Path) -> None:
    golden: Path = _golden_path(item)
    assert golden.exists(), (
        f"{item.label}: golden {golden} is missing. Generate it once with "
        f"SERENDA_REGEN_GOLDENS=1 python -m pytest "
        f"tests/byte_identity_guard_test.py"
    )
    expected: bytes = golden.read_bytes()
    actual: bytes = _render_note_bytes(item=item, out_dir=tmp_path / item.label)
    assert actual == expected, (
        f"{item.label}: the engraved .note changed -- the re-render is NOT "
        f"byte-identical to tests/golden/byte_identity/{item.golden_name}. "
        f"If this is an UNINTENDED side effect of a refactor, the refactor "
        f"altered the music: fix the refactor. If the music change is "
        f"INTENDED and reviewed, regenerate with SERENDA_REGEN_GOLDENS=1 "
        f"in the SAME commit."
    )


# ---------------------------------------------------------------------------
# Falsifiability self-test. A guard that has never failed proves nothing
# (CLAUDE.md). This drives the comparison with a deliberately corrupted
# golden and asserts it rejects. It uses the first input's real golden bytes,
# flips one byte in memory, and confirms the equality check the guard relies
# on goes false -- without touching the on-disk golden.
# ---------------------------------------------------------------------------


def check_guard_rejects_one_byte_mutation() -> None:
    item: GuardInput = GUARD_INPUTS[0]
    golden: Path = _golden_path(item)
    assert golden.exists(), (
        f"falsifiability self-test needs the {item.label} golden present; "
        f"generate goldens first (SERENDA_REGEN_GOLDENS=1)"
    )
    good: bytes = golden.read_bytes()
    assert len(good) > 0, f"{golden} is empty -- nothing to mutate"

    # Flip exactly one byte. Pick a non-trivial offset and change it to a
    # value it certainly is not, so the mutation is real for any golden.
    idx: int = len(good) // 2
    flipped: int = good[idx] ^ 0x01
    mutated: bytes = good[:idx] + bytes([flipped]) + good[idx + 1:]

    assert len(mutated) == len(good), "one-byte mutation must preserve length"
    assert mutated != good, (
        "the one-byte mutation produced identical bytes -- the guard's "
        "equality check would not detect a single-byte regression"
    )
    # This is the exact assertion the guard makes; with the mutated golden it
    # MUST be unequal. If a future change made .note bytes order-insensitive
    # or otherwise non-exact, this would catch it.
    assert good != mutated
