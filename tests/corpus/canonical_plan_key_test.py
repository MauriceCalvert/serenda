"""The movement KEY and the authority that decided it (finding 0241).

The defect these cover is not hypothetical and not small: before `plan_key`, 74 of the
184 single-movement works whose catalogue key is one clean major/minor key carried a
movement key that CONTRADICTED it, and 352 (work, ordinal) pairs had two source files
disagreeing with each other. BWV 775 -- the D minor Invention No. 4 -- read `C`.

Each rule ships with the fixture it must reject (E007): the catalogue must beat a
contradicting byte, a DIVIDED work must not hand its work key to an inner movement, and
a key and its authority must go together or neither is trustworthy.
"""
from __future__ import annotations

import dataclasses
import os

import pytest

from corpus.tools.canonical.canonical_inputs import CATALOGUE_PATH
from corpus.tools.canonical.catalogue_parse import CatalogueMovement, parse_catalogue
from corpus.tools.canonical.decorate_key import parse_key
from corpus.tools.canonical.file_plan import plan_file
from corpus.tools.canonical.instrument_map import load_instrument_map
from corpus.tools.canonical.midi_load.load_rows import (ChunkRows, KeySigRow, NoteRow,
                                                        SourceParse)
from corpus.tools.canonical.plan_key import KeyPlan, key_from_signature, plan_key
from corpus.tools.canonical.source_names import parse_source_name
from corpus.tools.canonical.source_rules_load import load_movement_rules

_PKG = os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "..", "..", "src", "corpus", "tools", "canonical"))
_RULES = load_movement_rules(os.path.join(_PKG, "movement_rules.yaml"))
_INSTRUMENTS = load_instrument_map(os.path.join(_PKG, "gm_instruments.yaml"))
# The catalogue's engraved spelling, built from code points (L019/L026).
_D_MINOR = "D minor"
_E_FLAT_MAJOR = "E\u266d major"


def _note(tick: int) -> NoteRow:
    return NoteRow(number=0, midi_note=60, channel=0, velocity=64, onset_tick=tick,
                   release_tick=tick + 48, junk_reason=None, release_doubt=None)


def _parse(path: str, *, key_sig: str | None, notes: tuple[NoteRow, ...]) -> SourceParse:
    keys = () if key_sig is None else (KeySigRow(number=0, seq=0, at_tick=0, key=key_sig),)
    chunk = ChunkRows(number=0, name="", junk_reason=None, end_tick=4096, notes=notes,
                      tempos=(), time_sigs=(), key_sigs=keys, events=())
    return SourceParse(path=path, sha256="0" * 64, ppq=480, midi_format=1,
                       chunks=(chunk,))


def _plan(path: str, *, key_sig: str | None = None, work_key: str | None = None,
          records=None, notes: tuple[NoteRow, ...] = (_note(0),)):
    parsed = parse_source_name(path, rules=_RULES)
    return plan_file(parse=_parse(path, key_sig=key_sig, notes=notes), name=parsed,
                     work_id=1, catalog_number=parsed.number + parsed.letter,
                     rules=_RULES, instruments=_INSTRUMENTS,
                     catalogue_movements=records or {}, source_family="named",
                     work_key=work_key)


# ---- the repro ------------------------------------------------------------------

def check_the_catalogue_beats_a_contradicting_midi_byte() -> None:
    """Finding 0241, exactly: BWV 775 is the D minor Invention No. 4, and its preferred
    source file states a key signature of C. The catalogue wins and says so."""
    plan = _plan("2_Part Inventions, BWV772-786 - No.4 in D, BWV775.mid",
                 key_sig="C", work_key=_D_MINOR)
    movement = plan.movements[0]
    assert movement.key == KeyPlan(key=_D_MINOR, authority="catalogue"), (
        f"the catalogue says {_D_MINOR!r} and the MIDI byte says 'C'; the plan took "
        f"{movement.key!r}")
    # The byte is still recorded -- it is what the file said, and dropping it would
    # hide the disagreement rather than resolve it.
    assert movement.metre.key_sig == "C"


def check_a_movement_of_a_divided_work_does_not_inherit_the_work_key() -> None:
    """THE REJECT FIXTURE for the work-key fallback. A work key is the key of the work's
    FIRST movement, so handing it to every movement of a cantata gives an inner aria the
    opening chorus's key -- a wrong answer where `none` was available."""
    records = {2: CatalogueMovement(ordinal=2, title="Aria", genre="aria",
                                    movement_key=None, scoring=None, composed=None,
                                    time_sig=None)}
    plan = _plan("bwv0021 - 2.Aria.mid", work_key=_E_FLAT_MAJOR, records=records)
    movement = plan.movements[0]
    assert movement.key.authority != "catalogue", (
        f"a divided work's inner movement took the WORK's key {_E_FLAT_MAJOR!r} as its "
        f"own; got {movement.key!r}")
    assert movement.key.key is None


def check_a_sole_movement_inherits_the_work_key() -> None:
    """The other half: where the catalogue divides the work into no movements and the
    file plans exactly one, the work IS that movement and its key is the movement's."""
    plan = _plan("bwv0775.mid", key_sig=None, work_key=_D_MINOR)
    assert plan.movements[0].key == KeyPlan(key=_D_MINOR, authority="catalogue")


# ---- the WTC pairs the key-signature byte misread (2026-09-29) ---------------------

# Work -> (its catalogue key, the byte its preferred sources state; canonical.db 2026-09-21).
_WTC_MISREAD: dict[str, tuple[str, str]] = {
    "872": ("C\u266f major", "Db"),
    "879": ("E minor", "G"),
    "881": ("F minor", "Ab"),
    "883": ("F\u266f minor", "A"),
    "893": ("B minor", "D"),
}


def check_a_wtc_pair_takes_its_key_from_the_catalogue_not_the_byte() -> None:
    """Operator 2026-09-29, *"Fix source now, rebuild after K10"*. The catalogue divides every WTC pair
    into a prelude and a fugue, so neither inherits the work key (the reject fixture above) and each
    took its source's key-signature BYTE, whose mode flag these files leave at zero: BWV 883 read A
    major and 893 D major -- their fugues entered `data/mined/_corpus/tonal_answer.yaml` so --, 879 G
    major, 881 A-flat major, 872 D-flat major. Every movement record of the five now carries its work's
    key. ACCEPT the catalogue's key over the byte; REJECT, on the same records stripped of it, the
    byte's reading -- the correction is what decides."""
    works = {w.catalog_number: w for w in parse_catalogue(CATALOGUE_PATH).works if w.catalog == "BWV"}
    for number, (key, byte) in _WTC_MISREAD.items():
        assert works[number].work_key == key, (number, works[number].work_key)
        records = {m.ordinal: m for m in works[number].movements}
        assert sorted(records) == [1, 2], (number, sorted(records))
        bare = {o: dataclasses.replace(m, movement_key=None) for o, m in records.items()}
        for ordinal, movement in records.items():
            assert movement.movement_key == key, (number, ordinal, movement.movement_key)
            path = f"bwv0{number}_0{ordinal}.mid"
            assert _plan(path, key_sig=byte, work_key=key, records=records).movements[0].key == KeyPlan(
                key=key, authority="catalogue"), (number, ordinal)
            assert _plan(path, key_sig=byte, work_key=key, records=bare).movements[0].key == KeyPlan(
                key=key_from_signature(byte), authority="midi"), (number, ordinal)


# ---- the fallback and the withholding --------------------------------------------

def check_the_midi_reading_is_named_as_the_midi_reading() -> None:
    """A byte with no catalogue behind it is still recorded -- but flagged, so a reader
    filtering on `key_authority = 'catalogue'` never sees it."""
    assert plan_key(from_catalogue=None, key_sig="Gm") == KeyPlan(key="G minor",
                                                                  authority="midi")


def check_an_unknown_key_is_withheld_rather_than_defaulted() -> None:
    """L021: no silent default. The absence of a key signature must not become C major,
    which is the mechanism that produced the finding."""
    assert plan_key(from_catalogue=None, key_sig=None) == KeyPlan(key=None,
                                                                  authority="none")


def check_a_key_and_its_authority_go_together() -> None:
    """The schema states this as a CHECK; it holds in the planner too, or the CHECK is
    the first place a build discovers a bug it could have refused to create."""
    for catalogue, signature in ((_D_MINOR, "C"), (None, "Eb"), (None, None)):
        plan = plan_key(from_catalogue=catalogue, key_sig=signature)
        assert (plan.key is None) == (plan.authority == "none"), (
            f"plan_key({catalogue!r}, {signature!r}) returned {plan!r}, which claims a "
            f"key and an authority that disagree about whether one is known")


# ---- the spelling contract (L017) -------------------------------------------------

def check_every_signature_spells_a_key_decorate_key_can_read() -> None:
    """L017: one spelling of a fact, not two. `decorate_key.parse_key` is the reader of
    catalogue keys, so a MIDI-derived key it cannot parse is a second dialect."""
    for signature in ("C", "Cm", "Eb", "F#m", "Bb", "Gb", "D#m", "A", "Am"):
        spelled = key_from_signature(signature)
        assert parse_key(spelled) is not None, (
            f"key_from_signature({signature!r}) produced {spelled!r}, which "
            f"decorate_key.parse_key refuses -- the two spell keys differently")


def check_a_malformed_signature_throws_rather_than_defaulting() -> None:
    """THE REJECT FIXTURE for the converter. A byte this reader does not understand is a
    fault to report, not a value to guess -- guessing is what put 'C' on BWV 775."""
    with pytest.raises(AssertionError, match="not a note name"):
        key_from_signature("H")
    with pytest.raises(AssertionError, match="not a note name"):
        key_from_signature("Cmaj")
