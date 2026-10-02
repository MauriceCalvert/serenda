"""The N-voice selection data, loaded once, and the arithmetic every S0 tool shares.

Every S0 tool imports this (through `nvoice_corpus`), so two tables about one population can never
come from two spellings of "which movements" or "what is a runner" (A007). WHICH and BY WHAT CRITERIA
are `data/selection/`; the names here BIND that load, and none of them is a literal.

What stays a literal is arithmetic: a pitch class is twelve semitones in every possible corpus, a
whole note is four quarters, and a float tolerance is an implementation fact, not a measurement.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Mapping, Sequence

from analysis.io.paths import mined_dir

import nvoice_population_load as pl
import nvoice_selection_load as sl
from nvoice_movement_key import MovementKey
from nvoice_population import Population


# --- the selection data ---------------------------------------------------------------------------
# WHICH movements and BY WHAT CRITERIA are `data/selection/`, loaded once here because every S0 tool
# imports this module (A007: two tables about one population never come from two spellings). The
# names below BIND those values; none of them is a literal. Adding a population, a selection or a
# voice count is an edit to the YAML, not to this file.
CRITERIA, POPULATION_DATA = pl.load_selection_data()

FAMILY_STREAMS = sl.FAMILY_STREAMS

FAMILY_LINES = sl.FAMILY_LINES

FAMILY_ACTUATORS = sl.FAMILY_ACTUATORS

POPULATIONS: tuple[Population, ...] = tuple(POPULATION_DATA.populations.values())

DUPLICATE_SOURCES: Mapping[MovementKey, str] = POPULATION_DATA.duplicates()

SELECTIONS = tuple(CRITERIA.selections)

ROLES = CRITERIA.roles

STREAMS = CRITERIA.families[FAMILY_STREAMS]

LINES = CRITERIA.families[FAMILY_LINES]

ACTUATORS = CRITERIA.families[FAMILY_ACTUATORS]

# --- arithmetic and vocabulary that stay CODE -------------------------------------------------------
# The line is: a measured or ruled value is data; an arithmetic identity, a float tolerance and a token
# the readers switch on are code. A pitch class is twelve semitones in every possible corpus.
EPS = 1e-6

ONSET_DECIMALS = 6            # the probes group onsets at 1e-6 of a whole note

QUARTERS_PER_WHOLE = 4        # ticks per whole note = ppq * this

# --- pitch and metre arithmetic (A007: stated ONCE for every S0 tool, and they all import this module) ------------
PITCH_CLASSES = 12             # the chromatic modulus: every pitch comparison in S0 is taken mod this

OCTAVE = PITCH_CLASSES         # the same number read as an INTERVAL -- an octave IS those twelve semitones

COMPOUND_BEAT_UNITS = 3        # a compound beat is a DOTTED note: three of the metre denominator's units.

# (The ruled R8 hand span the S0 tools shared lived here as R8_HAND_SPAN until S2.2 gave it its production home,
# common.constants_texture.R8_HAND_SPAN -- since KB3.0 keyboard_3.yaml's keyboard hand_span, read by
# playability.playability_body_reach.ruled_hand_span -- which the tools hand to body_reach since
# the parts core's K8.)

# --- staging ---------------------------------------------------------------------------------------
# The Q4 waiver stamped into every 3-voice artefact that falls under HULL_MIN_POPULATION. It was
# spelled two DIFFERENT ways, in the texture mine and in the frame mine, and both are stamped as the
# waiver the frame's loader looks for (`common.artefact_gates.assert_population_floor`, read through
# `planner.register_frame_load` since S2.2 retired the S0 reader) -- so two artefacts disagreed about the name
# of the ruling that justifies them. One spelling, here, beside the population it is about (A007).
FLOOR_EXCEPTION_3V = "operator-ruling-2026-09-17-Q4-figural-3v-preludes-are-the-13-without-846"
NVOICE_SLICE = "nvoice"

PROVENANCE_FILE = "provenance.json"

CAVEAT_0471 = ("#0471: canonical source MIDI stores a unison once, so a pitch two voices share can be "
               "missing from one of them; quote-class and checker-calibration results inherit this")

def population(name: str) -> Population:
    """A pinned population BY NAME, out of `data/selection/populations.yaml`."""
    return POPULATION_DATA.population(name)

def movement_set(name: str) -> tuple[MovementKey, ...]:
    """A named movement set's members, out of `data/selection/populations.yaml`."""
    assert name in POPULATION_DATA.movement_sets, (
        f"no movement set {name!r}; declared {sorted(POPULATION_DATA.movement_sets)}")
    return POPULATION_DATA.movement_sets[name].members

def numbers_of(name: str) -> frozenset[str]:
    """A named number set's catalogue numbers -- stated in the file, or read off a committed slice's
    own query, so the set follows that slice rather than restating it."""
    assert name in POPULATION_DATA.number_sets, (
        f"no number set {name!r}; declared {sorted(POPULATION_DATA.number_sets)}")
    declared = POPULATION_DATA.number_sets[name]
    return (frozenset(declared.numbers) if declared.numbers
            else _staged_numbers(declared.staged_slice, declared.staged_field))

def subset(pop: Population, members: Sequence[MovementKey], *, name: str, design_bars: int | None,
           cite: str) -> Population:
    """An ad-hoc sub-population of `pop` for one table: same family, selection and gates, fewer members.

    Every key must be a member, so a typo is refused rather than silently selecting nothing. A subset
    is NOT a pinned population -- it carries no derivation of its own and the re-derivation never sees
    it; a set worth re-deriving belongs in `populations.yaml`.
    """
    stray = [k.label for k in members if k not in pop.members]
    assert not stray, f"subset({pop.name}) as {name!r}: {stray} are not members, so keeping them would be silent"
    return Population(name=name, voice_counts=pop.voice_counts, family=pop.family, selection=pop.selection,
                      bar_measure=pop.bar_measure, design_bars=design_bars, cite=cite, derive=pop.derive,
                      gate_overrides=pop.gate_overrides, members=tuple(members),
                      also_report_under="", also_report_reading="")

def without(pop: Population, drop: Sequence[MovementKey], *, name: str, design_bars: int | None,
            cite: str) -> Population:
    """`pop` minus `drop`; every dropped key must be a member (a typo is not a no-op)."""
    stray = [k.label for k in drop if k not in pop.members]
    assert not stray, f"without({pop.name}): {stray} are not members, so dropping them would be silent"
    return subset(pop, [k for k in pop.members if k not in drop], name=name, design_bars=design_bars, cite=cite)

def overlap_max_of(pop: Population) -> float:
    """The gate overlap ceiling this population is judged at: its own override, else the family's."""
    return float(pop.gate_overrides.get("overlap_max", STREAMS.gate("overlap_max")))

def _staged_numbers(slice_name: str, field: str) -> frozenset[str]:
    """A staged slice's catalogue query field (generation-independent), e.g. motion_preludes' numbers."""
    path = Path(mined_dir(slice_name)) / PROVENANCE_FILE
    values = json.loads(path.read_text(encoding="utf-8"))["slice"][field]
    assert isinstance(values, list) and values, f"{path}: slice.{field} must be a non-empty list"
    return frozenset(str(n) for n in values)

def _staged_keys(slice_name: str) -> frozenset[MovementKey]:
    """The catalogue identity of a staged slice's members, read from its own args.json feats (never its ids)."""
    path = Path(mined_dir(slice_name)) / "args.json"
    feats = json.loads(path.read_text(encoding="utf-8"))["feats"]
    return frozenset(MovementKey(str(f["cat"]), str(f["num"]), int(f["ord"])) for f in feats)
