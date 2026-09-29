"""The retired `--target` flag: hidden on every CLI that once took it, and refused with the fix.

Until 2026-09-29 an operator flag, `--target NAME`, chose ONE render dialect for every voice of a
render (compose, `--publish`, `publish.cmd`, `tools/humanise_midi.py`, `tools/reaper_render.py
--genre`). Leaving it out was legal and silent, and a sustained consort then rendered dead-flat
(#0486, ported); no single name could serve a consort mixing patches. A voice's dialect is now its
PATCH's, declared by its instrument mix (`data/humanisation/mix/<stem>.yaml` `target:`), and every
edge takes it from the consort (the Philharmonia cello landing, phase B).

The flag is kept -- hidden from `--help` -- only so an old recipe fails with the fix instead of
argparse's bare "unrecognized arguments": it refuses as it is parsed, before anything composes.
"""
import argparse
from collections.abc import Sequence


class _RetiredTarget(argparse.Action):
    """Refuse `--target` the moment argparse reads it, naming what replaced it."""

    def __call__(self, parser: argparse.ArgumentParser, namespace: argparse.Namespace,
                 values: str | Sequence[object] | None, option_string: str | None = None) -> None:
        assert False, (
            f"--target {values} is retired (2026-09-29): a voice's MIDI dialect is its patch's, declared "
            f"by its instrument mix (data/humanisation/mix/<stem>.yaml `target:`), and every edge takes it "
            f"from the consort -- drop --target. Compose, --publish and publish.cmd need nothing else; "
            f"humanise a standalone .mid with tools/humanise_midi.py IN OUT --consort NAME; render with "
            f"tools/reaper_render.py --mid IN --consort NAME.")


def add_retired_target(parser: argparse.ArgumentParser) -> None:
    """Register the hidden `--target` that refuses (see the module docstring)."""
    parser.add_argument("--target", action=_RetiredTarget, default=argparse.SUPPRESS, help=argparse.SUPPRESS)
