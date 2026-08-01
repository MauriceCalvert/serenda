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
# the `instrumentation:` genre surface validates its names against this directory and
# the driver loads each named file when scoring (voice_instrument_model.md S3).
INSTRUMENTS_DIR: Path = _ROOT / "data" / "instruments"
# The named-consort bundles (render_mix spec section 2): who-plays-what + the
# render mix. A top-level data dir (not under humanisation/) because an consort
# crosses the A005 line -- its instrument binding composes, its mix renders.
CONSORTS_DIR: Path = _ROOT / "data" / "consorts"

# The cadence stamp formula table (moved here from formal_planner for
# the N6 seam contract: the entry gate renders adjacent cadences ahead).
CADENCE_TEMPLATES_PATH: Path = _ROOT / "data" / "cadences" / "templates.yaml"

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
VALID_ORNAMENTS: frozenset[str] = frozenset({ORNAMENT_TRILL, ORNAMENT_MORDENT})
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
