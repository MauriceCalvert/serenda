"""Tests for the canonical cadence policy (finding #0071).

The decisions: slot assignment, slot -> (strength, type) with the seeded
variant, the tells, and the realisation menu. Plus the falsifiable part:
`load_policy`'s cross-validation must REJECT malformed policies (a placed
slot emitting a non-renderable type, a gated default realisation, a model
without a final slot, a realisation requiring an undefined tell).
"""

import copy
from pathlib import Path

import pytest
import yaml

from common.constants import (
    CADENCE_OPEN_TENSION,
    CADENCE_PEAK_TENSION,
    CADENCE_POLICY_PATH,
    CADENCE_SLOT_DOUBLE_BAR,
    CADENCE_SLOT_FINAL,
    CADENCE_SLOT_PHRASE_ANTECEDENT,
    CADENCE_SLOT_PHRASE_EXTENSION,
    CADENCE_SLOT_SECTION_END,
    CADENCE_TELL_HEMIOLA,
    CADENCE_TELL_SUSPENSION_4_3,
    CADENCE_TELL_TRILL,
    CADENCE_TEMPLATES_PATH,
)
from cadence.cadence_policy import (
    assign_slot,
    cadence_for_slot,
    cadence_tells,
    load_policy,
    realise,
    slots_for_model,
)


def _policy():
    return load_policy(CADENCE_POLICY_PATH)


# ---------------------------------------------------------------------------
# Decisions
# ---------------------------------------------------------------------------


def check_assign_slot_by_role() -> None:
    assert assign_slot(is_final=True, is_medial=False, tension=0.0) == CADENCE_SLOT_FINAL
    assert assign_slot(is_final=False, is_medial=True, tension=0.5) == CADENCE_SLOT_DOUBLE_BAR
    # Peak refuses to close; open stays open; the middle band closes.
    assert assign_slot(
        is_final=False, is_medial=False, tension=CADENCE_PEAK_TENSION,
    ) == CADENCE_SLOT_PHRASE_EXTENSION
    assert assign_slot(
        is_final=False, is_medial=False, tension=CADENCE_OPEN_TENSION - 0.01,
    ) == CADENCE_SLOT_PHRASE_ANTECEDENT
    assert assign_slot(
        is_final=False, is_medial=False, tension=0.5,
    ) == CADENCE_SLOT_SECTION_END


def check_final_is_always_pac() -> None:
    pol = _policy()
    for variant in range(6):
        for is_minor in (True, False):
            strength, ctype = cadence_for_slot(
                policy=pol, slot=CADENCE_SLOT_FINAL, variant=variant, is_minor=is_minor,
            )
            assert ctype == "PAC" and strength == 5


def check_section_end_varies_and_filters_phrygian() -> None:
    pol = _policy()
    # Major: the variant cycles authentic types, never PHRYGIAN.
    major = {
        cadence_for_slot(policy=pol, slot=CADENCE_SLOT_SECTION_END, variant=v, is_minor=False)[1]
        for v in range(6)
    }
    assert "PHRYGIAN" not in major
    assert major == {"PAC", "IAC"}
    # Minor: PHRYGIAN is reachable.
    minor = {
        cadence_for_slot(policy=pol, slot=CADENCE_SLOT_SECTION_END, variant=v, is_minor=True)[1]
        for v in range(6)
    }
    assert "PHRYGIAN" in minor


def check_phrase_extension_is_deceptive() -> None:
    pol = _policy()
    strength, ctype = cadence_for_slot(
        policy=pol, slot=CADENCE_SLOT_PHRASE_EXTENSION, variant=0, is_minor=False,
    )
    assert ctype == "DC"


def check_tells_attach_by_type_strength_metre() -> None:
    pol = _policy()
    # A strong authentic close: suspension + trill; in triple metre also hemiola.
    duple = cadence_tells(policy=pol, ctype="PAC", strength=5, is_triple=False)
    assert CADENCE_TELL_SUSPENSION_4_3 in duple and CADENCE_TELL_TRILL in duple
    assert CADENCE_TELL_HEMIOLA not in duple
    triple = cadence_tells(policy=pol, ctype="PAC", strength=5, is_triple=True)
    assert CADENCE_TELL_HEMIOLA in triple
    # A half cadence carries none (not authentic, and weak).
    assert cadence_tells(policy=pol, ctype="HC", strength=2, is_triple=True) == ()
    # A deceptive cadence is authentic-family? No -- DC is not in `authentic`,
    # so it never takes the authentic-gated tells.
    assert cadence_tells(policy=pol, ctype="DC", strength=4, is_triple=False) == ()


def check_realise_one_type_many_gestures() -> None:
    pol = _policy()
    # A strong authentic PAC with both tells can realise as the trill template;
    # with no tells it falls to the ungated default (composta).
    with_trill = realise(
        policy=pol, ctype="PAC", strength=5,
        tells=(CADENCE_TELL_SUSPENSION_4_3, CADENCE_TELL_TRILL),
        metre=(4, 4), variant=0, templates_path=CADENCE_TEMPLATES_PATH,
    )
    assert with_trill == "cadenza_trillata"
    plain = realise(
        policy=pol, ctype="PAC", strength=2, tells=(),
        metre=(4, 4), variant=0, templates_path=CADENCE_TEMPLATES_PATH,
    )
    assert plain == "cadenza_composta"
    # The same type, different variants over the available menu, spreads.
    menu = {
        realise(
            policy=pol, ctype="PAC", strength=5,
            tells=(CADENCE_TELL_SUSPENSION_4_3, CADENCE_TELL_TRILL),
            metre=(4, 4), variant=v, templates_path=CADENCE_TEMPLATES_PATH,
        )
        for v in range(6)
    }
    assert len(menu) >= 2, f"a strong PAC should realise as >1 gesture, got {menu}"


def check_slots_for_model_known() -> None:
    pol = _policy()
    for model in ("imitative", "figuration", "periodic"):
        slots = slots_for_model(pol, model)
        assert CADENCE_SLOT_FINAL in slots
    with pytest.raises(AssertionError):
        slots_for_model(pol, "no-such-model")


# ---------------------------------------------------------------------------
# Falsifiable validator: load_policy must REJECT these malformed policies.
# ---------------------------------------------------------------------------


_VALID = {
    "authentic": ["PAC", "IAC"],
    "by_position": {
        "final": {"strength": 5, "types": ["PAC"]},
        "section-end": {"strength": 4, "types": ["PAC", "IAC"]},
    },
    "slots_by_model": {"imitative": ["final", "section-end"]},
    "tells": {"suspension-4-3": {"min_strength": 3, "requires_authentic": True}},
    "realisation": {
        "PAC": [{"template": "cadenza_composta"}],
        "IAC": [{"template": "cadenza_composta"}],
    },
}


def _write(tmp_path: Path, mutate) -> Path:
    data = copy.deepcopy(_VALID)
    mutate(data)
    p = tmp_path / "policy.yaml"
    p.write_text(yaml.safe_dump(data), encoding="ascii")
    return p


def check_valid_fixture_loads(tmp_path) -> None:
    """The base fixture must LOAD -- otherwise the rejection tests below
    prove nothing (they could be failing for the wrong reason)."""
    load_policy(_write(tmp_path, lambda d: None))


def check_rejects_nonrenderable_type_in_placed_slot(tmp_path) -> None:
    def mut(d):
        d["by_position"]["section-end"]["types"] = ["PAC", "PLAGAL"]  # PLAGAL not renderable
    with pytest.raises(AssertionError):
        load_policy(_write(tmp_path, mut))


def check_rejects_gated_default_realisation(tmp_path) -> None:
    def mut(d):
        d["realisation"]["PAC"] = [{"template": "cadenza_composta", "requires_tell": "suspension-4-3"}]
    with pytest.raises(AssertionError):
        load_policy(_write(tmp_path, mut))


def check_rejects_model_without_final_slot(tmp_path) -> None:
    def mut(d):
        d["slots_by_model"]["imitative"] = ["section-end"]
    with pytest.raises(AssertionError):
        load_policy(_write(tmp_path, mut))


def check_rejects_realisation_requiring_undefined_tell(tmp_path) -> None:
    def mut(d):
        d["realisation"]["PAC"] = [
            {"template": "cadenza_doppia", "requires_tell": "no-such-tell"},
            {"template": "cadenza_composta"},
        ]
    with pytest.raises(AssertionError):
        load_policy(_write(tmp_path, mut))
