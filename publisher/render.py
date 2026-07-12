"""Render a performance ``.human.mid`` to FLAC through the REAPER / Sforzando host.

The published render is the audition listening condition: the piece's consort (alto
recorder, viole de gambe, ...) voiced by Sforzando under Werckmeister III / A4=415.
The tuning and the SFZ patch are NOT applied here in Python -- they live in each
voice's saved REAPER project (an fx_source ``.rpp``; ``reaper.yaml`` maps the
ensemble's mix stems to them), whose FLAC ``<RENDER_CFG>`` this render inherits.

FluidSynth was retired 2026-07-08 (operator ruling): there is no default-instrument
render, so a piece MUST bind an ensemble to be rendered -- a piece without one fails
loudly rather than falling back (no fallback is a sin). This is edge IO (A006/A008):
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
    Path(__file__).resolve().parent.parent / "tools" / "reaper_render.py"
)


def _render_cmd(
    *,
    human_mid: Path,
    out_flac: Path,
    ensemble: str,
    reaper_config: Path | None,
    reverb: bool,
) -> list[str]:
    """The reaper_render.py argv for this render. ``--no-reverb`` is appended when
    ``reverb`` is off (a dry render, ignoring reaper.yaml's ``reverb_bus``); reverb
    on is the default (the shared convolution room applies if reaper.yaml configures
    one). Pure -- built here so it is testable without shelling out."""
    cmd: list[str] = [
        sys.executable, str(_REAPER_RENDER),
        "--mid", str(human_mid),
        "--ensemble", ensemble,
        "--out", str(out_flac),
    ]
    if reaper_config is not None:
        cmd += ["--reaper-config", str(reaper_config)]
    if not reverb:
        cmd += ["--no-reverb"]
    # publish composes velocity-mode (no cc dynamic target is wired into the
    # publish path yet), so its .human.mid legitimately carries no dynamic CC --
    # opt out of the reaper interface's cc-dynamics guard here. A cc render (VPO)
    # keeps the guard on via a direct reaper_render call.
    cmd += ["--allow-flat-dynamics"]
    return cmd


def render_flac(
    *,
    human_mid: Path,
    out_flac: Path,
    ensemble: str,
    reaper_config: Path | None = None,
    reverb: bool = True,
) -> Path:
    """Render ``human_mid`` to ``out_flac`` through the ``ensemble``'s per-voice
    Sforzando fx_sources (``reaper.yaml``), inheriting each project's Werckmeister/415
    tuning and FLAC render format. ``reverb`` on (default) applies the shared
    convolution room when reaper.yaml configures one; ``reverb=False`` renders dry.
    Returns ``out_flac``.

    Throws (never degrades): a missing MIDI, an empty ensemble, or a REAPER render
    that fails / leaves no FLAC each abort loudly, so a published bundle is never
    half-real."""
    assert human_mid.exists(), f"no performance MIDI to render: {human_mid}"
    assert ensemble, (
        "the REAPER render needs an ensemble -- FluidSynth's default-instrument "
        "render was retired 2026-07-08; the genre/brief must bind an ensemble"
    )
    out_flac.parent.mkdir(parents=True, exist_ok=True)
    cmd: list[str] = _render_cmd(
        human_mid=human_mid, out_flac=out_flac, ensemble=ensemble,
        reaper_config=reaper_config, reverb=reverb,
    )
    proc = subprocess.run(cmd, capture_output=True, text=True)
    assert proc.returncode == 0 and out_flac.exists(), (
        f"REAPER FLAC render failed (exit {proc.returncode}) for ensemble "
        f"{ensemble!r}: {(proc.stderr or proc.stdout or '')[-600:]}"
    )
    return out_flac
