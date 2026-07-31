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

from corpus.tools.canonical.certify_types import Violation
from corpus.tools.canonical.decorate_schema import DECO_TABLES, present_tables
from corpus.tools.canonical.interpret_cadence import TYPES as _CADENCE_TYPES
from corpus.tools.canonical.interpret_chords import QUALITIES as _CHORD_QUALITIES
from corpus.tools.canonical.interpret_class import (FORM_VOCABULARY, IDIOM_VOCABULARY,
                                                    TEXTURE_VOCABULARY)
from corpus.tools.canonical.interpret_harmony import FUNCTIONS as _FUNCTIONS
from corpus.tools.canonical.interpret_nct import ROLES as _ROLES
from corpus.tools.canonical.interpret_schema import INTERPRET_TABLES
from corpus.tools.canonical.interpret_schema import present_tables as interpret_present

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


# A note's bar/beat may be absent only where the metre could not be established --
# which is exactly what metre_reliable records, so the two must agree.
_NO_RELIABLE_METRE = """
NOT EXISTS (SELECT 1 FROM tEncoding e JOIN tTrack t ON t.source = e.source
            WHERE t.ID = x.track AND x.onset_tick >= e.tick_lo
              AND x.onset_tick < e.tick_hi AND e.metre_reliable = 1)
"""
_UNMEASURED = "1 = 1"        # legitimately unknown: catalogue gaps, unmeasurable facts
_TEXT_NONEMPTY = "x.\"{c}\" <> ''"

RULES: tuple[FieldRule, ...] = (
    # ---- tWork: catalogue facts. Some are genuinely unknown; identity never is.
    _r("tWork", "ID", domain="x.ID > 0"),
    _r("tWork", "catalog", domain="x.catalog <> ''"),
    _r("tWork", "catalog_number", domain="x.catalog_number <> ''"),
    _r("tWork", "variant"),
    # A CATALOGUE STUB -- an entry whose row is blank but for its number -- may have no
    # title; BWV 231, 244a and 1071 are the three, and all carry 0 movements. Inventing
    # a title to satisfy the check would be the S10.2 laundering sin. A title missing
    # from a work that DOES carry catalogue data stays a violation, which is the case
    # a blanking bug would produce.
    _r("tWork", "title", domain=("x.title <> '' OR (x.work_key IS NULL "
                                 "AND x.scoring IS NULL AND x.composed IS NULL)")),
    _r("tWork", "work_key", licence=_UNMEASURED),
    _r("tWork", "scoring", licence=_UNMEASURED),
    _r("tWork", "composed", licence=_UNMEASURED),
    _r("tWork", "catalog_row", licence=_UNMEASURED, domain="x.catalog_row > 0"),
    # ---- tDerivation
    _r("tDerivation", "ID", domain="x.ID > 0"),
    _r("tDerivation", "pass", domain="x.pass <> ''"),
    _r("tDerivation", "version", domain="x.version <> ''"),
    _r("tDerivation", "ran_at", domain="x.ran_at <> ''"),
    # ---- tMovement
    _r("tMovement", "ID", domain="x.ID > 0"),
    _r("tMovement", "work", domain="EXISTS (SELECT 1 FROM tWork w WHERE w.ID = x.work)"),
    _r("tMovement", "ordinal", domain="x.ordinal >= 1"),
    _r("tMovement", "title"),
    _r("tMovement", "boundary_authority",
       domain="x.boundary_authority IN ('filename','midi_marker','catalogue','operator')"),
    _r("tMovement", "boundary_confidence",
       domain="x.boundary_confidence >= 0 AND x.boundary_confidence <= 1"),
    _r("tMovement", "derivation",
       domain="EXISTS (SELECT 1 FROM tDerivation d WHERE d.ID = x.derivation)"),
    # ---- tSource
    _r("tSource", "ID", domain="x.ID > 0"),
    _r("tSource", "path", domain="x.path <> ''"),
    _r("tSource", "sha256", domain="length(x.sha256) = 64"),
    _r("tSource", "ppq", domain="x.ppq > 0"),
    _r("tSource", "midi_format", domain="x.midi_format IN (0,1,2)"),
    _r("tSource", "imported", domain="x.imported <> ''"),
    # ---- tSegmentReject
    _r("tSegmentReject", "source",
       domain="EXISTS (SELECT 1 FROM tSource s WHERE s.ID = x.source)"),
    _r("tSegmentReject", "kind",
       domain="x.kind IN ('unidentified','unsegmented','empty_windows')"),
    _r("tSegmentReject", "detail", domain="x.detail <> ''"),
    _r("tSegmentReject", "stamp",
       domain="EXISTS (SELECT 1 FROM tDerivation d WHERE d.ID = x.stamp)"),
    # ---- tTrack
    _r("tTrack", "ID", domain="x.ID > 0"),
    _r("tTrack", "source",
       domain="EXISTS (SELECT 1 FROM tSource s WHERE s.ID = x.source)"),
    _r("tTrack", "number", domain="x.number >= 0"),
    _r("tTrack", "name"),                       # '' is legal: a chunk may be unnamed
    _r("tTrack", "junk_reason", licence="1 = 1",  # NULL = the chunk sounds
       domain="x.junk_reason IN ('no_notes','meta_only')"),
    _r("tTrack", "derivation",
       domain="EXISTS (SELECT 1 FROM tDerivation d WHERE d.ID = x.derivation)"),
    # ---- tEncoding: the quality vector is filled by phase 5 on EVERY encoding
    _r("tEncoding", "ID", domain="x.ID > 0"),
    _r("tEncoding", "movement",
       domain="EXISTS (SELECT 1 FROM tMovement m WHERE m.ID = x.movement)"),
    _r("tEncoding", "source",
       domain="EXISTS (SELECT 1 FROM tSource s WHERE s.ID = x.source)"),
    _r("tEncoding", "tick_lo", domain="x.tick_lo >= 0 AND x.tick_lo < x.tick_hi"),
    _r("tEncoding", "tick_hi", domain="x.tick_hi > x.tick_lo"),
    _r("tEncoding", "tracks", domain="x.tracks >= 1"),
    # 16 is the MIDI channel space; a movement cannot sound on more distinct channels
    # than exist, and one that sounds at all uses at least one.
    _r("tEncoding", "channels", domain="x.channels >= 1 AND x.channels <= 16"),
    _r("tEncoding", "notes", domain="x.notes >= 1"),
    _r("tEncoding", "junk_notes",
       domain="x.junk_notes >= 0 AND x.junk_notes <= x.notes"),
    _r("tEncoding", "is_junk", domain="x.is_junk IN (0,1)"),
    _r("tEncoding", "onsets_displaced",
       domain="x.onsets_displaced >= 0 AND x.onsets_displaced <= x.notes"),
    _r("tEncoding", "duration_doubt",
       domain="x.duration_doubt >= 0 AND x.duration_doubt <= x.notes"),
    _r("tEncoding", "grid_class", domain="x.grid_class IN ('coarse','fine','flagged')"),
    _r("tEncoding", "gate_constant",
       licence="1 = 1",                        # NULL = no consecutive pair to measure
       domain="x.gate_constant >= -1"),
    _r("tEncoding", "tempo_events", domain="x.tempo_events >= 0"),
    _r("tEncoding", "onset_dispersion", domain="x.onset_dispersion >= 0"),
    _r("tEncoding", "metre_reliable", domain="x.metre_reliable IN (0,1)"),
    _r("tEncoding", "nonbinary_durations",
       domain="x.nonbinary_durations >= 0 AND x.nonbinary_durations <= x.notes"),
    _r("tEncoding", "quality_stamp",
       domain="EXISTS (SELECT 1 FROM tDerivation d WHERE d.ID = x.quality_stamp)"),
    _r("tEncoding", "is_canonical", domain="x.is_canonical IN (0,1)"),
    _r("tEncoding", "canonical_reason", licence="x.is_canonical = 0",
       domain="x.canonical_reason <> ''"),
    _r("tEncoding", "canonical_stamp", licence="x.is_canonical = 0",
       domain="EXISTS (SELECT 1 FROM tDerivation d WHERE d.ID = x.canonical_stamp)"),
    # ---- tNote
    _r("tNote", "ID", domain="x.ID > 0"),
    _r("tNote", "track",
       domain="EXISTS (SELECT 1 FROM tTrack t WHERE t.ID = x.track)"),
    _r("tNote", "midiNote", domain="x.midiNote BETWEEN 0 AND 127"),
    _r("tNote", "channel", domain="x.channel BETWEEN 0 AND 15"),
    _r("tNote", "velocity", domain="x.velocity BETWEEN 1 AND 127"),
    _r("tNote", "onset_tick", domain="x.onset_tick >= 0"),
    _r("tNote", "release_tick", domain="x.release_tick >= x.onset_tick"),
    _r("tNote", "rawOffset", domain="x.rawOffset >= 0"),
    _r("tNote", "Offset", domain="x.Offset >= 0"),
    _r("tNote", "Duration", domain="x.Duration > 0"),
    _r("tNote", "bar", licence=_NO_RELIABLE_METRE, domain="x.bar >= 1"),
    _r("tNote", "beat", licence=_NO_RELIABLE_METRE, domain="x.beat >= 1"),
    _r("tNote", "durationDoubt", domain="x.durationDoubt IN (0,1)"),
    _r("tNote", "derivation",
       domain="EXISTS (SELECT 1 FROM tDerivation d WHERE d.ID = x.derivation)"),
    _r("tNote", "quantise_stamp",
       domain="EXISTS (SELECT 1 FROM tDerivation d WHERE d.ID = x.quantise_stamp)"),
    # ---- the sparse note relations
    _r("tNoteJunk", "note",
       domain="EXISTS (SELECT 1 FROM tNote n WHERE n.ID = x.note)"),
    _r("tNoteJunk", "reason",
       domain="x.reason IN ('zero_duration','percussion','out_of_range')"),
    _r("tNoteReleaseDoubt", "note",
       domain="EXISTS (SELECT 1 FROM tNote n WHERE n.ID = x.note)"),
    _r("tNoteReleaseDoubt", "doubt",
       domain="x.doubt IN ('overlap_truncated','hanging')"),
    # ---- per-chunk event streams
    _r("tTimeSignature", "track",
       domain="EXISTS (SELECT 1 FROM tTrack t WHERE t.ID = x.track)"),
    _r("tTimeSignature", "seq", domain="x.seq >= 0"),
    _r("tTimeSignature", "at_tick", domain="x.at_tick >= 0"),
    _r("tTimeSignature", "num", domain="x.num >= 1"),
    _r("tTimeSignature", "den", domain="x.den >= 1"),
    _r("tTempo", "track",
       domain="EXISTS (SELECT 1 FROM tTrack t WHERE t.ID = x.track)"),
    _r("tTempo", "seq", domain="x.seq >= 0"),
    _r("tTempo", "at_tick", domain="x.at_tick >= 0"),
    _r("tTempo", "usec_per_quarter", domain="x.usec_per_quarter > 0"),
    _r("tKeySignature", "track",
       domain="EXISTS (SELECT 1 FROM tTrack t WHERE t.ID = x.track)"),
    _r("tKeySignature", "seq", domain="x.seq >= 0"),
    _r("tKeySignature", "at_tick", domain="x.at_tick >= 0"),
    _r("tKeySignature", "key", domain="x.key <> ''"),
    _r("tEvent", "track",
       domain="EXISTS (SELECT 1 FROM tTrack t WHERE t.ID = x.track)"),
    _r("tEvent", "seq", domain="x.seq >= 0"),
    _r("tEvent", "at_tick", domain="x.at_tick >= 0"),
    _r("tEvent", "kind", domain="x.kind <> ''"),
    _r("tEvent", "channel", licence="1 = 1", domain="x.channel BETWEEN 0 AND 15"),
    _r("tEvent", "num", licence="1 = 1"),
    _r("tEvent", "num2", licence="1 = 1"),
    _r("tEvent", "text", licence="1 = 1"),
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
_STREAM = "x.\"{c}\" GLOB '[0-9]*:[0-9]*'"
_NO_BARS = """
NOT EXISTS (SELECT 1 FROM tEncoding e JOIN tTrack t ON t.source = e.source
            JOIN tNote n ON n.track = t.ID
                        AND n.onset_tick >= e.tick_lo AND n.onset_tick < e.tick_hi
            WHERE e.movement = x.movement AND e.is_canonical = 1 AND n.bar IS NOT NULL)
"""
_MOVEMENT_FK = "EXISTS (SELECT 1 FROM tMovement m WHERE m.ID = x.movement)"
_DERIVATION_FK = "EXISTS (SELECT 1 FROM tDerivation d WHERE d.ID = x.derivation)"
_MIDI = "x.\"{c}\" BETWEEN 0 AND 127"

DECO_RULES: tuple[FieldRule, ...] = (
    # ---- tNoteDeco: one row per sounding note
    _r("tNoteDeco", "note_id",
       domain="EXISTS (SELECT 1 FROM tNote n WHERE n.ID = x.note_id)"),
    _r("tNoteDeco", "movement", domain=_MOVEMENT_FK),
    _r("tNoteDeco", "stream", domain=_STREAM.format(c="stream")),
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
    _r("tVertical", "stream_hi",
       domain=_STREAM.format(c="stream_hi") + " AND x.stream_hi <> x.stream_lo"),
    _r("tVertical", "stream_lo", domain=_STREAM.format(c="stream_lo")),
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
    _r("tMotion", "stream_pair",
       domain="x.stream_pair GLOB '[0-9]*:[0-9]*-[0-9]*:[0-9]*'"),
    _r("tMotion", "motion", domain="x.motion IN ('similar','contrary','oblique')"),
    _r("tMotion", "into_perfect", domain="x.into_perfect IN (0,1)"),
    _r("tMotion", "derivation", domain=_DERIVATION_FK),
    # ---- tStreamSpan: ambitus is the realised span, tessitura the central band INSIDE it
    # (vocabulary S6) -- a tessitura outside its own ambitus is a quantile bug.
    _r("tStreamSpan", "movement", domain=_MOVEMENT_FK),
    _r("tStreamSpan", "stream", domain=_STREAM.format(c="stream")),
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
    _r("tDurHist", "stream", domain=_STREAM.format(c="stream")),
    _r("tDurHist", "dur", domain="x.dur > 0"),
    _r("tDurHist", "count", domain="x.count >= 1"),
    _r("tDurHist", "derivation", domain=_DERIVATION_FK),
    # ---- tFigureShape: the geometric shape vocabulary of `decorate_figures._shape`
    _r("tFigureShape", "ID", domain="x.ID > 0"),
    _r("tFigureShape", "movement", domain=_MOVEMENT_FK),
    _r("tFigureShape", "stream", domain=_STREAM.format(c="stream")),
    _r("tFigureShape", "off_lo", domain="x.off_lo >= 0"),
    _r("tFigureShape", "off_hi", domain="x.off_hi > x.off_lo"),
    _r("tFigureShape", "shape",
       domain="x.shape IN ('hold','scale','neighbour','walk','arpeggio','leap')"),
    _r("tFigureShape", "derivation", domain=_DERIVATION_FK),
    # ---- tSequenceCand: a real transposition (0 is a literal repeat, not a sequence); the
    # period may be 0 where the repeated unit sits inside one chord, so it is only >= 0.
    _r("tSequenceCand", "ID", domain="x.ID > 0"),
    _r("tSequenceCand", "movement", domain=_MOVEMENT_FK),
    _r("tSequenceCand", "stream", domain=_STREAM.format(c="stream")),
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
    _r("tKeyArea", "method", domain=_in("method", ("detected", "anchored"))),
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
    _r("tCellOccurrence", "stream", domain=_STREAM.format(c="stream")),
    _r("tCellOccurrence", "off_lo", domain="x.off_lo >= 0"),
    _r("tCellOccurrence", "off_hi", domain="x.off_hi >= x.off_lo"),
    _r("tCellOccurrence", "method", domain=_NONEMPTY.format(c="method")),
    _r("tCellOccurrence", "run_date", domain=_NONEMPTY.format(c="run_date")),
    _r("tTheme", "ID", domain="x.ID > 0"),
    _r("tTheme", "movement", domain=_MOVEMENT_FK),
    _r("tTheme", "stream", domain=_STREAM.format(c="stream")),
    _r("tTheme", "off_lo", domain="x.off_lo >= 0"),
    _r("tTheme", "off_hi", domain="x.off_hi >= x.off_lo"),
    _r("tTheme", "role", domain=_in("role", ("head", "subject", "answer"))),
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
                   f"untitled catalogue stubs (legal, S10.2): {stubs}"]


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
