"""The frozen 14-verb contract + the realisation-body registry (doc SS1, build step 6).

Each verb is frozen by (a) its Sigma partial transition (sigma_transition_table --
the type contract, done in step 3) and (b) here: its partition and the target
forms it is load-bearing for (so "every verb earns its place" is a checkable
property, doc SS9 step 6). The note-making BODY is registered separately, filled
incrementally in step 9; ``body_for`` refuses an unimplemented verb at source
(L021, never a silent fallback).
"""
from dataclasses import dataclass

from baroque_grammar.verb_name import Verb

_MATERIAL, _FRAME, _SURFACE, _CADENCE = "material", "frame", "surface", "cadence"


@dataclass(frozen=True)
class VerbSpec:
    verb: Verb
    partition: str
    load_bearing_forms: tuple[str, ...]


VERB_SPECS: dict[Verb, VerbSpec] = {
    Verb.STATE: VerbSpec(verb=Verb.STATE, partition=_MATERIAL, load_bearing_forms=(
        "ThroughComposed", "SimpleFugue", "Chaconne", "RitornelloConcerto")),
    Verb.RESTATE: VerbSpec(verb=Verb.RESTATE, partition=_MATERIAL, load_bearing_forms=(
        "RoundedBinary", "RitornelloConcerto", "RondeauForm", "TwoRepriseBinary")),
    Verb.ANSWER: VerbSpec(verb=Verb.ANSWER, partition=_MATERIAL, load_bearing_forms=(
        "SimpleFugue", "CounterFugue", "GigueFrench")),
    Verb.COMBINE: VerbSpec(verb=Verb.COMBINE, partition=_MATERIAL, load_bearing_forms=(
        "SimpleFugue", "DoubleFugue")),
    Verb.SPIN: VerbSpec(verb=Verb.SPIN, partition=_MATERIAL, load_bearing_forms=(
        "ThroughComposed", "RoundedBinary", "RitornelloConcerto", "SimpleFugue")),
    Verb.GROUND: VerbSpec(verb=Verb.GROUND, partition=_MATERIAL, load_bearing_forms=(
        "Chaconne", "Passacaglia")),
    Verb.TRANSIT: VerbSpec(verb=Verb.TRANSIT, partition=_FRAME, load_bearing_forms=(
        "RoundedBinary", "RitornelloConcerto")),
    Verb.GATHER: VerbSpec(verb=Verb.GATHER, partition=_FRAME, load_bearing_forms=(
        "ThroughComposed", "SimpleFugue", "Chaconne")),
    Verb.CLOSE: VerbSpec(verb=Verb.CLOSE, partition=_CADENCE, load_bearing_forms=(
        "ThroughComposed", "SimpleFugue", "RondeauForm", "Chaconne")),
    Verb.INTENSIFY: VerbSpec(verb=Verb.INTENSIFY, partition=_SURFACE, load_bearing_forms=(
        "ThroughComposed", "SectionalToccata", "SimpleFugue")),
    Verb.SWAP: VerbSpec(verb=Verb.SWAP, partition=_SURFACE, load_bearing_forms=(
        "ThroughComposed", "RoundedBinary", "DurezzeELigature")),
    Verb.CONTRAST: VerbSpec(verb=Verb.CONTRAST, partition=_SURFACE, load_bearing_forms=(
        "SectionalToccata", "RitornelloConcerto", "RondeauForm", "SonataDaChiesa")),
    Verb.BREATHE: VerbSpec(verb=Verb.BREATHE, partition=_SURFACE, load_bearing_forms=(
        "SectionalToccata", "FastSlowBipartite")),
    Verb.LIQUIDATE: VerbSpec(verb=Verb.LIQUIDATE, partition=_SURFACE, load_bearing_forms=(
        "ThroughComposed", "SectionalToccata")),
}

_BODIES: dict = {}


def spec_for(*, verb: Verb) -> VerbSpec:
    spec = VERB_SPECS.get(verb)
    assert spec is not None, f"no VerbSpec for {verb}; the alphabet is closed at 14"
    return spec


def register_body(*, verb: Verb, body: object) -> None:
    """Register a verb's realisation body (step 9); double registration is an error."""
    assert verb not in _BODIES, f"verb {verb} already has a registered body"
    _BODIES[verb] = body


def body_for(*, verb: Verb) -> object:
    """The verb's realisation body, or a located error naming the fix (implement it)."""
    body = _BODIES.get(verb)
    assert body is not None, (
        f"verb {verb} has no realisation body yet -- implement and register_body it "
        f"(build step 9); the engine never fabricates a fallback body")
    return body


def has_body(*, verb: Verb) -> bool:
    return verb in _BODIES
