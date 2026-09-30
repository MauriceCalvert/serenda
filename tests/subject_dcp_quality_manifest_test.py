"""Property checks on the PROMOTED library manifests under the quality-first order (subject_quality_first.md P8;
operator rulings R5 and Q2, 2026-09-29).

No golden file and no comparison with past output (E008): each check is a property a manifest must hold as it
stands. A frame stamped `order: quality_first` must

- store, on every row of either span, exactly the faults a live recount of its own subject line gives
  (subject_faults.stored_fault_disagreements -- a changed predicate takes a NEW id, so nothing may disagree), and
- list no faulted row before a fault-free one in either span (quality is outermost).

A frame written before the order existed carries no stamp and is not judged here: its re-sweep stamps it. The
checker ships the manifests it must reject.
"""
from pathlib import Path

import yaml

from subject_generator.subject_dcp_frame import LIBRARY_ROOT, PRIZES_MANIFEST
from subject_generator.subject_dcp_quality_order import QUALITY_ORDER
from subject_generator.subject_faults import stored_fault_disagreements

_SPANS: tuple[str, ...] = ("subjects", "prizes")
_STAMP_LINE: str = f"order: {QUALITY_ORDER}"


def _quality_breaches(manifest: dict) -> list[str]:
    """Every way a quality-first manifest breaks its order: a stored judgement a live recount does not give, and a
    fault-free row listed after a faulted one in either span."""
    rows: list[dict] = [row for span in _SPANS for row in manifest.get(span) or []]
    breaches: list[str] = list(stored_fault_disagreements(rows=rows))
    for span in _SPANS:
        flags: list[bool] = [bool(row.get("faults")) for row in manifest.get(span) or []]
        if flags != sorted(flags):
            first: int = flags.index(True)
            breaches.append(f"{span}: a fault-free row at {flags.index(False, first)} follows the faulted row at "
                            f"{first}")
    return breaches


def _row(stem: str, levels: list[int], faults: list[str]) -> dict:
    """A manifest row as far as the order reads it: its stem, subject line and stored faults."""
    return {"stem": stem, "subject_pitch_levels": levels, "faults": faults}


_CLEAN: dict = _row("subject_C_1_00", [0, 1, 2, 4, 3, 1, -1], [])
_NARROW: dict = _row("subject_C_2_01", [0, 1, 2, 1, 0], ["within_a_third"])


def check_a_quality_first_manifest_passes() -> None:
    assert _quality_breaches({"order": QUALITY_ORDER, "subjects": [_CLEAN, _NARROW], "prizes": [_CLEAN]}) == []


def check_a_fault_free_row_after_a_faulted_one_is_rejected() -> None:
    """MUST-REJECT: the old rung-first order listed a faulted grail above clean subjects -- in either span."""
    for span in _SPANS:
        breaches: list[str] = _quality_breaches({"order": QUALITY_ORDER, span: [_NARROW, _CLEAN]})
        assert len(breaches) == 1 and breaches[0].startswith(span), breaches


def check_a_stored_judgement_a_live_recount_does_not_give_is_rejected() -> None:
    """MUST-REJECT: a row storing no fault on a line that has one, a row storing none at all, and an id the ledger
    does not hold."""
    for row in (dict(_NARROW, faults=[]), {k: v for k, v in _NARROW.items() if k != "faults"},
                dict(_CLEAN, faults=["retired_fault"])):
        assert _quality_breaches({"order": QUALITY_ORDER, "subjects": [row]}), row


def check_every_stamped_committed_frame_holds_the_quality_first_order() -> None:
    """The committed library: every frame stamped quality_first holds both properties."""
    for manifest_path in sorted(LIBRARY_ROOT.glob(f"*/{PRIZES_MANIFEST}")):
        text: str = manifest_path.read_text(encoding="utf-8")
        if _STAMP_LINE not in text.splitlines():
            continue   # written before the order existed; its re-sweep stamps it
        manifest: dict = yaml.load(text, Loader=yaml.CSafeLoader)
        breaches: list[str] = _quality_breaches(manifest)
        assert not breaches, (manifest_path, len(breaches), breaches[:5])


def check_the_library_root_is_the_committed_store() -> None:
    """The committed check reads the real store, not an empty glob that would pass vacuously."""
    assert any(Path(LIBRARY_ROOT).glob(f"*/{PRIZES_MANIFEST}")), LIBRARY_ROOT
