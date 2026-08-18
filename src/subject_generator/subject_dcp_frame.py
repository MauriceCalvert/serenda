"""The DCP subject frame-directory naming convention (one home, three users).

A DCP subject is key/mode-free but tied to a FRAME -- metre, subject length in
bars, harmonic rhythm. That frame names the subfolder a sweep writes into
(`subject_dcp_campaign`), the subfolder promotion commits into
(`subject_dcp_promote`), and the subfolder the committed source resolves a brief
against (`subject_source_dcp`). The naming is shared by all three, so it lives in
its own LEAF module (no engine imports) -- the source seam can import it without
dragging the CP-SAT solver or reintroducing the composition_model cycle.
"""


def frame_dirname(*, metre: tuple[int, int], bars: int, harmonic_rhythm: str) -> str:
    """The per-frame subfolder name, e.g. '4-4_2bar_half_bar'. Encodes the metre
    and bar-length so distinct frames never collide in one library tree."""
    return f"{metre[0]}-{metre[1]}_{bars}bar_{harmonic_rhythm}"
