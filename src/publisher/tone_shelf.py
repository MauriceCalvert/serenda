"""The TONE SHELF on a voice's track: what the render writes into REAPER for an instrument whose mix states
`high_shelf:` (`mix.mix_tone_shelf`). The effect is a JSFX committed beside the fx_sources,
`fx_sources/jsfx/tone_shelf.jsfx` (an RBJ high shelf), appended after the sampler (and after a resonator bank, where
the voice has one); REAPER loads a JSFX only from its own Effects folder, so the render installs the committed file
there under `serenda/` (`publisher.sympathetic_strings.install_jsfx`, the bank's installer). A linear filter moves
no pitch, so the temperament certificate does not key the shelf (`publisher.certificate_key`).
"""
from pathlib import Path

from mix.mix_tone_shelf import HighShelf

JSFX_SOURCE: Path = Path(__file__).resolve().parent / "fx_sources" / "jsfx" / "tone_shelf.jsfx"
# The name REAPER gives the installed copy: its path under the resource folder's Effects/.
JSFX_NAME: str = "serenda/tone_shelf.jsfx"


def shelf_sliders(shelf: HighShelf) -> tuple[float, ...]:
    """The shelf's slider values, in the order the JSFX declares them: corner frequency, then gain."""
    return shelf.freq_hz, shelf.gain_db
