"""The DCP subject library root, frame-directory + manifest naming (one home, four users).

A DCP subject is key/mode-free but tied to a FRAME -- metre, subject length in
bars, harmonic rhythm. That frame names the subfolder a sweep writes into
(`subject_dcp_campaign`), the subfolder promotion commits into
(`subject_dcp_promote`), and the subfolder the committed source resolves a brief
against (`subject_source_dcp`). The manifest FILENAME inside each subfolder is
shared by the same users. Both names live in this LEAF module (no engine imports)
-- the source seam can import them without dragging the CP-SAT solver or
reintroducing the composition_model cycle.

This leaf is also the one place the libyaml assert lives: every DCP manifest
reader loads through yaml.CSafeLoader, so a venv whose PyYAML lacks the C
extension must fail loudly at import rather than silently fall back to the slow
pure-Python loader on a multi-hundred-megabyte manifest.
"""
from pathlib import Path

import yaml

from common.constants_root import _ROOT

assert yaml.__with_libyaml__, (
    "PyYAML was built without libyaml -- yaml.CSafeLoader is unavailable, so the DCP "
    "manifest readers would fall back to the slow pure-Python loader. Install PyYAML "
    "with its C extension (pip install --force-reinstall --no-binary :none: pyyaml, or "
    "a wheel built against libyaml) in this checkout's .venv."
)

# A sweep writes ONE per-frame manifest (one literal, shared by all readers):
#   subject_prizes.yaml -- the CURATED view: the --manifest-limit top-ranked subjects
#     PLUS the full prize span. The compose source (subject_source_dcp), the `_readme.csv`
#     index, the killed-run finalizer AND the layered CS2 sweep (subject_dcp_layered, which
#     unions the two spans) all read this -- the best subjects, browsably small. The retired
#     `subject_all.yaml` (the uncapped complete set) is gone (operator ruling 2026-09-01): the
#     complete set OOMs structurally and CS2 layers over the CURATED set now.
PRIZES_MANIFEST: str = "subject_prizes.yaml"

# The committed library every frame folder lives under. Here, in the leaf, so the sweep's 3-voice layering reads
# the committed 2-voice frame without importing the compose-side source (subject_source_dcp), whose draw gates
# reach instrument data the register-neutral sweep must not (counterpoint_solver_legal_set.md section 20).
LIBRARY_ROOT: Path = _ROOT / "data" / "counterpoint" / "subjects"


# The folder suffix of a LINE frame (`invertible: false`, sg_engaging_subjects_solution.md 4.6): its
# countersubjects are chosen for their line, not for double-counterpoint capability. An invertible
# frame carries no suffix, so every folder named before the flag keeps its name.
LINE_FRAME_SUFFIX: str = "line"


def frame_dirname(
    *, metre: tuple[int, int], bars: int, harmonic_rhythm: str, voice_count: int = 2,
    invertible: bool = True,
) -> str:
    """The per-frame subfolder name, e.g. '4-4_2bar_half_bar_2v'. Encodes the metre,
    bar-length AND voice count so distinct frames never collide in one library tree.

    The voice count is ALWAYS suffixed (`_2v`, `_3v`), so 2-voice and 3-voice frames are
    symmetric and self-labelling: a 3-voice sinfonia sweep (design S8) layers a third line
    onto the SAME metre/bars/harmonic-rhythm as the 2-voice invention, and each keeps a
    distinct population under its own `_<N>v` subfolder rather than overwriting the other.

    A LINE frame (*invertible* False) takes a further `_line` suffix, so the invertible and the
    line population of one frame never overwrite each other. A line frame is 2-voice: the
    3-voice sweep layers onto the invertible frame, whose every pair inverts."""
    assert invertible or voice_count == 2, (
        f"a line frame is 2-voice, got voice_count {voice_count}: the 3-voice sweep layers its "
        f"third line onto the INVERTIBLE 2-voice frame")
    base: str = f"{metre[0]}-{metre[1]}_{bars}bar_{harmonic_rhythm}_{voice_count}v"
    return base if invertible else f"{base}_{LINE_FRAME_SUFFIX}"


def frame_invertible(frame: dict) -> bool:
    """A manifest `frame:` header's `invertible` flag, True when the header predates it (every
    frame swept before the flag was swept in the invertibility modes). External data: a
    non-boolean is refused, never coerced."""
    value: object = frame.get("invertible", True)
    assert isinstance(value, bool), (
        f"manifest frame header `invertible` must be true or false, got {value!r}; re-run the "
        f"sweep with the current writer")
    return value
