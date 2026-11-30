"""Notation-output constants (facade group).

Re-exported by `common.constants`; import from there, not from this module
directly. Grouped verbatim from the original single constants module: the
staff-layout resolver's register/engraving constants and the notation opt-in
(docs/Tier4_Specs/notation_output.md), plus the cadence-broadening durations
the notation layer and the cadence renderer share.
"""
import os
from fractions import Fraction

# Engraving accepts 64th-note subdivisions, including written-out ornaments.
SCORE_GRID: Fraction = Fraction(1, 64)

# ---------------------------------------------------------------------------
# Notation output (docs/Tier4_Specs/notation_output.md)
#
# The staff-layout resolver's register constants. MIDDLE_C is the grand-staff
# register divide (notation_output.md section 3.1); it is NOT the humanisation
# contour reference above (same value, different meaning, different owner).
# The eye-sized constants (hysteresis / dwell / ledger / slope) are calibrated
# against rendered output and pinned by a calibration test (section 12
# deferral); they are normative for BOTH backends, so they live here (L002).
# ---------------------------------------------------------------------------

MIDDLE_C: int = 60

# The twelve pitch classes in the INTERNAL sharp default (operator ruling 2026-07-08;
# definitions.md section 9, L026): `D#`, never `Eb`, so one canonical spelling avoids
# confusion. ENGRAVED output is enharmonic and context-decided, which is a different
# question and a different code path -- this table is what a LABEL is spelled with.
#
# Here rather than in one of its readers because it carries normative force and three
# modules had grown their own copy: `analysis.device.device_labels` (degree and voice
# tokens), `analysis.form.form_windows` (the digest's bass pitch-class) and, from #0255,
# the harness's stated-key reader. A fourth copy was what forced the hoist (A007/L002).
# Twelve more (the `.note` writers, the key-journey resolvers, the corpus readers) were merged
# here on 2026-09-15.
PITCH_CLASS_NAMES: tuple[str, ...] = (
    "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")

# The other direction: every name a pitch or a key root may be written with -> its pitch class.
# Both spellings, unlike the label table above, because a key is READ from either ("Eb",
# "F#m" in a brief, reaper.yaml's tuning tonic) and the key finder (common.keysignature)
# emits both. One table (L002): until 2026-09-15 it was defined twice, identically, in
# common.keysignature and theory.harmony_scale.
KEY_PC: dict[str, int] = {
    "C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6,
    "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11,
}

# The same twelve pitch classes FLAT-spelled. A different table, not a respelling of the sharp
# one above (L026: spelling is meaning -- never collapse one into another). Read by the flat-side
# keys of a resolved key journey (planner.key_journey_resolver), the key roots the chromatic
# transforms emit (chromatic.keys) and a tessiture's low-register labels (tools/tessiture_svg,
# Bb1 not A#1). One table (L002): until 2026-09-15 each of the three held its own copy.
PITCH_CLASS_NAMES_FLAT: tuple[str, ...] = (
    "C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B")

# The key finder's MIXED spelling: sharp C# and F#, flat Eb, Ab and Bb -- a third table, again
# not a respelling of either above. It names a key ROOT by pitch class where a key is derived
# rather than read: common.keysignature's profile scan, planner.key_planner's dominant /
# subdominant / relative. Every name is a KEY_PC key. Defined twice until 2026-09-15 (L002).
PITCH_CLASS_NAMES_MIXED: tuple[str, ...] = (
    "C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B")

# The seven note letters in diatonic order, and each letter's natural (unaltered) pitch class:
# the letter arithmetic every spelling rests on (notation_output.md S4). Hoisted from
# output.pitch_letters (L002) because the subject generator, the weave engine and a corpus tool
# had grown their own copies -- the notation layer consumes this vocabulary, it does not own it.
NOTE_LETTERS: tuple[str, ...] = ("C", "D", "E", "F", "G", "A", "B")
NATURAL_PC: dict[str, int] = {
    "C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11,
}

# The composer credit printed under the title of every engraved page
# (operator ruling 2026-07-03): the monogram plus the composition date,
# "Serenda yy/mm/dd". The date is injected at the IO edge (engrave_score), so
# the functional core stays pure (A008).
NOTATION_COMPOSER: str = "S\u00e9renda"

# The page text face, BOTH backends (operator ruling 2026-07-03: no bold
# Times-ish titling -- Optima at normal weight). The exact installed family
# name; Pango/fontconfig and MuseScore resolve it by this string.
NOTATION_TEXT_FONT: str = "Optima nova LT Pro Light"

# Publication-notation opt-in (notation_output.md): when True, compose() also
# engraves .mxl (compressed MusicXML) + .ly beside the .note/.mid. Default off so the corpus
# paths and the byte-identity guard are untouched; the env override flips it
# ON for a run WITHOUT editing the committed default, matching the SERENDA_*
# knob convention.
NOTATION_OUTPUT: bool = os.environ.get("SERENDA_NOTATION") == "1"

# Durations permitted in a cadence stamp on top of VALID_DURATIONS: the
# cadential broadening of the final tonic to a full bar -- a dotted minim
# (3/4 triple bar), a semibreve (4/4), or a dotted semibreve (3/2 -- the full bar
# of the WIDE triple metres 6/4 and 3/2, finding #0136). L006's VALID_DURATIONS is
# the composition grid; these are the cadence-only broadenings (cadenza_composta,
# cadenza_grande, cadenza_finale land the tonic on a full bar). Hoisted here
# from cadence_renderer (L002 minimal-scope-by-reach): the notation layer's
# composed-duration universe and the cadence renderer's stamp gate share one
# definition (A007).
#
# Each value is one full bar of a supported metre (the held final tonic): 3/4 is the
# 3/4 and 6/8 bar, 1 the 4/4 and 2/2 bar, 3/2 the 3/2 and 6/4 bar. The seed-drawn prelude
# metres add 9/8 (a 9/8 bar). The 2/4 bar (1/2) is already in VALID_DURATIONS, so it needs
# no broadening; 8/4 is not offered (no mined peer rhythm, brief_resolver_metre), so its
# breve bar is deliberately absent.
CADENCE_BROADENING_DURATIONS: frozenset[Fraction] = frozenset({
    Fraction(3, 4), Fraction(1), Fraction(3, 2), Fraction(9, 8),
})

# Dead-band half-width (semitones) around the split point: a note this close
# to the divide stays on its current staff (ledger lines do the work) so a
# line brushing middle C never flickers between staves.
NOTATION_SPLIT_HYSTERESIS: int = 4

# Minimum sustained excursion (whole-note units) on the far side of the
# dead-band before a staff/clef migration commits. Half a whole note = a
# half-bar in 4/4: a passing figure stays home, a sustained run migrates.
NOTATION_MIN_DWELL: Fraction = Fraction(1, 2)

# Ledger-line count that forces a migration regardless of dwell: a short run
# piling past this many ledger lines reads worse than a staff change.
NOTATION_LEDGER_LIMIT: int = 3

# Voices NATIVE to one staff of a grand staff (#0064; prelude_voices.md R18, {S, A} / {T, B}): the S3.3 voice
# numbering gives each staff two engraving voices (1/2 upper, 3/4 lower), so a third native is rung-4 polish
# and is refused -- at the plan by `output.staff_home_planned`, at engraving by `staff_assign._numbering`.
NOTATION_MAX_NATIVES: int = 2

# The staff-layout POLICIES (notation_output.md S3.2): a keyboard body's braced grand staff, a staff per voice
# for distinct bodies, one staff for a solo melodic instrument -- the names the resolver's passes and both
# writers compare against, stated once (L002, S1.0 C23). And the grand staff's two staves as A1 numbers them.
NOTATION_POLICY_GRAND_STAFF: str = "grand_staff"
NOTATION_POLICY_ONE_PER_VOICE: str = "one_per_voice"
NOTATION_POLICY_SINGLE_STAFF: str = "single_staff"
NOTATION_STAFF_UPPER: int = 1
NOTATION_STAFF_LOWER: int = 2

# The dwell trigger fires only for a PASSAGE: at least this many firmly-far
# notes in the run (operator, 2026-07-03: a single sustained note a step past
# the divide is ledger-line writing -- a clef event for ONE note is the
# horrible switch). Depth still escapes via NOTATION_LEDGER_LIMIT.
NOTATION_MIN_RUN_NOTES: int = 3

# Beam-slope quantum (staff spaces): slopes snap to multiples of this and are
# capped at NOTATION_SLOPE_CAP staff spaces total, so a run climbing an
# octave never drags one steep beam with it.
NOTATION_SLOPE_QUANTUM: Fraction = Fraction(1, 2)
NOTATION_SLOPE_CAP: Fraction = Fraction(2, 1)
