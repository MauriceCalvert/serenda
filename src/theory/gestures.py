"""``GestureSeed`` -- the surface engine's contour+rhythm carrier.

Once the facade for the head-gesture VOCABULARY (the curated ``head_gestures.yaml`` fed to
the kopfmotiv search); that vocabulary was retired with the kopfmotiv engine (retirement
Phase 4). What remains is ``GestureSeed`` (defined in ``theory.gestures_seed_build``), still
used by the live surface engine (``surface.arioso_fill`` / ``melody_fill`` / ``surface_deploy``
/ ``surface_render``, ``analysis.proof.opening_cell_pin``); this facade re-exports it so those
callers resolve ``theory.gestures.GestureSeed`` unchanged.
"""

from __future__ import annotations

from theory.gestures_seed_build import GestureSeed

__all__ = ["GestureSeed"]
