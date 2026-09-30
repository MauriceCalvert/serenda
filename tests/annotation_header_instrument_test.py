"""The annotation header's Instrument row reads the actual binding, never a
mislabel (finding 0149): the consort name, else the default binding's instrument
(`data/formations/_defaults.yaml`, read from data since the parts core's K10, M011); its Force
row is `consort` exactly when a consort is bound. Falsifiable: only the binding differs across
the cases, and it changes the identity. Tests build_header._instrument (the function the retired
scalar instrument_profile.name used to feed) and build_header._force directly."""

from dataclasses import replace

import pytest

import annotation.build_header as build_header
from annotation.build_header import _force, _instrument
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


def check_a_bare_keyboard_render_is_forced_keyboard() -> None:
    assert _force(a_brief()) == "keyboard"


def check_a_bound_consort_is_forced_consort() -> None:
    """Falsifiable: the same brief with a consort bound flips the Force row; a Force read of anything but the consort
    would leave it `keyboard`."""
    assert _force(replace(a_brief(), consort="florence")) == "consort"
