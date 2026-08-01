"""E17's pure half: what ONE file becomes, decided before anything is written.

`plan_file` takes a parsed source and the facts around it and returns either a FilePlan
-- the file, its movements, their actuators and their notes -- or a FileReject naming
the rule that refused it. Nothing here touches the database, which is the whole point:
the merged pass has no intermediate state to inspect between load and segment, so the
judgement has to be testable without one (A008).

Three things this pass decides, each with no second chance (E17):

  * the file's WORK. A file holds movements of exactly one work (E4) -- a loader POLICY,
    not an observation. An anthology is refused with its span named. The two here are
    the WTC Book 1 and the 3-part Sinfonias, and refusing them costs nothing: all 24 WTC
    works and all 15 sinfonias are already encoded individually.
  * its MOVEMENTS and their ordinals -- the position in the WORK (E2). An unsegmented
    file is NOT a reject: once a movement belongs to its file, a file that could not be
    split is a file with ONE movement (E10), and 239 files with 982,861 notes rejoin the
    corpus at no cost.
  * its ACTUATORS, by eliding (track, channel) (E5/E6) -- see plan_actuators.
"""
from __future__ import annotations

from dataclasses import dataclass

from corpus.tools.canonical.canonical_constants import (FILE_MULTI_WORK,
                                                        FILE_UNIDENTIFIED,
                                                        FILE_UNPOSITIONED,
                                                        UNATTESTED_ORDINAL)
from corpus.tools.canonical.catalogue_parse import CatalogueMovement
from corpus.tools.canonical.instrument_map import InstrumentMap
from corpus.tools.canonical.midi_load.load_rows import SourceParse
from corpus.tools.canonical.plan_actuators import ActuatorPlan, plan_actuators
from corpus.tools.canonical.plan_key import KeyPlan, plan_key
from corpus.tools.canonical.plan_metre import MetrePlan, catalogue_metre, plan_metre
from corpus.tools.canonical.plan_titles import (plan_title, ordinal_disagreement,
                                                read_track_name)
from corpus.tools.canonical.segment_plan import MarkerRow, plan_marker_windows, usable_markers
from corpus.tools.canonical.source_names import MovementRules, SourceName

_TRACK_ZERO = 0
# The ordinal authority that ATTESTS nothing -- see `canonical_constants`, which now owns
# it because SELECTION reads it too (finding 0239). A `single` ordinal MAY NOT reach the
# catalogue: joining on it would title a whole English Suite "Prelude" because the guess
# happened to land on 1, which is finding 0217's disease with a different vector. The
# catalogue is consulted only for a movement whose position some source actually states.
_UNATTESTED = UNATTESTED_ORDINAL


@dataclass(frozen=True)
class MovementPlan:
    ordinal: int
    ordinal_authority: str
    title: str
    title_authority: str
    genre: str
    metre: MetrePlan
    key: KeyPlan
    actuators: tuple[ActuatorPlan, ...]
    disagreement: str          # '' when the track name does not contradict the ordinal


@dataclass(frozen=True)
class FilePlan:
    path: str
    work_id: int
    source: str                # the collection family: 'bwv' | 'named'
    movements: tuple[MovementPlan, ...]


@dataclass(frozen=True)
class FileReject:
    path: str
    kind: str
    detail: str


def _flat(parse: SourceParse, field: str) -> tuple:
    return tuple(row for chunk in parse.chunks for row in getattr(chunk, field))


def _windows(*, parse: SourceParse, name: SourceName, rules: MovementRules,
             claim_ordinal: int | None,
             shift: int) -> tuple[tuple[int, int, int, str, str], ...]:
    """(ordinal, tick_lo, tick_hi, ordinal_authority, marker_title) per movement."""
    max_tick = max((c.end_tick for c in parse.chunks), default=0)
    if name.ordinal is not None:
        return ((name.ordinal + shift, 0, max_tick + 1, "filename", ""),)
    markers = usable_markers(tuple(
        MarkerRow(at_tick=e.at_tick, text=e.text or "")
        for e in _flat(parse, "events") if e.kind in rules.label_kinds), rules=rules)
    split = plan_marker_windows(name=name, markers=markers, max_tick=max_tick,
                                confidence=rules.confidence["midi_marker"],
                                expected=None, cap=rules.max_label_windows)
    if split.claims:
        return tuple((c.ordinal, c.tick_lo, c.tick_hi, "midi_marker", c.title)
                     for c in split.claims)
    if claim_ordinal is not None:
        return ((claim_ordinal, 0, max_tick + 1, "track_name", ""),)
    return ((1, 0, max_tick + 1, "single", ""),)


def _catalogue_key(*, record: CatalogueMovement | None, work_key: str | None,
                   divided: bool, sole_movement: bool) -> str | None:
    """The catalogue's key for THIS movement, or None where it states none (#0241).

    A movement record's own key is the direct answer. Failing that, the WORK's key is
    this movement's key only where the work IS this movement: the catalogue divides the
    work into no movements AND this file plans exactly one. Both halves are load-bearing
    -- handing a work key to every movement of a divided work would give a cantata's
    inner aria the opening chorus's key, and a wrong key is worse than the `none` that is
    always available.
    """
    if record is not None and record.movement_key:
        return record.movement_key
    if divided or not sole_movement:
        return None
    return work_key


def plan_file(*, parse: SourceParse, name: SourceName, work_id: int | None,
              catalog_number: str, rules: MovementRules, instruments: InstrumentMap,
              catalogue_movements: dict[int, CatalogueMovement],
              source_family: str, work_key: str | None = None,
              ordinal_shift: int = 0) -> FilePlan | FileReject:
    if name.span:
        return FileReject(path=parse.path, kind=FILE_MULTI_WORK, detail=(
            f"the filename spans several works ({name.span}); a file holds movements of "
            f"exactly one work (E4), so name the constituent works' own files instead"))
    if work_id is None:
        return FileReject(path=parse.path, kind=FILE_UNIDENTIFIED,
                          detail="no catalogue work matches the filename")
    if name.sub_position:
        return FileReject(path=parse.path, kind=FILE_UNPOSITIONED, detail=(
            f"the filename states position {name.sub_position!r}, a SUB-movement letter "
            f"(POP D3). tMovement.ordinal is the movement's position in the work and is "
            f"an integer, so this file's position cannot be recorded without inventing "
            f"one -- and an invented ordinal would join it to another movement's "
            f"catalogue title"))
    track_zero = next((c.name for c in parse.chunks if c.number == _TRACK_ZERO), "")
    claim = read_track_name(track_zero)
    matches = claim.number is not None and claim.number.lower() == catalog_number.lower()
    windows = _windows(parse=parse, name=name, rules=rules,
                       claim_ordinal=claim.ordinal if matches else None,
                       shift=ordinal_shift)
    notes, events = _flat(parse, "notes"), _flat(parse, "events")
    time_sigs, key_sigs = _flat(parse, "time_sigs"), _flat(parse, "key_sigs")
    # The windows that actually SOUND, decided before the loop because `_catalogue_key`
    # needs to know whether this file is one movement, and a window holding no notes is
    # not one (E10).
    sounding = tuple((w, tuple(n for n in notes if w[1] <= n.onset_tick < w[2]))
                     for w in windows)
    sounding = tuple((w, mine) for w, mine in sounding if mine)
    movements: list[MovementPlan] = []
    for (ordinal, tick_lo, tick_hi, authority, marker_title), mine in sounding:
        record = catalogue_movements.get(ordinal) if authority != _UNATTESTED else None
        title = plan_title(
            from_catalogue="" if record is None else record.title,
            from_track_name=claim.title if len(windows) == 1 else marker_title,
            from_filename=name.title)
        metre = plan_metre(time_sigs=time_sigs, key_sigs=key_sigs, tick_lo=tick_lo,
                           tick_hi=tick_hi, ppq=parse.ppq,
                           # `mine` is this window's notes and is non-empty by construction
                           # (`sounding` drops silent windows), so the origin can always skip a
                           # count-in bar rather than absorbing it into the music (#0242).
                           first_onset=min(n.onset_tick for n in mine),
                           from_catalogue=catalogue_metre(
                               None if record is None else record.time_sig))
        movements.append(MovementPlan(
            ordinal=ordinal, ordinal_authority=authority, title=title.title,
            title_authority=title.authority,
            genre="" if record is None else record.genre,
            metre=metre,
            key=plan_key(from_catalogue=_catalogue_key(
                             record=record, work_key=work_key,
                             divided=bool(catalogue_movements),
                             sole_movement=len(sounding) == 1),
                         key_sig=metre.key_sig),
            actuators=plan_actuators(notes=mine, events=events, tick_lo=tick_lo,
                                     tick_hi=tick_hi, instruments=instruments),
            disagreement=ordinal_disagreement(claim=claim, number=catalog_number,
                                              ordinal=ordinal)))
    assert movements, (
        f"{parse.path}: planned {len(windows)} window(s) and every one held no notes. "
        f"A file with notes must yield at least one movement (E10), so either the file "
        f"is empty -- which the loader refuses earlier -- or the windows are wrong.")
    return FilePlan(path=parse.path, work_id=work_id, source=source_family,
                    movements=tuple(movements))
