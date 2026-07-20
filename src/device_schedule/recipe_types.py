"""Frozen recipe types -- the parsed shape of base_recipes.yaml (S2/S9).

The verb/device/rule bindings the executor consumes: a verb -> a realisation primitive; a
device -> a policy + harmony op + span; a rule -> a checker + a scope. Parsed and validated by
grammar_recipes.py; consumed by verb_isa / device_isa / device_rules and the plan tree.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class HarmonyOp:
    """A device's harmonic operation over its span."""
    op:       str                 # sequence | modulate | pedal | solo | cadence
    dir:      str | None = None   # sequence: down | up
    step:     str | None = None   # modulate: fifth
    degree:   int | None = None   # pedal: scale degree of the held tone
    strength: int | None = None   # cadence: target strength
    locus:    str | None = None   # cadence: home


@dataclass(frozen=True)
class Scope:
    """A rule's reach: global (every note), a phase, or a device."""
    kind: str                     # global | phase | device
    at:   str | None = None       # the phase/device name (None for global)

    def label(self) -> str:
        """The trace token, e.g. ``{global}`` or ``{phase:close}``."""
        inner: str = self.kind if self.kind == "global" else f"{self.kind}:{self.at}"
        return "{" + inner + "}"


@dataclass(frozen=True)
class VerbRecipe:
    name:    str
    realize: str                  # a verb-ISA primitive


@dataclass(frozen=True)
class DeviceRecipe:
    name:             str
    policy:           str         # spin | pedal | cadence
    harmony:          HarmonyOp
    span_bars:        int
    develop:          str = "state"                  # state | descend | ascend
    expands:          tuple[tuple[str, int], ...] = ()  # (verb, weight), sorted; sums to 100
    swap_period_bars: int | None = None
    bass_verb:        str | None = None
    # The spin TEXTURE (data-authored, A003): the device's second-voice family -- spun_dialogue
    # (free counterpoint) / spun_parallel (parallel 6ths) / spun_gesture (melody+accompaniment).
    # None -> the spin policy's default (spun_dialogue), so textural contrast is a per-device choice.
    figure_family:    str | None = None


@dataclass(frozen=True)
class RuleRecipe:
    name:    str
    enforce: str                  # a rule-ISA checker
    scope:   Scope


@dataclass(frozen=True)
class Recipes:
    """The shared verb/device/rule vocabulary (loaded once)."""
    verbs:   dict[str, VerbRecipe]
    devices: dict[str, DeviceRecipe]
    rules:   dict[str, RuleRecipe]

    def device(self, name: str) -> DeviceRecipe:
        assert name in self.devices, (
            f"device {name!r} has no recipe in base_recipes.yaml; known devices: "
            f"{sorted(self.devices)}. Add its recipe or fix the schedule that emits it."
        )
        return self.devices[name]

    def span_bars(self, name: str) -> int:
        return self.device(name).span_bars

    def verb(self, name: str) -> VerbRecipe:
        assert name in self.verbs, (
            f"verb {name!r} has no recipe in base_recipes.yaml; known verbs: "
            f"{sorted(self.verbs)}."
        )
        return self.verbs[name]
