"""The DCP subject frame-directory + manifest naming (one home, four users).

A DCP subject is key/mode-free but tied to a FRAME -- metre, subject length in
bars, harmonic rhythm. That frame names the subfolder a sweep writes into
(`subject_dcp_campaign`), the subfolder promotion commits into
(`subject_dcp_promote`), and the subfolder the committed source resolves a brief
against (`subject_source_dcp`). The manifest FILENAME inside each subfolder is
shared by the same users. Both names live in this LEAF module (no engine
imports) -- the source seam can import them without dragging the CP-SAT solver or
reintroducing the composition_model cycle.
"""

# The subject-manifest filename a sweep writes and the source/promoter read (one
# literal, not three): `<frame-dir>/dcp_subjects.yaml`.
MANIFEST_NAME: str = "dcp_subjects.yaml"


def frame_dirname(*, metre: tuple[int, int], bars: int, harmonic_rhythm: str) -> str:
    """The per-frame subfolder name, e.g. '4-4_2bar_half_bar'. Encodes the metre
    and bar-length so distinct frames never collide in one library tree."""
    return f"{metre[0]}-{metre[1]}_{bars}bar_{harmonic_rhythm}"
