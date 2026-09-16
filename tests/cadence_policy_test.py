"""Tests for the canonical cadence policy (finding #0071).

The decisions: slot assignment, slot -> (strength, type) with the seeded
variant, the tells, and the realisation menu. Plus the falsifiable part:
`load_policy`'s cross-validation must REJECT malformed policies (a slot
emitting a non-renderable type, a gated default realisation, a policy
without a final slot, a realisation requiring an undefined tell, and the
retired `slots_by_model` table, #0375).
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
    CADENCE_SLOT_SPAN_END,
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
    ) == CADENCE_SLOT_SPAN_END


def check_final_is_always_pac() -> None:
    pol = _policy()
    for variant in range(6):
        for is_minor in (True, False):
            strength, ctype = cadence_for_slot(
                policy=pol, slot=CADENCE_SLOT_FINAL, variant=variant, is_minor=is_minor,
            )
            assert ctype == "PAC" and strength == 5


def check_span_end_varies_and_filters_phrygian() -> None:
    pol = _policy()
    # Major: the variant cycles authentic types, never PHRYGIAN.
    major = {
        cadence_for_slot(policy=pol, slot=CADENCE_SLOT_SPAN_END, variant=v, is_minor=False)[1]
        for v in range(6)
    }
    assert "PHRYGIAN" not in major
    assert major == {"PAC", "IAC"}
    # Minor: PHRYGIAN is reachable.
    minor = {
        cadence_for_slot(policy=pol, slot=CADENCE_SLOT_SPAN_END, variant=v, is_minor=True)[1]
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
    # Decoration tapers (P1.1): an interior strong authentic close (strength 4)
    # keeps the 4-3 suspension but NOT the trill or hemiola -- those are
    # final-only (strength 5).
    interior = cadence_tells(policy=pol, ctype="PAC", strength=4, is_triple=True)
    assert CADENCE_TELL_SUSPENSION_4_3 in interior
    assert CADENCE_TELL_TRILL not in interior
    assert CADENCE_TELL_HEMIOLA not in interior
    # A half cadence carries none (not authentic, and weak).
    assert cadence_tells(policy=pol, ctype="HC", strength=2, is_triple=True) == ()
    # A deceptive cadence is authentic-family? No -- DC is not in `authentic`,
    # so it never takes the authentic-gated tells.
    assert cadence_tells(policy=pol, ctype="DC", strength=4, is_triple=False) == ()


def check_realise_one_type_many_gestures() -> None:
    pol = _policy()
    # The FINAL close draws its own grounded gesture, to the exclusion of the
    # interior menu (P1.2). Variant 0 picks the first final candidate.
    final = realise(
        policy=pol, ctype="PAC", strength=5,
        tells=(CADENCE_TELL_SUSPENSION_4_3, CADENCE_TELL_TRILL),
        metre=(4, 4), variant=0, templates_path=CADENCE_TEMPLATES_PATH,
        is_final=True, is_minor=False,
    )
    assert final == "cadenza_finale"
    # An interior authentic close never draws the final-only gesture; with no
    # tells it falls to the ungated default (composta).
    plain = realise(
        policy=pol, ctype="PAC", strength=2, tells=(),
        metre=(4, 4), variant=0, templates_path=CADENCE_TEMPLATES_PATH,
        is_final=False, is_minor=False,
    )
    assert plain == "cadenza_composta"
    # The same interior type, different variants over the menu, spreads across
    # >1 gesture and never includes a final-only template.
    menu = {
        realise(
            policy=pol, ctype="PAC", strength=4,
            tells=(CADENCE_TELL_SUSPENSION_4_3,),
            metre=(4, 4), variant=v, templates_path=CADENCE_TEMPLATES_PATH,
            is_final=False, is_minor=False,
        )
        for v in range(6)
    }
    assert len(menu) >= 2, f"a strong interior PAC should realise as >1 gesture, got {menu}"
    assert not (menu & {"cadenza_finale", "cadenza_piana", "cadenza_grande"}), (
        "interior must not draw a final-only gesture"
    )


def check_final_varies_across_seeds_and_gates_minor() -> None:
    """P2.1 + P3: the FINAL has THREE grounded downbeat closes, so in MAJOR the
    seeded variant spreads the close across all three (cross-seed variety) -- but
    the plain descent (cadenza_piana) and the grand descent (cadenza_grande) are
    MAJOR-ONLY, so a MINOR final keeps the turn close (cadenza_finale) which voices
    the cantizans leading tone (#0045)."""
    pol = _policy()

    def _finals(is_minor: bool, metre: tuple[int, int]) -> set[str]:
        return {
            realise(
                policy=pol, ctype="PAC", strength=5,
                tells=(CADENCE_TELL_SUSPENSION_4_3, CADENCE_TELL_TRILL),
                metre=metre, variant=v, templates_path=CADENCE_TEMPLATES_PATH,
                is_final=True, is_minor=is_minor,
            )
            for v in range(9)
        }

    for metre in ((4, 4), (3, 4)):
        major = _finals(is_minor=False, metre=metre)
        assert major == {"cadenza_finale", "cadenza_piana", "cadenza_grande"}, (
            f"major final {metre} should vary across all three closes, got {major}"
        )
        minor = _finals(is_minor=True, metre=metre)
        assert minor == {"cadenza_finale"}, (
            f"minor final {metre} must keep the turn close only, got {minor}"
        )


def check_requires_major_gate_is_falsifiable(tmp_path) -> None:
    """Falsifiability for the P2.1 major gate: a policy whose descent finale
    is NOT marked requires_major DOES surface it in a minor final -- so the real
    policy's requires_major is exactly what keeps the hollow-dominant descent out
    of minor (#0045)."""
    def mut(d):
        d["realisation"]["PAC"] = [
            {"template": "cadenza_finale", "requires_final": True, "min_strength": 5},
            # cadenza_piana WITHOUT requires_major -- the mutation under test.
            {"template": "cadenza_piana", "requires_final": True, "min_strength": 5},
            {"template": "cadenza_composta"},
        ]
    pol = load_policy(_write(tmp_path, mut))
    leaked = {
        realise(
            policy=pol, ctype="PAC", strength=5,
            tells=(CADENCE_TELL_SUSPENSION_4_3, CADENCE_TELL_TRILL),
            metre=(4, 4), variant=v, templates_path=CADENCE_TEMPLATES_PATH,
            is_final=True, is_minor=True,
        )
        for v in range(6)
    }
    assert "cadenza_piana" in leaked, (
        "without requires_major the descent finale leaks into a minor final; "
        "the real policy's requires_major is what gates it"
    )


# ---------------------------------------------------------------------------
# Falsifiable validator: load_policy must REJECT these malformed policies.
# ---------------------------------------------------------------------------


_VALID = {
    "authentic": ["PAC", "IAC"],
    "by_position": {
        "final": {"strength": 5, "types": ["PAC"]},
        "span-end": {"strength": 4, "types": ["PAC", "IAC"]},
    },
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


def check_rejects_nonrenderable_type_in_a_slot(tmp_path) -> None:
    def mut(d):
        d["by_position"]["span-end"]["types"] = ["PAC", "PLAGAL"]  # PLAGAL not renderable
    with pytest.raises(AssertionError):
        load_policy(_write(tmp_path, mut))


def check_rejects_gated_default_realisation(tmp_path) -> None:
    def mut(d):
        d["realisation"]["PAC"] = [{"template": "cadenza_composta", "requires_tell": "suspension-4-3"}]
    with pytest.raises(AssertionError):
        load_policy(_write(tmp_path, mut))


def check_rejects_policy_without_final_slot(tmp_path) -> None:
    """Every piece closes on the final slot, so a policy that cannot place it is refused at load --
    the invariant the retired slots_by_model parser carried, kept on by_position (#0375)."""
    def mut(d):
        del d["by_position"][CADENCE_SLOT_FINAL]
    with pytest.raises(AssertionError, match="must define the 'final' slot"):
        load_policy(_write(tmp_path, mut))


def check_rejects_the_retired_slots_by_model_table(tmp_path) -> None:
    """REJECT (#0375): the retired placement table is refused by name, never silently ignored."""
    def mut(d):
        d["slots_by_model"] = {"imitative": ["final", "span-end"]}
    with pytest.raises(AssertionError, match="`slots_by_model` was RETIRED"):
        load_policy(_write(tmp_path, mut))


def check_rejects_realisation_requiring_undefined_tell(tmp_path) -> None:
    def mut(d):
        d["realisation"]["PAC"] = [
            {"template": "cadenza_doppia", "requires_tell": "no-such-tell"},
            {"template": "cadenza_composta"},
        ]
    with pytest.raises(AssertionError):
        load_policy(_write(tmp_path, mut))


def check_rejects_requires_final_default(tmp_path) -> None:
    """The ungated default (the last candidate, the non-final fallback) must not
    be final-only, or an interior cadence would have no realisation (P1.2)."""
    def mut(d):
        d["realisation"]["PAC"] = [
            {"template": "cadenza_composta", "requires_final": True},
        ]
    with pytest.raises(AssertionError):
        load_policy(_write(tmp_path, mut))


def check_rejects_requires_major_default(tmp_path) -> None:
    """The ungated default (the last candidate) must be reachable in EITHER mode,
    so it cannot be major-only -- else a minor cadence of that type would have no
    realisation (P2.1)."""
    def mut(d):
        d["realisation"]["PAC"] = [
            {"template": "cadenza_composta", "requires_major": True},
        ]
    with pytest.raises(AssertionError):
        load_policy(_write(tmp_path, mut))


def check_tell_taper_is_falsifiable(tmp_path) -> None:
    """Falsifiability for the P1.1 taper: a policy that sets cadential-trill to
    min_strength 4 DOES emit the trill at an interior strength-4 close -- so the
    real policy's min_strength 5 is exactly what reserves the trill for the
    final (strength 5)."""
    def mut(d):
        d["tells"] = {
            "suspension-4-3": {"min_strength": 3, "requires_authentic": True},
            "cadential-trill": {"min_strength": 4, "requires_authentic": True},
        }
    pol = load_policy(_write(tmp_path, mut))
    tells4 = cadence_tells(policy=pol, ctype="PAC", strength=4, is_triple=False)
    assert "cadential-trill" in tells4, (
        "with trill at min_strength 4 the interior close IS trilled; the real "
        "policy reserves it for the final via min_strength 5"
    )
