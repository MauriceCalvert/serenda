"""The --annotate default is MODE-DEPENDENT (operator 2026-07-21): ON for a plain
compose (a self-describing score for analysis), OFF for --publish (a clean urtext
publication); an explicit --annotate / --no-annotate overrides either. This pins the
single source of that rule, compose_run._resolve_annotate.

Each check is the falsifiable counter-fixture: a flat default (always True, or
`not publish` ignoring the explicit flag) fails one of these.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

from compose_run import _resolve_annotate  # noqa: E402


def check_unset_compose_annotates() -> None:
    """No flag + plain compose -> ON (self-describing)."""
    assert _resolve_annotate(annotate=None, publish=False) is True


def check_unset_publish_is_clean_urtext() -> None:
    """No flag + --publish -> OFF (a publication is clean urtext)."""
    assert _resolve_annotate(annotate=None, publish=True) is False


def check_explicit_annotate_overrides_publish_default() -> None:
    """--annotate --publish -> ON, despite the publish default (explicit wins)."""
    assert _resolve_annotate(annotate=True, publish=True) is True


def check_explicit_no_annotate_overrides_compose_default() -> None:
    """--no-annotate on a plain compose -> OFF, despite the compose default."""
    assert _resolve_annotate(annotate=False, publish=False) is False
