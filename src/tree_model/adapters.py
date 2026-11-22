"""Serenda formation, checker and artifact adapters for the standalone engine."""
from dataclasses import asdict
from hashlib import sha256
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory

from checker.pair_scope import formation_scope
from checker.piece_checker import check_piece
from common.constants import PITCH_CLASS_NAMES
from common.domain import HarmonicGrid, HarmonicSlot, Note, Scoring
from common.note_event import NoteEvent
from driver_scoring import scoring_from_formation
from exordium.exordium_buildmid import NOTE_WRITER, REAL_MID_WRITER
from midi.subject_writer_shared import TICKS_PER_WHOLE
from mix.consort_loader import consort_voice_count, load_consort_binding
from theory.grid_harmony import degree_of_pc
from output.note_lines import write_lines

from .tree_encoding import encode
from .loader import named
from .tree_values import Attack, TreeComposition, TreeError, TreeRequest, canonical, require
from .tree_tonality import Key, Slot


def scoring_for(consort: str, formation: str | None = None) -> Scoring:
    named(consort, "request/consort")
    try:  # lawcheck: L001 Translate project adapter errors into request diagnostics.
        binding = load_consort_binding(consort, voice_count=consort_voice_count(consort))
        require(formation is None or formation == binding.formation.name, "request/formation",
                f"{consort} resolves to {binding.formation.name}, requested {formation}")
        return scoring_from_formation(binding)
    except (AssertionError, OSError, ValueError) as error:
        raise TreeError("request", "consort", str(error)) from error


def key_name(key: Key) -> str:
    return PITCH_CLASS_NAMES[key.tonic] + ("m" if key.mode == "minor" else "")


def checker_slot(slot: Slot) -> HarmonicSlot:
    members = slot.chord()
    natural = {slot.key.pitch(degree) % 12 for degree in range(1, 8)}  # lawcheck: L028 Normalize pitches to chromatic classes.
    raised = frozenset((pc - 1) % 12 for pc in members if pc not in natural and (pc - 1) % 12 in natural)  # lawcheck: L028 Identify raised scale pitch classes.
    numeral = slot.numeral.upper()
    function = "D" if numeral in ("V", "V7", "VIIO") else "T" if numeral == "I" else "PD"
    return HarmonicSlot(slot.start, slot.end, key_name(slot.key), function, slot.numeral,
                        members[0], frozenset(members), raised, False)


def report(notes: tuple[Attack, ...], plan: dict, slots: tuple[Slot, ...], scoring: Scoring) -> dict:
    require(notes, plan["variant"], "execution emitted no notes", "executor_failure")
    grid = HarmonicGrid(tuple(map(checker_slot, slots)))
    written = []
    for row in notes:
        slot = next(slot for slot in grid.slots if slot.start <= row.onset < slot.end)
        degree = degree_of_pc(pc=row.pitch % 12, key=slot.local_key)
        written.append(Note(row.pitch, row.onset, row.duration, row.part, degree, slot.local_key, grip=row.grip))
    arrival = sorted({value["close"]["arrival"] for value in plan["ports"].values() if "close" in value},
                     key=Fraction)
    faults = check_piece(written, tuple(plan["bindings"]["metre"]), voice_ranges=scoring.voice_compass(),
                         harmonic_grid=grid, cadence_onsets=tuple(map(Fraction, arrival)),
                         pairs=formation_scope(scoring.formation))
    diagnostics = []
    for fault in faults:
        owners = sorted({row.owner for row in notes
                         if row.part in fault.voices and row.onset <= fault.onset < row.onset + row.duration})
        diagnostics.append(encode(asdict(fault) | {"onset": str(fault.onset), "addresses": owners}))
    return {"plan_sha256": plan_digest(plan),
            "error_count": sum(fault.severity == "error" for fault in faults),
            "warning_count": sum(fault.severity == "warning" for fault in faults),
            "attack_count": len(notes), "diagnostics": diagnostics}


def publish(result: TreeComposition, request: TreeRequest, target: Path, *, plan_only: bool) -> None:
    require(not target.exists(), str(target), "output directory already exists", "output")
    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target.parent) as temp:
        stage = Path(temp) / "bundle"
        stage.mkdir()
        plan = result.plan
        (stage / "plan.json").write_text(canonical(plan) + "\n", encoding="utf-8")
        errors = [row for row in result.check.get("diagnostics", ()) if row["severity"] == "error"]
        if not plan_only:
            (stage / "check.json").write_text(canonical(result.check) + "\n", encoding="utf-8")
        if not plan_only and not errors:
            scoring = scoring_for(request.consort, request.formation)
            events = exact_events(result.notes)
            metre = tuple(plan["bindings"]["metre"])
            programs = {part: instrument.gm_program for part, instrument in scoring.assignments.items()}
            NOTE_WRITER.write_note(events, metre, stage / "notes.note")
            if any(row.grip for row in result.notes):
                write_lines([Note(row.pitch, row.onset, row.duration, row.part, 1, grip=row.grip)
                             for row in result.notes], stage / "notes.lines")
            REAL_MID_WRITER.write_mid(events, metre, request.home, stage / "notes.mid",
                                      plan["bindings"]["tempo"], programs)
        stage.rename(target)
    kind = result.check.get("failure_kind", "checker_failure")
    require(not errors, plan["variant"], f"see {target / 'check.json'}", kind)


def exact_events(attacks: tuple[Attack, ...]) -> list[NoteEvent]:
    events = []
    for row in attacks:
        for value in (row.onset, row.duration):
            denominator = value.denominator
            require(TICKS_PER_WHOLE % denominator == 0 and not denominator & (denominator - 1),
                    row.owner, f"time {value} is not representable in both .note and MIDI", "output")
        events.append(NoteEvent(row.onset, row.duration, row.pitch, row.part, 72))
    return events


def plan_digest(plan: object) -> str:
    return sha256(canonical(plan).encode("utf-8")).hexdigest()
