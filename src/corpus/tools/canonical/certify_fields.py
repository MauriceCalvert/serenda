"""Invariant 11 -- FIELD DISCIPLINE: every column of every table, declared and checked.

The ten older invariants are structural: loss, partition, selection, provenance,
agreement, junk budget, determinism. Not one of them looks at a VALUE. A velocity of
999, a midiNote of -5, a negative tick or a duration of zero all certified GREEN --
and a NULL never had to justify itself. That gap is what let a strict view withhold
703,233 durations the corpus itself calls exact without anything noticing.

So each column carries two declarations, as data (A003):

  licence  the predicate under which the column may be NULL. NEVER means it may not
           be, whether or not the schema says NOT NULL -- a column that is nullable
           only because a later pass fills it must still be full in a FINISHED corpus.
  domain   the predicate every non-NULL value must satisfy.

The third check is the one that keeps the other two honest: COVERAGE. The declared
(table, column) set must equal the live schema's exactly. Add a column without
declaring it and certify fails, so "every field is checked" is falsifiable rather than
a claim that quietly decays -- the same trick that caught tSource.segment_stamp
missing from the staleness roster.

The DECORATION layer (phase 8) is declared in its own roster, `DECO_RULES`, and folded in
only when the DB carries it. Coverage then holds in both states: an undecorated corpus must
declare exactly the core columns, a decorated one exactly the core plus the layer. One
combined roster would have made certify demand decoration of every DB, and -- the worse
half -- would have let the layer's rules go quietly unenforced if its tables were dropped.
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass

from corpus.tools.canonical.canonical_constants import FILE_SOURCE_DCML
from corpus.tools.canonical.certify_types import Violation
from corpus.tools.canonical.decorate_schema import DECO_TABLES, present_tables
from corpus.tools.canonical.interpret_cadence import TYPES as _CADENCE_TYPES
from theory.chord_spelling import CORPUS_QUALITIES as _CHORD_QUALITIES
from corpus.tools.canonical.interpret_class import (FORM_VOCABULARY, IDIOM_VOCABULARY,
                                                    TEXTURE_VOCABULARY)
from corpus.tools.canonical.interpret_chords import FUNCTIONS as _FUNCTIONS
from corpus.tools.canonical.interpret_nct import ROLES as _ROLES
from corpus.tools.canonical.interpret_schema import INTERPRET_TABLES
from corpus.tools.canonical.interpret_score_labels import METHOD as SCORE_METHOD
from corpus.tools.canonical.interpret_schema import present_tables as interpret_present
from corpus.tools.canonical.interpret_theme import MOVEMENT_ROLES as _MOVEMENT_ROLES
from corpus.tools.canonical.interpret_theme import THEME_ROLES as _THEME_ROLES

NEVER = None  # the column may not be NULL in a finished corpus


@dataclass(frozen=True)
class FieldRule:
    table: str
    column: str
    licence: str | None   # NULL allowed only where this holds; NEVER = not allowed
    domain: str | None    # every non-NULL value must satisfy this; None = anything


def _r(table: str, column: str, licence: str | None = NEVER,
       domain: str | None = None) -> FieldRule:
    return FieldRule(table=table, column=column, licence=licence, domain=domain)


# A note's bar/beat may be absent only where the movement's metre could not be USED, and
# that is not the same as the movement carrying no metre. Measured over the built corpus:
# 217 movements withhold bars, but only 138 have `metre_authority = 'none'` -- the other
# 79 state a `time_num` whose MAP is still unusable, because a metre change falls mid-bar
# or the first signature sits after tick 0 (quantise_rebar). A predicate on `time_num`
# would license 138 of the 217 and call the remaining 264,053 notes a gap.
#
# So the licence is phrased on the WITHHOLDING ITSELF: a metre is refused for a whole
# movement, never per note, so a NULL bar is legitimate exactly when no note of that
# movement has one. Measured: 0 movements withhold partially, so this is the true rule
# rather than a widened approximation -- and it is strictly the stronger check, because a
# partial withholding is the defect class a `time_num` predicate could never see.
_NO_MOVEMENT_METRE = """
NOT EXISTS (SELECT 1 FROM tNote n2 JOIN tActuator a2 ON a2.ID = n2.actuator
            WHERE a2.movement = (SELECT a.movement FROM tActuator a
                                 WHERE a.ID = x.actuator)
              AND n2."{c}" IS NOT NULL)
"""
_UNMEASURED = "1 = 1"        # legitimately unknown: catalogue gaps, unmeasurable facts
_TEXT_NONEMPTY = "x.\"{c}\" <> ''"
_PITCH_CLASS = "x.\"{c}\" BETWEEN 0 AND 11"
# A score annotation lives only on a movement whose file is a DCML score (dcml_programme.md S2).
_DCML_MOVEMENT = ("EXISTS (SELECT 1 FROM tMovement m JOIN tFile f ON f.ID = m.file "
                  f"WHERE m.ID = x.movement AND f.source = '{FILE_SOURCE_DCML}')")

# The movement's NOTATED start in FILE ticks (#0225), and -- the half this rule was missing
# -- proof that quantise actually MEASURED FROM IT.
#
# The first two clauses constrain the column to itself: non-negative, and at or before the
# first note, since an origin after it would mean a note sounding before the bar it is
# numbered in. Both were satisfied by every one of the 443 movements #0225 left rotated,
# because being SMALLER than the first onset is exactly the rotated case. A rule the defect
# satisfies proves nothing (E007), and the shipped checks tested the pure `notated_origin`
# rather than the stamped result, so nothing anywhere connected the column to the grid.
#
# The third clause is that connection: the first note's stamped `rawOffset` must equal its
# tick distance from the origin. It is stated at MOVEMENT level -- one row per movement, not
# one per note -- so it costs 1,226 evaluations rather than 3.87M. The tolerance is float
# representation only: `rawOffset` is REAL and the true value is a rational on the tick grid.
# Null-safe on both sides, so a corpus before phase 4 (no rawOffset) and a movement with no
# notes both pass rather than failing for the wrong reason.
_FIRST_ONSET = ("(SELECT MIN(n.onset_tick) FROM tNote n JOIN tActuator a ON a.ID = n.actuator "
                "WHERE a.movement = x.ID)")
_FIRST_RAWOFFSET = ("(SELECT n.rawOffset FROM tNote n JOIN tActuator a ON a.ID = n.actuator "
                    "WHERE a.movement = x.ID ORDER BY n.onset_tick LIMIT 1)")
_MOVEMENT_PPQ = "(SELECT f.ppq FROM tFile f WHERE f.ID = x.file)"
_GRID_EPSILON = "1e-9"
# The fourth clause looks FORWARDS, and it is the one the first three could not see (#0242).
#
# They all reason backwards from the origin -- non-negative, at or before the first note,
# consistent with that note's rawOffset. A movement whose origin sits a whole bar too EARLY
# satisfies every one of them in the strongest possible way: with the origin further back, no
# note can precede it and the rawOffset agrees exactly. The 2026-08-01 verification -- "0 notes
# precede their movement origin across 3.53M notes" -- was true, and said nothing about the 541
# movements numbered a bar late.
#
# So: no movement's first note may fall a FULL BAR or more after its origin. A leading bar that
# sounds nothing in any part is a sequencer's count-in, not music, and the loader now skips it
# (`plan_metre.music_origin`). Sub-bar leads are untouched -- an upbeat is real, and BWV 772's
# semiquaver must survive -- so the bound is one bar, not zero.
#
# Held where the movement has a metre to measure a bar with; a movement with none withholds
# bar/beat anyway, so there is nothing to be a bar late about.
# Measured in the metre in force AT THE ORIGIN, which is not always the movement's
# `time_num`/`time_den`: those record the metre at its WINDOW start, and a movement whose
# metre changes between the window and the first note begins its music in a different one.
# BWV 995's Gavotte II is the case -- window in 3/8, a change to 4/4 at the very bar line
# the origin lands on, first note 450 ticks later. That is 0.94 of a 4/4 bar and 2.5 of a
# 3/8 one, so the naive form reports a violation on a movement that has none. This is the
# same class of error #0204 records: a single `bar_len` is wrong BY CONSTRUCTION wherever
# tMovementMetre has a row.
_ORIGIN_NUM = ("COALESCE((SELECT mm.num FROM tMovementMetre mm WHERE mm.movement = x.ID "
               "AND mm.at_tick <= x.origin_tick ORDER BY mm.at_tick DESC LIMIT 1), "
               "x.time_num)")
_ORIGIN_DEN = ("COALESCE((SELECT mm.den FROM tMovementMetre mm WHERE mm.movement = x.ID "
               "AND mm.at_tick <= x.origin_tick ORDER BY mm.at_tick DESC LIMIT 1), "
               "x.time_den)")
_ONE_BAR_TICKS = f"(4.0 * {_MOVEMENT_PPQ} * {_ORIGIN_NUM} / {_ORIGIN_DEN})"
_ORIGIN_ANCHORS_THE_GRID = (
    f"x.origin_tick >= 0 "
    f"AND x.origin_tick <= COALESCE({_FIRST_ONSET}, x.origin_tick) "
    f"AND ({_FIRST_ONSET} IS NULL OR {_FIRST_RAWOFFSET} IS NULL OR "
    f"     ABS({_FIRST_RAWOFFSET} - ({_FIRST_ONSET} - x.origin_tick) * 1.0 "
    f"         / (4.0 * {_MOVEMENT_PPQ})) < {_GRID_EPSILON}) "
    f"AND ({_FIRST_ONSET} IS NULL OR x.time_num IS NULL OR x.time_den IS NULL OR "
    f"     {_FIRST_ONSET} - x.origin_tick < {_ONE_BAR_TICKS})"
)

RULES: tuple[FieldRule, ...] = (
    # ---- tComposer / tCatalog: the catalogue determines whose music it is, so "JSB only"
    # is a JOIN rather than a deletion (E1 removed the transitive dependency).
    _r("tComposer", "ID", domain="x.ID > 0"),
    _r("tComposer", "name", domain=_TEXT_NONEMPTY.format(c="name")),
    _r("tCatalog", "catalog", domain=_TEXT_NONEMPTY.format(c="catalog")),
    _r("tCatalog", "composer",
       domain="EXISTS (SELECT 1 FROM tComposer c WHERE c.ID = x.composer)"),

    # ---- tWork: catalogue facts. Some are genuinely unknown; identity never is.
    # No `variant`: a work's key is catalog + catalog_number and nothing else (E1).
    # No `catalog_row`: the catalogue is a build-time lookup and the DB is authoritative
    # afterwards (E11), so a row pointer into a YAML file is not a fact worth keeping.
    _r("tWork", "ID", domain="x.ID > 0"),
    _r("tWork", "catalog",
       domain="EXISTS (SELECT 1 FROM tCatalog c WHERE c.catalog = x.catalog)"),
    _r("tWork", "catalog_number", domain=_TEXT_NONEMPTY.format(c="catalog_number")),
    # '' is legal: a work identified only by its filename has no catalogue title (POP
    # section 1b, operator ruling D1) and SPEC section 9's "no metadata may be a fix"
    # forbids inventing one. The stub's own gate is invariant 11's reject fixture -- an
    # untitled work that still carries catalogue data (SPEC section 11). (The citation
    # here used to be the RETIRED invariant 2, whose partition-over-windows argument no
    # section states any more; see the SPEC section 10 preamble.)
    _r("tWork", "title"),
    _r("tWork", "section"),
    # No domain, and deliberately: genre VALUES are invariant 16's, whole. A compound
    # ('prelude-and-fugue') is legal here and is gated part by part, which no single-column
    # predicate can express, and duplicating the membership half as a domain would put the
    # same rule in two places to drift apart. This declaration exists for COVERAGE.
    _r("tWork", "genre"),
    _r("tWork", "work_key", licence=_UNMEASURED),
    _r("tWork", "scoring", licence=_UNMEASURED),
    _r("tWork", "composed", licence=_UNMEASURED),

    _r("tDerivation", "ID", domain="x.ID > 0"),
    _r("tDerivation", "pass", domain=_TEXT_NONEMPTY.format(c="pass")),
    _r("tDerivation", "version", domain=_TEXT_NONEMPTY.format(c="version")),
    _r("tDerivation", "ran_at", domain=_TEXT_NONEMPTY.format(c="ran_at")),

    # ---- tBuildInput: what the build READ, as tDerivation is what CODE read it (#0473).
    # One row per catalogue or rule YAML, keyed by basename; the digest is the same sha256
    # shape tFile carries, and certify invariant 17 compares it against the file on disk.
    _r("tBuildInput", "name", domain=_TEXT_NONEMPTY.format(c="name")),
    _r("tBuildInput", "sha256", domain="length(x.sha256) = 64"),
    _r("tBuildInput", "derivation",
       domain="EXISTS (SELECT 1 FROM tDerivation d WHERE d.ID = x.derivation)"),

    # ---- tFile: one MIDI file somebody made, identified by PATH (E2/O3).
    _r("tFile", "ID", domain="x.ID > 0"),
    _r("tFile", "path", domain=_TEXT_NONEMPTY.format(c="path")),
    # NOT NULL by loader POLICY, not by observation (E4): a file spanning several works
    # is refused with a named reason rather than stored with a null work.
    _r("tFile", "work", domain="EXISTS (SELECT 1 FROM tWork w WHERE w.ID = x.work)"),
    _r("tFile", "source", domain=_TEXT_NONEMPTY.format(c="source")),
    _r("tFile", "sha256", domain="length(x.sha256) = 64"),
    _r("tFile", "ppq", domain="x.ppq > 0"),
    _r("tFile", "midi_format", domain="x.midi_format IN (0,1,2)"),
    _r("tFile", "imported", domain=_TEXT_NONEMPTY.format(c="imported")),
    _r("tFile", "derivation",
       domain="EXISTS (SELECT 1 FROM tDerivation d WHERE d.ID = x.derivation)"),

    # ---- tFileReject: keyed by PATH, because a refused file has no tFile row to key on.
    _r("tFileReject", "path", domain=_TEXT_NONEMPTY.format(c="path")),
    _r("tFileReject", "sha256", domain="length(x.sha256) = 64"),
    _r("tFileReject", "kind", domain=_TEXT_NONEMPTY.format(c="kind")),
    _r("tFileReject", "detail", domain=_TEXT_NONEMPTY.format(c="detail")),
    _r("tFileReject", "stamp",
       domain="EXISTS (SELECT 1 FROM tDerivation d WHERE d.ID = x.stamp)"),

    # ---- tMovement: a movement AS IT APPEARS IN ITS FILE (E2). `ordinal` is its position
    # in the WORK, so a gap is identity rather than a sequence to compact.
    _r("tMovement", "ID", domain="x.ID > 0"),
    _r("tMovement", "file", domain="EXISTS (SELECT 1 FROM tFile f WHERE f.ID = x.file)"),
    _r("tMovement", "ordinal", domain="x.ordinal >= 1"),
    _r("tMovement", "ordinal_authority",
       domain=_TEXT_NONEMPTY.format(c="ordinal_authority")),
    _r("tMovement", "title"),                       # '' is legal: 147 have no source
    _r("tMovement", "title_authority",
       domain=_TEXT_NONEMPTY.format(c="title_authority")),
    # Invariant 16's, for the reason given at tWork.genre -- and here the substantive half is
    # the CONTAINER check, which needs tGenre: 'sonata' passes any membership test and is
    # still wrong on a movement.
    _r("tMovement", "genre"),
    _r("tGenre", "genre", domain=_TEXT_NONEMPTY.format(c="genre")),
    _r("tGenre", "container", domain="x.container IN (0, 1)"),
    # Metre is withheld, never defaulted: a movement whose metre no source states carries
    # NULL and `metre_authority = 'none'`, and the two halves go together.
    _r("tMovement", "time_num", licence="x.metre_authority = 'none'",
       domain="x.time_num > 1"),
    _r("tMovement", "time_den", licence="x.metre_authority = 'none'",
       domain="x.time_den >= 1"),
    _r("tMovement", "metre_authority",
       domain=_TEXT_NONEMPTY.format(c="metre_authority")),
    # The movement's NOTATED start in FILE ticks (#0225). NOT NULL and never negative: every
    # movement has one, because a movement with no metre in force takes its own window
    # boundary, so there is no "unknown origin" state to license. It must also lie AT OR
    # BEFORE the movement's first note -- an origin after it would mean a note sounding
    # before the bar it is numbered in, which is the rotation this column exists to stop.
    _r("tMovement", "origin_tick", domain=_ORIGIN_ANCHORS_THE_GRID),
    _r("tMovement", "key_sig", licence=_UNMEASURED),
    # The key is withheld, never defaulted, exactly as the metre is: NULL goes with
    # `key_authority = 'none'` and with nothing else, so "no source stated a key" can
    # never be read as C major -- which is the whole of finding 0241.
    _r("tMovement", "key", licence="x.key_authority = 'none'",
       domain=_TEXT_NONEMPTY.format(c="key")),
    _r("tMovement", "key_authority",
       domain=_TEXT_NONEMPTY.format(c="key_authority")),
    # A preferred reading may not have an ASSUMED ordinal where a sibling STATES one
    # (finding 0239). `single` does not mean "movement 1" -- it means the file yielded one
    # window and no source said where it sits, which is equally true of a one-movement work
    # and of a whole-work file the markers could not split. Ten WTC works were preferring a
    # file holding the prelude AND the fugue as the work's "prelude", and certify was GREEN
    # over all of them: nothing here compared a reading against its siblings' provenance.
    # Where every candidate is assumed the rule is vacuous, which is correct -- there is no
    # better-attested reading to prefer.
    _r("tMovement", "preferred", domain=(
        "x.preferred IN (0,1) "
        "AND (x.preferred = 0 OR x.ordinal_authority <> 'single' OR NOT EXISTS ("
        "  SELECT 1 FROM tMovement s JOIN tFile sf ON sf.ID = s.file "
        "  WHERE sf.work = (SELECT f.work FROM tFile f WHERE f.ID = x.file) "
        "    AND s.ordinal = x.ordinal AND s.ID <> x.ID "
        "    AND s.ordinal_authority <> 'single'))")),
    _r("tMovement", "preference_reason", licence="x.preferred = 0",
       domain=_TEXT_NONEMPTY.format(c="preference_reason")),
    _r("tMovement", "derivation",
       domain="EXISTS (SELECT 1 FROM tDerivation d WHERE d.ID = x.derivation)"),

    # ---- tMovementMetre: a metre CHANGE inside a movement (89 of 1226). A numerator-1
    # signature is an ANACRUSIS marker and never a metre (finding 0220).
    _r("tMovementMetre", "movement",
       domain="EXISTS (SELECT 1 FROM tMovement m WHERE m.ID = x.movement)"),
    _r("tMovementMetre", "at_tick", domain="x.at_tick >= 0"),
    _r("tMovementMetre", "num", domain="x.num > 1"),
    _r("tMovementMetre", "den", domain="x.den >= 1"),

    # ---- tActuator: one producer of sound. `ordinal` is MIDI ORDER and is NOT register
    # (E7) -- measured over 1202 multi-actuator movements it runs top-line-first in 787.
    _r("tActuator", "ID", domain="x.ID > 0"),
    _r("tActuator", "movement",
       domain="EXISTS (SELECT 1 FROM tMovement m WHERE m.ID = x.movement)"),
    _r("tActuator", "ordinal", domain="x.ordinal >= 1"),
    _r("tActuator", "derivation",
       domain="EXISTS (SELECT 1 FROM tDerivation d WHERE d.ID = x.derivation)"),

    # ---- the instrument, elided from a GM program (E9). A RELATION, so "no instrument
    # was assigned" stays distinguishable from "assigned instrument 0".
    _r("tInstrument", "ID", domain="x.ID > 0"),
    _r("tInstrument", "name", domain=_TEXT_NONEMPTY.format(c="name")),
    _r("tActuatorInstrument", "actuator",
       domain="EXISTS (SELECT 1 FROM tActuator a WHERE a.ID = x.actuator)"),
    _r("tActuatorInstrument", "instrument",
       domain="EXISTS (SELECT 1 FROM tInstrument i WHERE i.ID = x.instrument)"),

    # ---- tNote. No `track`, no `channel`: transport coordinates are elided into the
    # actuator at load and dropped (E5/E6). `onset_tick` is NOT in that category and
    # stays -- a tick IS the timing, the given datum the corpus orders by.
    _r("tNote", "ID", domain="x.ID > 0"),
    _r("tNote", "actuator",
       domain="EXISTS (SELECT 1 FROM tActuator a WHERE a.ID = x.actuator)"),
    _r("tNote", "midiNote", domain="x.midiNote BETWEEN 0 AND 127"),
    _r("tNote", "velocity", domain="x.velocity BETWEEN 0 AND 127"),
    _r("tNote", "onset_tick", domain="x.onset_tick >= 0"),
    _r("tNote", "release_tick", domain="x.release_tick >= x.onset_tick"),
    # The derived columns are NULL only before phase 4 has run; a FINISHED corpus fills
    # them, which is what `quantise_stamp` records.
    _r("tNote", "rawOffset", licence="x.quantise_stamp IS NULL",
       domain="x.rawOffset >= 0"),
    _r("tNote", "Offset", licence="x.quantise_stamp IS NULL", domain="x.Offset >= 0"),
    _r("tNote", "Duration", licence="x.quantise_stamp IS NULL", domain="x.Duration >= 0"),
    # bar/beat are withheld EXACTLY where the movement carries no metre -- a refusal, not
    # a gap; the SPEC section 0 sin this corpus exists to retire is filling it with 4/4.
    _r("tNote", "bar", licence=_NO_MOVEMENT_METRE.format(c="bar"),
       domain="x.bar >= 1"),
    _r("tNote", "beat", licence=_NO_MOVEMENT_METRE.format(c="beat"),
       domain="x.beat >= 1"),
    _r("tNote", "durationDoubt", licence="x.quantise_stamp IS NULL",
       domain="x.durationDoubt IN (0,1)"),
    _r("tNote", "derivation",
       domain="EXISTS (SELECT 1 FROM tDerivation d WHERE d.ID = x.derivation)"),
    _r("tNote", "quantise_stamp", licence=_UNMEASURED,
       domain="EXISTS (SELECT 1 FROM tDerivation d WHERE d.ID = x.quantise_stamp)"),

    # ---- the two note relations. Both were 99%+ NULL as columns; as relations the key
    # carries the meaning and NULL is never asked to.
    _r("tNoteJunk", "note", domain="EXISTS (SELECT 1 FROM tNote n WHERE n.ID = x.note)"),
    _r("tNoteJunk", "reason", domain=_TEXT_NONEMPTY.format(c="reason")),
    _r("tNoteReleaseDoubt", "note",
       domain="EXISTS (SELECT 1 FROM tNote n WHERE n.ID = x.note)"),
    _r("tNoteReleaseDoubt", "doubt", domain=_TEXT_NONEMPTY.format(c="doubt")),

    # ---- a DCML score source's annotations (dcml_programme.md S2): given facts of the file,
    # only ever on a movement whose file is in the DCML family.
    _r("tScoreMeasure", "movement", domain=_DCML_MOVEMENT),
    _r("tScoreMeasure", "part", domain="x.part >= 1"),
    _r("tScoreMeasure", "mc", domain="x.mc >= 1"),
    _r("tScoreMeasure", "at_tick", domain="x.at_tick >= 0"),
    _r("tScoreMeasure", "next", domain=_TEXT_NONEMPTY.format(c="next")),
    _r("tScoreChord", "movement", domain=_DCML_MOVEMENT),
    _r("tScoreChord", "at_tick", domain="x.at_tick >= 0"),
    _r("tScoreChord", "seq", domain="x.seq >= 0"),
    _r("tScoreChord", "key_pc", domain=_PITCH_CLASS.format(c="key_pc")),
    _r("tScoreChord", "key_minor", domain="x.key_minor IN (0,1)"),
    _r("tScoreChord", "root_pc", domain=_PITCH_CLASS.format(c="root_pc")),
    _r("tScoreChord", "bass_pc", domain=_PITCH_CLASS.format(c="bass_pc")),
    _r("tScoreChord", "chord_type", domain=_TEXT_NONEMPTY.format(c="chord_type")),
    _r("tScoreChord", "label", domain=_TEXT_NONEMPTY.format(c="label")),
    _r("tScoreMark", "movement", domain=_DCML_MOVEMENT),
    _r("tScoreMark", "at_tick", domain="x.at_tick >= 0"),
    _r("tScoreMark", "seq", domain="x.seq >= 0"),
    _r("tScoreMark", "kind", domain="x.kind IN ('cadence', 'phrase')"),
    _r("tScoreMark", "value", domain=_TEXT_NONEMPTY.format(c="value")),
    _r("tScoreMark", "key_pc", domain=_PITCH_CLASS.format(c="key_pc")),
    _r("tScoreMark", "key_minor", domain="x.key_minor IN (0,1)"),
    _r("tScoreMark", "label", domain=_TEXT_NONEMPTY.format(c="label")),
)

# ---- the decoration layer (phase 8) ------------------------------------------------
#
# Declared SEPARATELY because the layer is separately invocable: a canonical DB is a legal
# artefact both before and after the pass, so the coverage clause has to compare against
# whichever schema is actually present. Mixing these into RULES would make certify demand
# decoration of an undecorated corpus and, worse, would make it silently stop demanding
# these rules if the tables were dropped.
#
# Two licences here cannot be phrased in SQL at all and say so:
#   * `degree`/`inflection` are withheld when the movement's WORK states no one clean
#     major/minor catalogue key -- a regex over an engraved key name, which invariant 13
#     evaluates through the pass's own `parse_key` predicate instead.
#   * the three melodic fields are withheld on a stream's last note, which is a fact about
#     onset ORDER, not about the row; invariant 13 recounts it.
# Their licences are therefore _UNMEASURED here, and each is gated exactly once, there.
_LINE_END = _UNMEASURED      # withheld at a stream's last note -- gated by invariant 13
_NO_METRE = "EXISTS (SELECT 1 FROM tNote n WHERE n.ID = x.note_id AND n.beat IS NULL)"
# The stream is a FOREIGN KEY now, not a '<track>:<channel>' label (E5/E6).
# A GLOB could only ever check the label's SHAPE; this checks that the row
# names a real actuator, which is what the label was standing in for.
_STREAM = 'EXISTS (SELECT 1 FROM tActuator a WHERE a.ID = x."{c}")'
_NO_BARS = """
NOT EXISTS (SELECT 1 FROM tNote n JOIN tActuator a ON a.ID = n.actuator
            WHERE a.movement = x.movement AND n.bar IS NOT NULL)
"""
_MOVEMENT_FK = "EXISTS (SELECT 1 FROM tMovement m WHERE m.ID = x.movement)"
_DERIVATION_FK = "EXISTS (SELECT 1 FROM tDerivation d WHERE d.ID = x.derivation)"
_MIDI = "x.\"{c}\" BETWEEN 0 AND 127"

DECO_RULES: tuple[FieldRule, ...] = (
    # ---- tNoteDeco: one row per sounding note
    _r("tNoteDeco", "note_id",
       domain="EXISTS (SELECT 1 FROM tNote n WHERE n.ID = x.note_id)"),
    _r("tNoteDeco", "movement", domain=_MOVEMENT_FK),
    _r("tNoteDeco", "actuator", domain=_STREAM.format(c="actuator")),
    _r("tNoteDeco", "mel_interval", licence=_LINE_END),
    _r("tNoteDeco", "leap_or_step", licence=_LINE_END,
       domain="x.leap_or_step IN ('step','leap')"),
    _r("tNoteDeco", "contour", licence=_LINE_END,
       domain="x.contour IN ('up','down','same')"),
    _r("tNoteDeco", "mel_doubt", domain="x.mel_doubt IN (0,1)"),
    # The four weights beat_strength can take (decorate_music.beat_strength): downbeat,
    # secondary strong beat, other on-beat, off-beat subdivision. A fifth value would mean
    # the metric vocabulary changed without this rule noticing.
    _r("tNoteDeco", "beat_strength", licence=_NO_METRE,
       domain="x.beat_strength IN (0.25, 0.5, 0.75, 1.0)"),
    _r("tNoteDeco", "on_beat", licence=_NO_METRE, domain="x.on_beat IN (0,1)"),
    _r("tNoteDeco", "degree", licence=_UNMEASURED, domain="x.degree BETWEEN 1 AND 7"),
    _r("tNoteDeco", "inflection", licence=_UNMEASURED,
       domain="x.inflection BETWEEN -1 AND 1"),
    _r("tNoteDeco", "pitch_class", domain="x.pitch_class BETWEEN 0 AND 11"),
    _r("tNoteDeco", "derivation", domain=_DERIVATION_FK),
    # ---- tSlice: the sonority substrate
    _r("tSlice", "ID", domain="x.ID > 0"),
    _r("tSlice", "movement", domain=_MOVEMENT_FK),
    _r("tSlice", "offset", domain="x.offset >= 0"),
    _r("tSlice", "pitchset", domain="x.pitchset <> ''"),
    _r("tSlice", "bass_pc", domain="x.bass_pc BETWEEN 0 AND 11"),
    _r("tSlice", "n_sounding", domain="x.n_sounding >= 1"),
    _r("tSlice", "derivation", domain=_DERIVATION_FK),
    # ---- tVertical: stream-pair intervals. hi is the higher pitch, so semitones >= 0;
    # a pair is two DISTINCT streams.
    _r("tVertical", "ID", domain="x.ID > 0"),
    _r("tVertical", "movement", domain=_MOVEMENT_FK),
    _r("tVertical", "offset", domain="x.offset >= 0"),
    _r("tVertical", "actuator_hi",
       domain=_STREAM.format(c="actuator_hi") + " AND x.actuator_hi <> x.actuator_lo"),
    _r("tVertical", "actuator_lo", domain=_STREAM.format(c="actuator_lo")),
    _r("tVertical", "semitones", domain="x.semitones >= 0"),
    _r("tVertical", "interval_class", domain="x.interval_class BETWEEN 0 AND 6"),
    _r("tVertical", "consonance",
       domain="x.consonance IN ('perfect','imperfect','dissonant')"),
    _r("tVertical", "derivation", domain=_DERIVATION_FK),
    # ---- tMotion: parallel motion is NOT a value -- `_classify` distinguishes only
    # direction (similar/contrary/oblique) and parallel is a subtype of similar. `static`
    # is classified and then dropped, so it may not appear either.
    _r("tMotion", "ID", domain="x.ID > 0"),
    _r("tMotion", "movement", domain=_MOVEMENT_FK),
    _r("tMotion", "offset", domain="x.offset >= 0"),
    _r("tMotion", "actuator_a",
       domain=_STREAM.format(c="actuator_a") + " AND x.actuator_a < x.actuator_b"),
    _r("tMotion", "actuator_b", domain=_STREAM.format(c="actuator_b")),
    _r("tMotion", "motion", domain="x.motion IN ('similar','contrary','oblique')"),
    _r("tMotion", "into_perfect", domain="x.into_perfect IN (0,1)"),
    _r("tMotion", "derivation", domain=_DERIVATION_FK),
    # ---- tStreamSpan: ambitus is the realised span, tessitura the central band INSIDE it
    # (vocabulary S6) -- a tessitura outside its own ambitus is a quantile bug.
    _r("tStreamSpan", "movement", domain=_MOVEMENT_FK),
    _r("tStreamSpan", "actuator", domain=_STREAM.format(c="actuator")),
    _r("tStreamSpan", "ambitus_lo",
       domain=_MIDI.format(c="ambitus_lo") + " AND x.ambitus_lo <= x.ambitus_hi"),
    _r("tStreamSpan", "ambitus_hi", domain=_MIDI.format(c="ambitus_hi")),
    _r("tStreamSpan", "tessitura_lo",
       domain=_MIDI.format(c="tessitura_lo") + " AND x.tessitura_lo <= x.tessitura_hi "
              "AND x.tessitura_lo >= x.ambitus_lo"),
    _r("tStreamSpan", "tessitura_hi",
       domain=_MIDI.format(c="tessitura_hi") + " AND x.tessitura_hi <= x.ambitus_hi"),
    _r("tStreamSpan", "register", domain="x.register IN ('low','middle','high')"),
    _r("tStreamSpan", "derivation", domain=_DERIVATION_FK),
    # ---- tMovementMetric: span_bars is the one withheld field (no trusted metre)
    _r("tMovementMetric", "movement", domain=_MOVEMENT_FK),
    _r("tMovementMetric", "n_notes", domain="x.n_notes >= 1"),
    _r("tMovementMetric", "span_bars", licence=_NO_BARS, domain="x.span_bars >= 1"),
    _r("tMovementMetric", "note_density", domain="x.note_density > 0"),
    _r("tMovementMetric", "harmonic_density", domain="x.harmonic_density > 0"),
    _r("tMovementMetric", "derivation", domain=_DERIVATION_FK),
    # ---- tDurHist
    _r("tDurHist", "movement", domain=_MOVEMENT_FK),
    _r("tDurHist", "actuator", domain=_STREAM.format(c="actuator")),
    _r("tDurHist", "dur", domain="x.dur > 0"),
    _r("tDurHist", "count", domain="x.count >= 1"),
    _r("tDurHist", "derivation", domain=_DERIVATION_FK),
    # ---- tFigureShape: the geometric shape vocabulary of `decorate_figures._shape`
    _r("tFigureShape", "ID", domain="x.ID > 0"),
    _r("tFigureShape", "movement", domain=_MOVEMENT_FK),
    _r("tFigureShape", "actuator", domain=_STREAM.format(c="actuator")),
    _r("tFigureShape", "off_lo", domain="x.off_lo >= 0"),
    _r("tFigureShape", "off_hi", domain="x.off_hi > x.off_lo"),
    _r("tFigureShape", "shape",
       domain="x.shape IN ('hold','scale','neighbour','walk','arpeggio','leap')"),
    _r("tFigureShape", "derivation", domain=_DERIVATION_FK),
    # ---- tSequenceCand: a real transposition (0 is a literal repeat, not a sequence); the
    # period may be 0 where the repeated unit sits inside one chord, so it is only >= 0.
    _r("tSequenceCand", "ID", domain="x.ID > 0"),
    _r("tSequenceCand", "movement", domain=_MOVEMENT_FK),
    _r("tSequenceCand", "actuator", domain=_STREAM.format(c="actuator")),
    _r("tSequenceCand", "off_lo", domain="x.off_lo >= 0"),
    _r("tSequenceCand", "off_hi", domain="x.off_hi > x.off_lo"),
    _r("tSequenceCand", "transposition", domain="x.transposition <> 0"),
    _r("tSequenceCand", "period", domain="x.period >= 0"),
    _r("tSequenceCand", "derivation", domain=_DERIVATION_FK),
)


# ---- the Tier-2 interpretation layer (phase 9) --------------------------------------
#
# Declared separately from DECO_RULES for the same reason DECO_RULES is separate from RULES: the
# layer is separately invocable, so a canonical DB is legal with Tier 1 and without Tier 2, and
# the coverage clause must compare against whichever schema is present.
#
# Tier 2 is CALIBRATED, so almost every licence here is either NEVER (the row exists, so its own
# label exists) or a withheld upstream layer. What is NOT checked here is any particular label --
# that is invariant 14's business, and demanding a label would fail on every recalibration (E008).
_CONF01 = "x.\"{c}\" BETWEEN 0 AND 1"
_PC = "x.\"{c}\" BETWEEN 0 AND 11"
_NONEMPTY = "x.\"{c}\" <> ''"
# The local key/degree/inflection are withheld together when the note's bar falls in no key area
# -- which happens when the corpus refused the movement's metre, so there is no bar at all. Not
# expressible as a predicate on the row; gated by invariant 14's cascade check instead.
_NO_LOCAL_KEY = _UNMEASURED


def _in(column: str, values) -> str:
    """`column IN (...)` built FROM the vocabulary the code itself uses.

    Spelling the values out again in SQL is how a domain rule drifts from the classifier it is
    meant to gate: the set moves, the rule keeps passing, and the gate silently stops gating.
    """
    listed = ", ".join(f"'{v}'" for v in sorted(values))
    return f"x.\"{column}\" IN ({listed})"


INTERPRET_RULES: tuple[FieldRule, ...] = (
    # ---- T1 key areas. `confidence` here is a correlation MARGIN, not a 0..1 probability: it
    # can exceed 1 when one key wins decisively, so the domain is >= 0 and no more.
    _r("tKeyArea", "ID", domain="x.ID > 0"),
    _r("tKeyArea", "movement", domain=_MOVEMENT_FK),
    _r("tKeyArea", "bar_lo", domain="x.bar_lo >= 1 AND x.bar_lo <= x.bar_hi"),
    _r("tKeyArea", "bar_hi", domain="x.bar_hi >= 1"),
    _r("tKeyArea", "key", domain=_NONEMPTY.format(c="key")),
    _r("tKeyArea", "mode", domain=_in("mode", ("major", "minor"))),
    # `dcml`: transcribed from an expert score's labels (dcml_programme.md S2, ruling R3).
    _r("tKeyArea", "method", domain=_in("method", ("detected", "anchored", SCORE_METHOD))),
    _r("tKeyArea", "confidence", domain="x.confidence >= 0"),
    _r("tKeyArea", "run_date", domain=_NONEMPTY.format(c="run_date")),
    # ---- T2 harmony
    _r("tHarmony", "ID", domain="x.ID > 0"),
    _r("tHarmony", "movement", domain=_MOVEMENT_FK),
    _r("tHarmony", "onset", domain="x.onset >= 0"),
    _r("tHarmony", "span", domain="x.span >= 0"),
    _r("tHarmony", "local_key", domain=_NONEMPTY.format(c="local_key")),
    _r("tHarmony", "root_pc", domain=_PC.format(c="root_pc")),
    _r("tHarmony", "quality", domain=_in("quality", _CHORD_QUALITIES)),
    _r("tHarmony", "inversion", domain="x.inversion BETWEEN 0 AND 3"),
    _r("tHarmony", "bass_pc", domain=_PC.format(c="bass_pc")),
    _r("tHarmony", "function", domain=_in("function", _FUNCTIONS)),
    _r("tHarmony", "method", domain=_NONEMPTY.format(c="method")),
    _r("tHarmony", "confidence", domain=_CONF01.format(c="confidence")),
    _r("tHarmony", "run_date", domain=_NONEMPTY.format(c="run_date")),
    # ---- T3 roles
    _r("tNoteRole", "note_id",
       domain="EXISTS (SELECT 1 FROM tNote n WHERE n.ID = x.note_id)"),
    _r("tNoteRole", "movement", domain=_MOVEMENT_FK),
    _r("tNoteRole", "role", domain=_in("role", _ROLES)),
    _r("tNoteRole", "confidence", domain=_CONF01.format(c="confidence")),
    _r("tNoteRole", "flagged", domain="x.flagged IN (0,1)"),
    _r("tNoteRole", "local_key", licence=_NO_LOCAL_KEY,
       domain=_NONEMPTY.format(c="local_key")),
    _r("tNoteRole", "local_degree", licence=_NO_LOCAL_KEY,
       domain="x.local_degree BETWEEN 1 AND 7"),
    _r("tNoteRole", "local_inflection", licence=_NO_LOCAL_KEY,
       domain="x.local_inflection BETWEEN -1 AND 1"),
    _r("tNoteRole", "method", domain=_NONEMPTY.format(c="method")),
    _r("tNoteRole", "run_date", domain=_NONEMPTY.format(c="run_date")),
    # ---- T4 cadences + sections
    _r("tCadence", "ID", domain="x.ID > 0"),
    _r("tCadence", "movement", domain=_MOVEMENT_FK),
    _r("tCadence", "bar", domain="x.bar >= 1"),
    _r("tCadence", "onset", domain="x.onset >= 0"),
    _r("tCadence", "type", domain=_in("type", _CADENCE_TYPES)),
    _r("tCadence", "strength", domain="x.strength BETWEEN 0 AND 5"),
    _r("tCadence", "is_final", domain="x.is_final IN (0,1)"),
    _r("tCadence", "key", domain=_NONEMPTY.format(c="key")),
    _r("tCadence", "method", domain=_NONEMPTY.format(c="method")),
    _r("tCadence", "confidence", domain=_CONF01.format(c="confidence")),
    _r("tCadence", "run_date", domain=_NONEMPTY.format(c="run_date")),
    _r("tSection", "ID", domain="x.ID > 0"),
    _r("tSection", "movement", domain=_MOVEMENT_FK),
    _r("tSection", "phase", domain=_in("phase", ("exordium", "body", "conclusion"))),
    _r("tSection", "bar_lo", domain="x.bar_lo >= 1 AND x.bar_lo <= x.bar_hi"),
    _r("tSection", "bar_hi", domain="x.bar_hi >= 1"),
    _r("tSection", "kind", domain=_NONEMPTY.format(c="kind")),
    _r("tSection", "method", domain=_NONEMPTY.format(c="method")),
    _r("tSection", "confidence", domain=_CONF01.format(c="confidence")),
    _r("tSection", "run_date", domain=_NONEMPTY.format(c="run_date")),
    # ---- T5 vocabulary
    _r("tCell", "ID", domain="x.ID > 0"),
    _r("tCell", "n", domain="x.n >= 1"),
    _r("tCell", "intervals", domain=_NONEMPTY.format(c="intervals")),
    _r("tCell", "df", domain="x.df >= 1 AND x.df <= x.tf"),
    _r("tCell", "tf", domain="x.tf >= 1"),
    _r("tCell", "idf", domain="x.idf >= 0"),
    _r("tCell", "label", domain=_in("label", ("genre-general", "distinctive"))),
    _r("tCell", "method", domain=_NONEMPTY.format(c="method")),
    _r("tCell", "run_date", domain=_NONEMPTY.format(c="run_date")),
    _r("tCellOccurrence", "ID", domain="x.ID > 0"),
    _r("tCellOccurrence", "cell",
       domain="EXISTS (SELECT 1 FROM tCell c WHERE c.ID = x.cell)"),
    _r("tCellOccurrence", "movement", domain=_MOVEMENT_FK),
    _r("tCellOccurrence", "actuator", domain=_STREAM.format(c="actuator")),
    _r("tCellOccurrence", "off_lo", domain="x.off_lo >= 0"),
    _r("tCellOccurrence", "off_hi", domain="x.off_hi >= x.off_lo"),
    _r("tCellOccurrence", "method", domain=_NONEMPTY.format(c="method")),
    _r("tCellOccurrence", "run_date", domain=_NONEMPTY.format(c="run_date")),
    _r("tTheme", "ID", domain="x.ID > 0"),
    _r("tTheme", "movement", domain=_MOVEMENT_FK),
    # NULL on exactly the movement-scoped roles: an episode is the head's absence from the WHOLE
    # texture, so it has no stream. The licence PERMITS the NULL there; invariant 14 REQUIRES it
    # there, so the pair leaves no third state riding on an absence (#0203).
    _r("tTheme", "actuator", licence=_in("role", _MOVEMENT_ROLES),
       domain=_STREAM.format(c="actuator")),
    _r("tTheme", "off_lo", domain="x.off_lo >= 0"),
    _r("tTheme", "off_hi", domain="x.off_hi >= x.off_lo"),
    _r("tTheme", "role", domain=_in("role", _THEME_ROLES)),
    _r("tTheme", "ref_lo", domain="x.ref_lo >= 0"),
    _r("tTheme", "ref_hi", domain="x.ref_hi >= x.ref_lo"),
    _r("tTheme", "method", domain=_NONEMPTY.format(c="method")),
    _r("tTheme", "confidence", domain=_CONF01.format(c="confidence")),
    _r("tTheme", "run_date", domain=_NONEMPTY.format(c="run_date")),
    # ---- T6 classification. `occasion` is NULL where neither the movement title nor the
    # catalogue genre names a form -- a real absence (403 movements carry no title at all), and
    # not expressible as a predicate on this row.
    _r("tMovementClass", "movement", domain=_MOVEMENT_FK),
    _r("tMovementClass", "form_type", domain=_in("form_type", FORM_VOCABULARY)),
    _r("tMovementClass", "form_conf", domain=_CONF01.format(c="form_conf")),
    _r("tMovementClass", "idiom", domain=_in("idiom", IDIOM_VOCABULARY)),
    _r("tMovementClass", "idiom_conf", domain=_CONF01.format(c="idiom_conf")),
    _r("tMovementClass", "texture", domain=_in("texture", TEXTURE_VOCABULARY)),
    _r("tMovementClass", "texture_conf", domain=_CONF01.format(c="texture_conf")),
    _r("tMovementClass", "confidence", domain=_CONF01.format(c="confidence")),
    _r("tMovementClass", "occasion", licence=_UNMEASURED,
       domain=_NONEMPTY.format(c="occasion")),
    _r("tMovementClass", "method", domain=_NONEMPTY.format(c="method")),
    _r("tMovementClass", "run_date", domain=_NONEMPTY.format(c="run_date")),
)


def check_fields(conn: sqlite3.Connection) -> tuple[list[Violation], list[str]]:
    # Declared per PRESENT table, not per layer: a half-dropped layer must still have its
    # survivors checked (and its casualties reported undeclared by the coverage clause)
    # rather than crash the gate on the first missing table. Invariants 13/14 are what name a
    # layer incomplete; invariant 11 stays a statement about the columns that exist.
    present = present_tables(conn) | interpret_present(conn)
    rules = RULES + tuple(r for r in DECO_RULES + INTERPRET_RULES if r.table in present)
    found = list(_check_coverage(conn, rules=rules))
    for rule in rules:
        found += _check_rule(conn, rule=rule)
    licensed = sum(1 for r in rules if r.licence is not NEVER)
    stubs = int(conn.execute(
        "SELECT COUNT(*) FROM tWork WHERE title = ''").fetchone()[0])
    layered = ", ".join(
        f"{sum(1 for r in rules if r.table in tables)} {label}"
        for label, tables in (("core", {r.table for r in RULES}),
                              ("decoration", set(DECO_TABLES)),
                              ("Tier-2", set(INTERPRET_TABLES))))
    return found, [f"field rules: {len(rules)} columns declared ({layered}), "
                   f"{len(rules) - licensed} must never be NULL, "
                   f"{licensed} NULL-licensed",
                   f"untitled catalogue stubs (legal -- the invariant that once forbade them was retired with tEncoding): {stubs}"]


def _check_coverage(conn: sqlite3.Connection, *,
                    rules: tuple[FieldRule, ...]) -> list[Violation]:
    """The declared column set must BE the schema's -- no additions, no removals."""
    live: set[tuple[str, str]] = {
        (str(t[0]), str(c[1]))
        for t in conn.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'").fetchall()
        for c in conn.execute(f"PRAGMA table_info({t[0]})").fetchall()}
    declared = {(r.table, r.column) for r in rules}
    found = [Violation(invariant=11, subject=f"{t}.{c}", message=(
        "exists in the schema but has no field rule -- every column must declare "
        "when it may be NULL and what values it admits, or 'every field is checked' "
        "is false the moment a column is added"))
        for t, c in sorted(live - declared)]
    found += [Violation(invariant=11, subject=f"{t}.{c}", message=(
        "has a field rule but no longer exists in the schema -- the rule table has "
        "drifted from the DDL"))
        for t, c in sorted(declared - live)]
    return found


def _check_rule(conn: sqlite3.Connection, *, rule: FieldRule) -> list[Violation]:
    found: list[Violation] = []
    subject = f"{rule.table}.{rule.column}"
    quoted = f'x."{rule.column}"'
    if rule.licence is NEVER:
        bad = _count(conn, rule.table, f"{quoted} IS NULL")
        if bad:
            found.append(Violation(invariant=11, subject=subject, message=(
                f"is NULL on {bad} row(s) but is declared NEVER-NULL: a finished "
                f"corpus fills it, so a NULL here is an unwritten value, not an "
                f"absent fact")))
    else:
        bad = _count(conn, rule.table, f"{quoted} IS NULL AND NOT ({rule.licence})")
        if bad:
            found.append(Violation(invariant=11, subject=subject, message=(
                f"is NULL on {bad} row(s) that its licence does not cover -- a NULL "
                f"must be an absent FACT with a stated reason, never a gap")))
    if rule.domain is not None:
        bad = _count(conn, rule.table,
                     f"{quoted} IS NOT NULL AND NOT ({rule.domain})")
        if bad:
            found.append(Violation(invariant=11, subject=subject, message=(
                f"holds {bad} value(s) outside its declared domain: {rule.domain}")))
    return found


def _count(conn: sqlite3.Connection, table: str, predicate: str) -> int:
    return int(conn.execute(
        f"SELECT COUNT(*) FROM {table} x WHERE {predicate}").fetchone()[0])
