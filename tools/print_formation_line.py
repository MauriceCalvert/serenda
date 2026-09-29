"""Print a piece's FORMATION line -- the one piece of score information Bob is told beside a `.note` in which more
than one player sounds (workflow/bob.md; docs/Tier3_Design/nvoice_parts.md S8.3).

Usage:
    .venv\\Scripts\\python.exe tools\\formation_line.py <piece.brief>

The line is derived from the piece's formation binding: the consort its `.brief` names, or the default binding
(`data/formations/_defaults.yaml`) of a genre that names none. Each instrument's words are its file's `label:`.
Never hand-write the line; the multi-part blind-read protocol (workflow/runbook.md) copies it beside the neutral
`.note`.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Sequence

import yaml

from annotation.formation_line import formation_line
from common.constants import INSTRUMENTS_DIR
from common.domain_formation_binding import FormationBinding
from common.formation_binding import load_default_binding
from mix.consort import consort_placeholders, load_consort_binding
from playability.playability_schema_loader import load_instrument_data


def line_for(*, consort: str | None, voice_count: int) -> str:
    """The FORMATION line of a piece of *voice_count* voices on *consort* (None: the default binding)."""
    binding: FormationBinding = (
        load_default_binding(voice_count=voice_count) if consort is None
        else load_consort_binding(consort, voice_count=voice_count))
    files = {stem: load_instrument_data(INSTRUMENTS_DIR / f"{stem}.yaml") for stem in set(binding.instruments)}
    return formation_line(
        binding=binding,
        labels={stem: str(data["label"]) for stem, data in files.items()},
        actuator_counts={stem: len(data["actuators"]) for stem, data in files.items()},
        placeholders=frozenset() if consort is None else consort_placeholders(consort))


def line_of_brief(path: Path) -> str:
    """The FORMATION line of the piece a `.brief` describes (its `consort:` and `voice_count:`)."""
    brief = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(brief, dict) and isinstance(brief.get("voice_count"), int), (
        f"{path}: not a .brief (a mapping with an int `voice_count`)")
    consort = brief.get("consort")
    assert consort is None or isinstance(consort, str), f"{path}: `consort` must be a consort stem, got {consort!r}"
    return line_for(consort=consort, voice_count=brief["voice_count"])


def main(argv: Sequence[str]) -> int:
    assert len(argv) == 1, "usage: print_formation_line.py <piece.brief>"
    path = Path(argv[0])
    assert path.is_file(), f"{path}: no such .brief"
    # The line carries a middle dot; a Windows console's code page may not encode it.
    sys.stdout.reconfigure(errors="backslashreplace")
    print(line_of_brief(path))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
