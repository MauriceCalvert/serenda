"""Canonical keyboard layouts use the same binding and certificate names throughout."""
import pytest

from mix.consort import load_consort_binding
from mix.consort_layouts import CONSORTS_DIR, certificate_owner, consort_document, resolve_layout
from publisher.certificate_io import certificate_path, read_certificate


def _keyboard_layouts() -> list[tuple[str, str, int]]:
    return [(path.stem, name, len(layout["voices"]))
            for path in sorted(CONSORTS_DIR.glob("*.yaml"))
            for name, layout in consort_document(path.stem).get("layouts", {}).items()]


@pytest.mark.parametrize(("consort", "layout", "count"), _keyboard_layouts())
def check_each_keyboard_layout_resolves_and_has_its_own_certificate(consort: str, layout: str, count: int) -> None:
    binding = load_consort_binding(consort, voice_count=count, layout=layout)
    assert len(binding.rows) == count
    directory = CONSORTS_DIR.parent / "tuning" / "certificates"
    owner = certificate_owner(consort, layout)
    assert read_certificate(certificate_path(directory, owner), consort=owner).consort == owner


def check_a_removed_consort_name_is_refused() -> None:
    with pytest.raises(AssertionError, match="Choose a canonical consort"):
        resolve_layout("harpsichord4_woven", voice_count=4)
