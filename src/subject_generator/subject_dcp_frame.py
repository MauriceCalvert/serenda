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


def frame_dirname(
    *, metre: tuple[int, int], bars: int, harmonic_rhythm: str, voice_count: int = 2,
) -> str:
    """The per-frame subfolder name, e.g. '4-4_2bar_half_bar'. Encodes the metre
    and bar-length so distinct frames never collide in one library tree.

    A 3-voice sinfonia sweep (design S8, nvoice_cs2_source.md) layers a third line
    onto the SAME metre/bars/harmonic-rhythm as the 2-voice invention, so a distinct
    library population is kept under a `_<N>v` suffix (`4-4_1bar_bar_3v`) rather than
    OVERWRITING the 2-voice frame. The suffix appears only for *voice_count* >= 3; the
    2-voice key is byte-unchanged (the default), so every committed 2-voice frame path
    resolves exactly as before."""
    base: str = f"{metre[0]}-{metre[1]}_{bars}bar_{harmonic_rhythm}"
    return f"{base}_{voice_count}v" if voice_count >= 3 else base
