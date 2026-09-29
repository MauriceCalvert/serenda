"""The annotation header's Instrument row reads the actual binding, never a
mislabel (finding 0149): the consort name, else the per-voice instrumentation consort,
else the default binding's instrument (`data/formations/_defaults.yaml`, read from data since
the parts core's K10, M011). Falsifiable: only the binding differs across the cases, and it
changes the identity. Tests build_header._instrument directly (the function the retired scalar
instrument_profile.name used to feed)."""

from dataclasses import replace

import pytest

import annotation.build_header as build_header
from annotation.build_header import _instrument
from common.formation_binding import default_instrument
from common.testing.dto_builders import a_brief


def check_bare_keyboard_reads_the_default_bindings_instrument() -> None:
    assert _instrument(a_brief()) == default_instrument()


def check_the_default_instrument_is_read_from_data_not_named(monkeypatch: pytest.MonkeyPatch) -> None:
    """Falsifiable (M011, nvoice_parts.md S10.6 item 128): a default binding on another instrument names that
    instrument; a literal in the header would still say the old one."""
    monkeypatch.setattr(build_header, "default_instrument", lambda: "organ")
    assert _instrument(a_brief()) == "organ"


def check_consort_reads_its_name() -> None:
    got = _instrument(replace(a_brief(), consort="florence"))
    assert got == "florence", got


def check_forces_reads_the_joined_consort() -> None:
    got = _instrument(replace(a_brief(), instrumentation=("recorder_alto", "viol_bass")))
    assert got == "recorder_alto + viol_bass", got
