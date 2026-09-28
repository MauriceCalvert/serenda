"""Auto-propose a part map entry for one movement: the draft a reviewer checks, never the census's input.

In order (`docs/Tier4_Specs/nvoice_parts_census.md` S1): an actuator with no notes is `empty`; one with fewer
than `stray_notes_below` notes is `stray`; where the formation has a continuo keyboard, an actuator whose
onsets are chords of `realisation_chord_size`+ notes at >= `realisation_chord_share` is the
`realisation` (a violin's double stops never reach it: they are two notes); doubling groups collapse to
their representative (`nvoice_part_facts`); the surviving lines are then bound to the formation's parts
-- `lowest` parts first by median pitch, then `order` parts in source order. Survivors the formation
does not declare are `unresolved` and refuse the movement until a reviewer maps them; fewer survivors
than the scoring's parts refuse it as `reduced`.

Near misses are FLAGGED, not decided: a doubling or a realisation within `near_miss_margin` of its
threshold, a bound part sparser than `sparse_part_share` of the fullest (an auxiliary line bound in a
principal's place: BWV 1015.4's 34-note actuator 2 took `rh` by source order), and two surviving actuators whose source program names a keyboard (a HINT from the source
file, never a selection: those names are wrong for BWV 1014-1019's violin).
"""
from __future__ import annotations

import statistics
from typing import Mapping, Sequence

from nvoice_formation import BIND_LOWEST, BIND_ORDER, BODY_OWN, CensusParams, FormationClass, FormationMember
from nvoice_part_facts import ActuatorFacts, doubling_evidence, facts_of, groups_of, representative
from nvoice_part_map import (KIND_DOUBLING, KIND_EMPTY, KIND_REALISATION, KIND_STRAY, KIND_UNRESOLVED, REVIEW_AUTO,
                             DroppedActuator, MappedPart, PartMapEntry)
from nvoice_parts_address import PartsAddress
from nvoice_settings import QUARTERS_PER_WHOLE
from nvoice_stream_read import TickNote


def _screen(actuators: Sequence[tuple[int, Sequence[TickNote]]], cls: FormationClass, p: CensusParams,
            dropped: list[DroppedActuator], flags: list[str]) -> dict[int, ActuatorFacts]:
    live: dict[int, ActuatorFacts] = {}
    for o, rows in actuators:
        if len(rows) < max(1, p.stray_notes_below):
            dropped.append(DroppedActuator(o, KIND_EMPTY if not rows else KIND_STRAY, "", f"{len(rows)} notes"))
            continue
        f = facts_of(o, rows)
        share = f.chord_share(p.realisation_chord_size)
        if cls.continuo_keyboard and share >= p.realisation_chord_share:
            dropped.append(DroppedActuator(o, KIND_REALISATION, "", f"{share:.2f} of onsets are {p.realisation_chord_size}+ note chords"))
            continue
        if cls.continuo_keyboard and share >= p.realisation_chord_share - p.near_miss_margin:
            flags.append(f"actuator {o}: chord share {share:.2f} is just under the realisation threshold")
        live[o] = f
    return live


def _doublings(live: Mapping[int, ActuatorFacts], ppq: int, p: CensusParams,
               flags: list[str]) -> tuple[list[int], dict[int, tuple[int, str]]]:
    """(surviving lines, dropped ordinal -> (its representative, evidence)).

    Doubling edges group actuators; each group's representative is chosen, and a member is dropped only when
    it and the representative double one another DIRECTLY (either way). A member joined to the group only
    through a third actuator is a line of its own and stays (BWV 1066.6: violin 1 doubles each oboe in turn,
    which must not make oboe 2 a copy of oboe 1)."""
    if not live:
        return [], {}
    tolerance = round(p.coincidence_tolerance * QUARTERS_PER_WHOLE * ppq)
    edges: dict[tuple[int, int], str] = {}
    for a in live:
        for b in (x for x in live if x != a):
            onset, pc = doubling_evidence(live[a], live[b], tolerance)
            if onset >= p.doubling_onset_share and pc >= p.doubling_pc_share:
                edges[(a, b)] = f"{onset:.2f} of onsets with actuator {b}, pitch class {pc:.2f}"
            elif onset >= p.doubling_onset_share - p.near_miss_margin and pc >= p.doubling_pc_share - p.near_miss_margin:
                flags.append(f"actuator {a} nearly doubles {b}: onsets {onset:.2f}, pitch class {pc:.2f}")
    groups = groups_of(list(edges), sorted(live))
    singles = [live[g[0]].median for g in groups if len(g) == 1] or [f.median for f in live.values()]
    reference = statistics.median(singles)
    lines, doubled = [], {}
    for g in groups:
        rep = representative([live[o] for o in g], reference).ordinal
        lines.append(rep)
        for o in (x for x in g if x != rep):
            direct = edges.get((o, rep)) or (f"actuator {rep} doubles it: " + edges[(rep, o)] if (rep, o) in edges else "")
            if direct:
                doubled[o] = (rep, direct)
                continue
            lines.append(o)
            flags.append(f"actuator {o} joins actuator {rep}'s doubling group only through another actuator: kept as a line")
    return sorted(lines), doubled


def _bind(cls: FormationClass, member: FormationMember, reps: list[int],
          live: Mapping[int, ActuatorFacts]) -> tuple[list[MappedPart], list[int]]:
    """(the bound parts, survivors the formation does not declare)."""
    if cls.bind_all:
        return [MappedPart(f"part_{o}", o, f"part_{o}" if cls.bind_all == BODY_OWN else cls.bind_all, "",
                           member.instruments.get(f"part_{o}", ""), False) for o in reps], []
    template, free, chosen = cls.template(member), list(reps), {}
    for t in (t for t in template if t.bind == BIND_LOWEST):
        chosen[t.name] = min(free, key=lambda o: (live[o].median, o))
        free.remove(chosen[t.name])
    for t in (t for t in template if t.bind == BIND_ORDER):
        chosen[t.name] = free.pop(0)
    return [MappedPart(t.name, chosen[t.name], t.body_label(), t.division, member.instruments.get(t.name, ""), False)
            for t in template], free


def propose(address: PartsAddress, cls: FormationClass, member: FormationMember,
            actuators: Sequence[tuple[int, Sequence[TickNote]]], programs: Mapping[int, str], ppq: int,
            p: CensusParams, keyboard_hints: Sequence[str]) -> PartMapEntry:
    dropped: list[DroppedActuator] = []
    flags: list[str] = []
    live = _screen(actuators, cls, p, dropped, flags)
    reps, doubled = _doublings(live, ppq, p, flags)
    scored = member.scored_parts or len(cls.template(member))
    if len(reps) < max(2, scored):
        dropped += [DroppedActuator(o, KIND_UNRESOLVED, "", "a surviving line of a reduced source") for o in reps]
        dropped += [DroppedActuator(o, KIND_DOUBLING, f"actuator {r}", e) for o, (r, e) in doubled.items()]
        needed = f"{scored} scored parts" if scored else "the two a texture needs (the class scores no fixed count)"
        refused = f"reduced: {len(reps)} lines survive for {needed}"
        return PartMapEntry(address, cls.name, REVIEW_AUTO, (), tuple(sorted(dropped, key=lambda d: d.actuator)),
                            refused, tuple(flags), member.note)
    parts, extra = _bind(cls, member, reps, live)
    name_of = {mp.actuator: mp.name for mp in parts}
    dropped += [DroppedActuator(o, KIND_DOUBLING, name_of.get(r, f"actuator {r}"), e) for o, (r, e) in doubled.items()]
    dropped += [DroppedActuator(o, KIND_UNRESOLVED, "", "a line the formation does not declare") for o in extra]
    fullest = max(len(live[mp.actuator].onsets) for mp in parts)
    flags += [f"part {mp.name} (actuator {mp.actuator}) has {len(live[mp.actuator].onsets)} onsets against the "
              f"fullest part's {fullest}: an auxiliary line bound in a principal's place?"
              for mp in parts if not cls.bind_all and len(live[mp.actuator].onsets) < p.sparse_part_share * fullest]
    keyboardish = [o for o in reps if any(h in programs.get(o, "").lower() for h in keyboard_hints)]
    if len(keyboardish) >= 2 and len({mp.body for mp in parts if mp.actuator in keyboardish}) > 1:
        flags.append(f"actuators {keyboardish} carry keyboard program names on different bodies: one player's hands?")
    refused = f"unresolved: actuators {extra} are lines the formation does not declare" if extra else ""
    return PartMapEntry(address, cls.name, REVIEW_AUTO, tuple(parts), tuple(sorted(dropped, key=lambda d: d.actuator)),
                        refused, tuple(flags), member.note)
