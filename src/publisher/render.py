"""Render a performance ``.human.mid`` to FLAC through the REAPER / Sforzando host.

The published render is the audition listening condition: the piece's consort (alto
recorder, viole de gambe, ...) voiced by Sforzando under Werckmeister III / A4=415.
The SFZ patch and the A4=415 reference pitch live in each voice's saved REAPER project
(an fx_source ``.rpp``; ``reaper.yaml`` maps the consort's mix stems to them). The FLAC bit
depth does not: ``reaper.yaml`` ``render_format`` (24-bit) is written into every project. Nor does the
TEMPERAMENT: Sforzando's Scala
microtuning never reaches the audio (#0366), so ``tools/reaper_render.py`` tunes
``reaper.yaml``'s ``tuning`` into each voice's patch, key by key (#0469).

The default-instrument render was retired 2026-07-08 (operator ruling): there is no
generic fallback voice, so a piece MUST bind an consort to be rendered -- a piece
without one fails loudly rather than falling back (no fallback is a sin). This is edge IO (A006/A008):
it shells out to ``tools/reaper_render.py`` (the REAPER project generator + headless
``-renderproject``) and throws -- never silently degrades -- when REAPER, an
fx_source ``.rpp``, or a non-empty FLAC is missing.
"""

import subprocess
import sys
from pathlib import Path

# The REAPER project generator + headless renderer (a tool, invoked as a subprocess
# -- the domain never imports the infrastructure adapter, A006/A009).
_REAPER_RENDER: Path = (
    Path(__file__).resolve().parent.parent.parent / "tools" / "reaper_render.py"
)


def _render_cmd(
    *,
    human_mid: Path,
    out_flac: Path,
    consort: str,
    reaper_config: Path | None,
    reverb: bool,
    allow_flat_dynamics: bool = True,
) -> list[str]:
    """The reaper_render.py argv for this render. ``--no-reverb`` is appended when
    ``reverb`` is off (a dry render, ignoring reaper.yaml's ``reverb_bus``); reverb
    on is the default (the shared convolution room applies if reaper.yaml configures
    one). ``--allow-flat-dynamics`` is appended while ``allow_flat_dynamics`` holds.
    Pure -- built here so it is testable without shelling out."""
    cmd: list[str] = [
        sys.executable, str(_REAPER_RENDER),
        "--mid", str(human_mid),
        "--consort", consort,
        "--out", str(out_flac),
    ]
    if reaper_config is not None:
        cmd += ["--reaper-config", str(reaper_config)]
    if not reverb:
        cmd += ["--no-reverb"]
    # A velocity-mode .human.mid legitimately carries no dynamic CC, so it opts out of
    # the reaper interface's cc-dynamics guard: a compose --render or a --publish with no
    # --target, or with a velocity one. A cc-mode render (VPO, SINE) passes
    # allow_flat_dynamics=False and keeps the guard on. Both edges read one rule,
    # humanisation.target.flat_dynamics_allowed (L017).
    if allow_flat_dynamics:
        cmd += ["--allow-flat-dynamics"]
    return cmd


def render_flac(
    *,
    human_mid: Path,
    out_flac: Path,
    consort: str,
    reaper_config: Path | None = None,
    reverb: bool = True,
    allow_flat_dynamics: bool = True,
) -> Path:
    """Render ``human_mid`` to ``out_flac`` through the ``consort``'s per-voice
    Sforzando fx_sources (``reaper.yaml``), inheriting each project's A4=415
    reference pitch and FLAC render format (the temperament is tuned into each voice's patch, #0469). ``reverb`` on (default) applies the shared
    convolution room when reaper.yaml configures one; ``reverb=False`` renders dry.
    ``allow_flat_dynamics`` (default, a velocity-mode .human.mid) lifts reaper_render's
    moving-CC dynamics guard; pass False for a cc-mode render so the guard holds.
    Returns ``out_flac``.

    Throws (never degrades): a missing MIDI, an empty consort, or a REAPER render
    that fails / leaves no FLAC each abort loudly, so a published bundle is never
    half-real."""
    assert human_mid.exists(), f"no performance MIDI to render: {human_mid}"
    assert consort, (
        "the REAPER render needs an consort -- the default-instrument "
        "render was retired 2026-07-08; the genre/brief must bind an consort"
    )
    out_flac.parent.mkdir(parents=True, exist_ok=True)
    cmd: list[str] = _render_cmd(
        human_mid=human_mid, out_flac=out_flac, consort=consort,
        reaper_config=reaper_config, reverb=reverb,
        allow_flat_dynamics=allow_flat_dynamics,
    )
    proc = subprocess.run(cmd, capture_output=True, text=True)
    assert proc.returncode == 0 and out_flac.exists(), (
        f"REAPER FLAC render failed (exit {proc.returncode}) for consort "
        f"{consort!r}: {(proc.stderr or proc.stdout or '')[-600:]}"
    )
    return out_flac
