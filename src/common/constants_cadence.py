"""Cadence, evaluation-scorer, and cadence-policy constants (facade group).

Re-exported by `common.constants`; import from there, not from this module
directly. Grouped verbatim from the original single constants module: the
cadence renderer tables (docs/Tier4_Specs/cadence_renderer.md), the evaluation
scorer's Krumhansl profiles and tension thresholds, and the canonical cadence
policy vocabulary (finding #0071; docs/Tier3_Design/cadence_notes.md).
"""
from pathlib import Path

from common.constants_root import _ROOT

# ---------------------------------------------------------------------------
# Cadence renderer (docs/Tier4_Specs/cadence_renderer.md)
# ---------------------------------------------------------------------------

# The instrument registry (the Instrumentation axis, A003). One YAML per instrument;
# a consort validates its rows' names against this directory and the driver loads each
# named file when scoring (driver_capability.part_instrument; voice_instrument_model.md S3).
INSTRUMENTS_DIR: Path = _ROOT / "data" / "instruments"
# The named-consort bundles (render_mix spec section 2): who-plays-what + the
# render mix. A top-level data dir (not under humanisation/) because an consort
# crosses the A005 line -- its instrument binding composes, its mix renders.
CONSORTS_DIR: Path = _ROOT / "data" / "consorts"

# The cadence stamp formula table (moved here from formal_planner for
# the N6 seam contract: the entry gate renders adjacent cadences ahead).
CADENCE_TEMPLATES_PATH: Path = _ROOT / "data" / "cadences" / "templates.yaml"

# The FINAL-cadence family grammar and the realisation-WEIGHT table (the cadence
# redesign, docs/Tier3_Design/cadence_redesign.md sec 7.1). A003: the family draw
# (which soprano close, octave/tenth voicing, Picardy third) and the weight->gesture
# map are RULES, so they are data. cadence_grammar loads and validates both.
CADENCE_FINAL_FAMILY_PATH: Path = _ROOT / "data" / "cadences" / "final_family.yaml"
CADENCE_WEIGHT_PATH: Path = _ROOT / "data" / "cadences" / "weight.yaml"

# The corpus final-cadence vocabulary (operator ruling 2026-08-21): real Bach
# finals extracted by tools/research/extract_bach_finals.py, from which a running final
# draws a gesture appropriate to the piece's last bars. Checked in so compose
# never touches the gitignored corpus DB.
CADENCE_BACH_FINALS_PATH: Path = _ROOT / "data" / "cadences" / "bach_finals.json"
# The compound-metre closes RE-BARRED into their sibling metres (his ruling (a1), 2026-10-02: a 12/8 movement's last
# bar is a 2-bar 6/8 close, its last four 3/8 bars another), mined beside the natives by
# `tools/research/extract_bach_finals_rebarred.py` so the natives stay untouched; a draw reads them only where its natives
# cannot vary (CADENCE_NATIVE_VARIETY_MIN below).
CADENCE_BACH_FINALS_REBARRED_PATH: Path = _ROOT / "data" / "cadences" / "bach_finals_rebarred.json"
# A draw reads the re-barred closes only where its walk over the NATIVES admits fewer seatable finals than this: a
# walk of one (or none) cannot vary its close across seeds -- every piece of the slice ends on the same two bars --
# while a walk of two or more keeps Bach's own closes undisplaced (his ruling (a1), narrowed 2026-10-02 night after
# Bob refused re-barred closes that displaced good natives; `cadence_line_walks.widens`).
CADENCE_NATIVE_VARIETY_MIN: int = 2
# Which walk draws a close of N lines, and the two flags its consumers read (prelude_voices.md S4.9,
# S1.0 C15): loaded and gated by cadence.cadence_line_sources.
CADENCE_LINE_SOURCES_PATH: Path = _ROOT / "data" / "cadences" / "line_sources.yaml"
# The close line-source rows (S1.0 C15/C16): the ids a retrieved final is tagged with (`RetrievedFinal.
# line_source`), and the seat conventions a row names -- one whole-octave shift for the gesture, or each
# line in its own compass.
CLOSE_ROW_LANDING_FRAME: str = "landing_frame"
CLOSE_ROW_ACTUATOR_VOICES: str = "actuator_voices"
# The actuator voices' walk SEATED AS ONE BODY: a close of 3+ lines that ONE player's hands carry (a hand-spanned
# keyboard body) keeps Bach's own spacing under one whole-octave shift (toccata.md S6g).
CLOSE_ROW_KEYBOARD_VOICES: str = "keyboard_voices"
CLOSE_ROWS: tuple[str, ...] = (CLOSE_ROW_LANDING_FRAME, CLOSE_ROW_ACTUATOR_VOICES, CLOSE_ROW_KEYBOARD_VOICES)
CLOSE_MIN_LINES: int = 2     # a close is at least a bass and a soprano -- the landing frame's two voices
CLOSE_SEAT_SHARED: str = "shared"
CLOSE_SEAT_PER_LINE: str = "per_line"

# A drawn final must be a genuine two-line clausula, not an outer slice of a
# thicker texture that happens to coincide: at least this fraction of its frames
# must sound two distinct pitches.
CADENCE_RETRIEVAL_MIN_DISTINCTNESS: float = 0.6

# ...and its SOPRANO must move within this ambit (semitones, under two octaves).
# A reduction of a thick texture leaves the HI line plunging onto inner voices
# wherever the true top voice rests (a soprano lurching to G1); a genuine
# perpetual-motion clausula keeps its top voice in a soprano ambit. Caps that
# contamination out without penalising a wide but legitimate soprano-bass spacing.
CADENCE_RETRIEVAL_MAX_SOPRANO_RANGE_SEMITONES: int = 22

# Realisation weight (cadence_redesign.md sec 6.1): the ordinal that grades the
# GESTURE breadth, replacing the overloaded 1-5 strength scalar. comma/light are the
# interior breaths (1 bar); full is the standard 2-bar close; grand the 3-bar
# flourish. Interior slots may draw only the INTERIOR weights (D017, sec 6.3).
CADENCE_WEIGHT_COMMA: str = "comma"
CADENCE_WEIGHT_LIGHT: str = "light"
CADENCE_WEIGHT_FULL: str = "full"
CADENCE_WEIGHT_GRAND: str = "grand"
CADENCE_WEIGHTS: frozenset[str] = frozenset({
    CADENCE_WEIGHT_COMMA, CADENCE_WEIGHT_LIGHT, CADENCE_WEIGHT_FULL, CADENCE_WEIGHT_GRAND,
})
CADENCE_INTERIOR_WEIGHTS: frozenset[str] = frozenset({
    CADENCE_WEIGHT_COMMA, CADENCE_WEIGHT_LIGHT,
})
# Bars each weight's gesture consumes (validate_cadence_invariants keys spans on the
# weight, not the type: a comma/light interior is 1 bar, a full close 2, the grand 3).
CADENCE_WEIGHT_BARS: dict[str, int] = {
    CADENCE_WEIGHT_COMMA: 1, CADENCE_WEIGHT_LIGHT: 1,
    CADENCE_WEIGHT_FULL: 2, CADENCE_WEIGHT_GRAND: 3,
}

# The final-close third quality the Picardy draw records on the spec (minor keys).
CADENCE_THIRD_MAJOR: str = "major"
CADENCE_THIRD_MINOR: str = "minor"
# The 2-voice final SONORITY the voicing draw records (cadence_redesign.md sec 4.5).
CADENCE_VOICING_OCTAVE: str = "octave"
CADENCE_VOICING_TENTH: str = "tenth"

# CadenceSpec.cadence_type -> template name in data/cadences/templates.yaml.
# IAC and DC stamp the PAC formula with a pitch adjustment (soprano to
# the mediant / bass to the submediant respectively).
CADENCE_TEMPLATE_FOR_TYPE: dict[str, str] = {
    "PAC": "cadenza_composta",
    "IAC": "cadenza_composta",
    "DC":  "cadenza_composta",
    "HC":  "half_cadence",
    "PHRYGIAN": "phrygian_cadence",
}

# PHRYGIAN is the minor iv6 -> V half close (finding #0071): a one-bar open
# cadence whose defining gesture is the bass semitone descent (b)6 -> 5.
CADENCE_TYPES: frozenset[str] = frozenset({"PAC", "IAC", "DC", "HC", "PHRYGIAN"})

# The corpus's closed interior-cadence TYPE set (`tCadence.type`). An unknown value is refused,
# never pooled: the corpus and this mine must agree on the vocabulary, and a silent fold would
# hide a schema drift. `unknown` is the corpus's OWN bucket for an unclassified arrival, distinct
# from a type this mine failed to anticipate.
# (Moved from `analysis.harmony.cadence_mine`, where the mine reads it, because the planner's W3
# seam-grade table reads it too and may not import `analysis` (A009). Named CORPUS_ because
# CADENCE_TYPES above is a DIFFERENT closed set -- the types a CadenceSpec renders, spelt apart.)
# `evaded` (DCML's EC) is named only by an expert score's labels (dcml_programme.md S2).
CORPUS_CADENCE_TYPES: tuple[str, ...] = (
    "PAC", "IAC", "HC", "Phrygian", "deceptive", "evaded", "plagal", "unknown",
)
CADENCE_SUSPENSION_TYPES: frozenset[str] = frozenset({"4-3", "7-6", "9-8"})

# Cadence templates whose FIRST bar already opens on the pre-dominant
# (bass degree 4), so they supply their own approach to the dominant.
# Stamping a dominant prep in front of one of these produces the
# V -> IV (or V/V -> IV) retrogression (#0053): the prep deflates into
# the cadence's own pre-dominant. _apply_dominant_prep must NOT stamp a
# prep before a self-prepared cadence. cadenza_trillata opens on the
# tonic then holds the dominant (degree 1 -> 5), so it is NOT
# self-prepared and DOES take the prep (its #0022-tuned shape is
# unaffected). A new template that opens on its pre-dominant must be
# added here so the generator inherits the guard without edits (A001).
CADENCE_TEMPLATES_SELF_PREPARED: frozenset[str] = frozenset({
    "cadenza_composta", "cadenza_doppia", "phrygian_cadence", "cadenza_finale",
    "cadenza_piana", "cadenza_grande",
    # The redesign's final-family addition (cadence_redesign.md sec 7.1): the 1-7-1
    # neighbour opens on the pre-dominant (bass 4-5-1), so like the other finals it
    # supplies its own approach (#0053). The interior `comma` opens directly on
    # the dominant (bass 5-1), so it IS its own dominant -- a stamped prep would only
    # redouble it and break the light gesture D017 wants; it is self-prepared too.
    "final_neighbour", "comma",
    # The 9-8 close (final_ninth) shares the neighbour's 4-5-1 bass, so it is
    # self-prepared for the same reason. Here the guard is also load-bearing on the
    # SUSPENSION: the soprano's degree 6 is prepared as a consonant third against
    # that opening degree-4 bass, so a stamped dominant prep in front of it would
    # displace the preparation the ninth leans from, not merely retrogress (#0053).
    "final_ninth",
    # The tenth close (final_tenth, #0402) is the neighbour's 4-5-1 bass under a 1-7-1-3
    # soprano, so it opens on the same pre-dominant and supplies its own approach too.
    "final_tenth",
})

# ---------------------------------------------------------------------------
# Evaluation scorer (v1_plan ruling 7 -- dashboard, not gate)
# ---------------------------------------------------------------------------

# Krumhansl-Kessler key profiles (probe-tone ratings), index = pitch
# class relative to the tonic.
KRUMHANSL_MAJOR: tuple[float, ...] = (
    6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88,
)
KRUMHANSL_MINOR: tuple[float, ...] = (
    6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17,
)

# ---------------------------------------------------------------------------
# Canonical cadence policy (finding #0071; docs/Tier3_Design/cadence_notes.md)
# ---------------------------------------------------------------------------
# The slot/strength/type/tells tables are RULES, so they live in data (A003);
# this file owns only the enumeration names, the file path, the seed salt, and
# the two structure->slot tension thresholds.
CADENCE_POLICY_PATH: Path = _ROOT / "data" / "cadences" / "policy.yaml"

# Structural slots a cadence may fill (cadence_policy / policy.yaml keys).
CADENCE_SLOT_FINAL: str = "final"
CADENCE_SLOT_DOUBLE_BAR: str = "double-bar"
CADENCE_SLOT_SPAN_END: str = "span-end"
CADENCE_SLOT_PHRASE_EXTENSION: str = "phrase-extension"
CADENCE_SLOT_PHRASE_ANTECEDENT: str = "phrase-antecedent"
CADENCE_SLOT_CODA: str = "coda"
CADENCE_SLOTS: frozenset[str] = frozenset({
    CADENCE_SLOT_FINAL, CADENCE_SLOT_DOUBLE_BAR, CADENCE_SLOT_SPAN_END,
    CADENCE_SLOT_PHRASE_EXTENSION, CADENCE_SLOT_PHRASE_ANTECEDENT,
    CADENCE_SLOT_CODA,
})

# Cadence strength: inverse to distance from the end (5 = final stop, 1 = none).
CADENCE_STRENGTH_MIN: int = 1
CADENCE_STRENGTH_MAX: int = 5

# Ornament SIGNS a composed note may carry (operator ruling 2026-07-03:
# performance signs are COMPOSED, never invented by the writers; "trills are
# either written out or absent -- if they should be there, it's the planner's
# job"). The cadence renderer realises the cadential-trill TELL as a sign
# exactly when the drawn template does not write the trill out in notes.
ORNAMENT_TRILL: str = "trill"
# The MORDENT is the short bite -- one turn around the written note, over inside
# a single beat -- as against the trill's sustained alternation. Added 2026-08-01
# (finding #0235) because the corpus holds BOTH and the single-token vocabulary
# could only name one of them: over the 15 two-part Inventions the sub-floor
# ornamental groups are bimodal, 2-5 notes against 8-72, and signing a 4-note
# bite `trill` would make `ornament_realise` sound it as a sustained alternation.
# The split is by BEAT, not by note count (`analysis.io.ornament_collapse`): a
# group filling a beat or more is a trill, one contained inside a beat a mordent.
# A beat is a metrical fact the movement states; a note count would be a number
# chosen to make a population come out.
ORNAMENT_MORDENT: str = "mordent"
ORNAMENT_UPPER_MORDENT: str = "upper_mordent"
ORNAMENT_TURN: str = "turn"
ORNAMENT_INVERTED_TURN: str = "inverted_turn"
# Provisional optional-ornament budgets used by the listening experiments.
OPTIONAL_ORNAMENT_LIMITS = {"plain": 0, "moderate": 1, "ornate": 3}
VALID_ORNAMENTS: frozenset[str] = frozenset({ORNAMENT_TRILL, ORNAMENT_MORDENT, ORNAMENT_UPPER_MORDENT, ORNAMENT_TURN,
                                              ORNAMENT_INVERTED_TURN})
# Templates whose figuration already WRITES OUT the cadential trill: signing
# those would sound the trill twice.
TRILL_WRITTEN_OUT_TEMPLATES: frozenset[str] = frozenset({"cadenza_trillata"})

# Period "tells" (ornaments) a cadence may carry.
CADENCE_TELL_SUSPENSION_4_3: str = "suspension-4-3"
CADENCE_TELL_TRILL: str = "cadential-trill"
CADENCE_TELL_HEMIOLA: str = "hemiola"

# structure -> slot tension thresholds (assign_slot). At/above PEAK an interior
# arrival refuses to close (phrase-extension -> deceptive); below OPEN it stays
# open (phrase-antecedent -> half / phrygian); between, it closes authentically
# (span-end -> PAC / IAC). PEAK reuses the historical DC trigger (v1.3 item 9).
CADENCE_PEAK_TENSION: float = 0.75
CADENCE_OPEN_TENSION: float = 0.35

# Salt for the per-cadence variant draw (A005: RNG in the planner). Distinct
# from the form salts so the cadence stream is decorrelated from bars/jitter.
SEED_CADENCE_VARIANT_SALT: int = 419

# Salt for the FINAL cadence's OWN variant draw (finding #0346). The interior cadences share the
# SEED_CADENCE_VARIANT_SALT stream in bar order, so a final drawn off it depended on how many
# interiors the body length admitted; drawn off its own stream, the final -- and the bars the close
# appends -- is a function of the piece seed alone, known before the body is sized.
SEED_CADENCE_FINAL_SALT: int = 431

# Upper bound for every per-cadence variant draw (taken modulo short option lists): the interior
# stream's (cadence_planner) and the final's own (cadence_final_draw).
CADENCE_VARIANT_MAX: int = 1_000_000

# Salt for the surface-content variant draw (A005: RNG in the planner) -- the
# stream that varies a model's body surface by seed. Today the periodic model's
# gait melody (a different minuet per seed, same key); decorrelated from the
# form and cadence streams by its own salt.
SEED_CONTENT_VARIANT_SALT: int = 523

# Harmonic-interval quality by semitone class: imperfect consonances
# carry the texture (1.0), perfect consonances are stable but empty
# (0.7), everything else is dissonant (0.0). Strong beats weigh double.
HARMONIC_QUALITY_BY_CLASS: dict[int, float] = {
    0: 0.7, 3: 1.0, 4: 1.0, 7: 0.7, 8: 1.0, 9: 1.0,
}
HARMONIC_STRONG_BEAT_WEIGHT: float = 2.0

# Huron-style smoothness: a melodic move of <= 2 semitones is a step.
SMOOTHNESS_STEP_SEMITONES: int = 2
