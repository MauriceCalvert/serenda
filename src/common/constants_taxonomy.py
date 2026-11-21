"""Occasion / Form / Idiom taxonomy constants (facade group).

Re-exported by `common.constants`; import from there, not from this module
directly. The three vectors of docs/Tier3_Design/genre_taxonomy.md:

  * **Occasion** -- the piece's title / rhetorical function (data: a legality
    entry + a genre preset that carries its performance defaults).
  * **Form** -- the spine-grammar (`composition_model`); the closed set lives in
    the composition_model registry, not here.
  * **Idiom** -- the surface manner. The canonical vocabulary (genre_taxonomy.md
    S5.2, ruled S9.2 an API surface -- stable spellings) is closed HERE so the
    resolver can reject an unknown idiom (a falsifiable guard), while the
    (form -> legal idioms) legality is DATA in data/taxonomy/legality.yaml (A003).

The legality matrix itself is data (`LEGALITY_PATH`), never an `if` chain: adding
an occasion or an idiom stays a YAML edit (A003; genre_taxonomy.md S3).
"""
from common.constants_root import _ROOT

# The taxonomy data directory + the legality matrix file (A003: the
# occasion/form/idiom legality is data, not code).
TAXONOMY_DIR = _ROOT / "data" / "taxonomy"
LEGALITY_PATH = TAXONOMY_DIR / "legality.yaml"

# The canonical idiom vocabulary (genre_taxonomy.md S5.2, ruled S9.2 stable).
# These are the CLI --idiom values and the genre-YAML `idiom:` keys. A closed
# set so an unknown idiom is a hard error at resolution, not a silent miss.
# Exactly the idioms some live Form's `legal_idioms` roster admits (data/taxonomy/legality.yaml).
#
# RETIRED 2026-09-15 (operator ruling, #0375): fortspinnung, chromatic, scalar, pedal,
# suspension_chain and bariolage (and arioso, RESTORED 2026-10-08 below). No live Form admitted any
# of them, so each was vocabulary no piece could select. A brief, genre file or --idiom naming one is
# refused with its reason (vector_resolver._RETIRED_IDIOMS). To restore one, give a live Form a
# consumer for it FIRST (the #0306 rule: an idiom nothing reads is silently different music), then add
# it back here and to that Form's `legal_idioms`. FORTSPINNUNG_IDIOM and PEDAL_IDIOM, read by nothing
# but the common.constants re-export, went with them.
MANUAL_SWEEP_IDIOM: str = "sweep"
PEDAL_ENTRANCE_IDIOM: str = "pedal_entrance"
CHORD_FLOURISH_IDIOM: str = "chord_flourish"
RUNNING_IMITATION_IDIOM: str = "running_imitation"
VALID_IDIOMS: frozenset[str] = frozenset({
    RUNNING_IMITATION_IDIOM,
    "prepared_suspension",
    "pedal_ostinato",
    "contrary_expansion",
    "echo_dialogue",
    "manual_sequence",
    "pedal_solo",
    "tonic_pedal",
    "rhetorical_pause",
    "repeated_note",
    "trill_opening",
    "register_opposition",
    "antiphonal_chords",
    "chordal_proclamation",
    "parallel_flourish",
    "fragmented_gestures",
    "cadential_feint",
    "scale_chord_alternation",
    "chromatic_descent",
    "recitative_declamation",
    "abrupt_contrapuntal_entry",
    "harmonic_crescendo",
    "arpeggiated_opening",
    "dissonant_attack",
    CHORD_FLOURISH_IDIOM,
    PEDAL_ENTRANCE_IDIOM,  # a solo pedal answer before the manuals return
    "call",               # the organ call and echo
    MANUAL_SWEEP_IDIOM,   # the continuous organ opening
    "broken_chord",       # arpeggiated chord tones (brise)
    "walking_bass",       # a stepwise running lead line
    "chordal",            # homophonic block harmony
    "dialogue",           # carrier-swap / answer
    "batterie",           # broken-octave hammering
    "imitation",          # the sectional Form's body as the suite's next movement, an imitative slow section
                          # (toccata/toccata_implement.md S4e)
    "arioso",             # RESTORED 2026-10-08 with the sectional Form as its consumer: the body as ONE sigh
                          # through the chordal plan (toccata/toccata_implement.md S4f); the periodic Form's old
                          # arioso engine stays deleted
    "fast_arioso",        # the sectional Form's body in Bach's order: a short fast section, then the arioso
                          # (toccata.md S6s)
})

# Idioms that FLOW continuously (D017): the imitative `dialogue` surface (the invention,
# duetto and sinfonia, and the canons) -- a subject spun and answered
# through elided key arrivals, not punctuated by interior cadence stamps, closing on
# one final PAC (operator ruling 2026-07-17: interior cadences are forbidden for the
# imitative form). The brief resolver defaults `continuous_flow` True for these so the
# idiom flows whether composed from a genre preset or inline vectors (an explicit
# `continuous_flow:` in the YAML still overrides -- a present value wins over the
# default). Scoped to the idioms that are inherently continuous; other idioms keep the
# D017 default (False). `suspension_chain` (a durezze e ligature chain) was a member until
# it was retired from VALID_IDIOMS 2026-09-15 (#0375).
#
# `broken_chord` joined them for finding #0289. A running-figuration prelude is continuous
# in exactly the sense `dialogue` is -- BWV 846 spins one unbroken sixteenth-note fabric to
# a single final cadence -- and without this it defaulted False and the interior-cadence
# loop stamped two PACs into a 29-bar prelude, which the operator ruled against by ear (no
# interior cadences; only the FINAL one). Note the removal is of the cadence RENDERER: the
# grid still closes each span `IV V | V I`, so an arrival may remain audible in the harmony
# (#0290). MEASURED, NOT JUDGED -- the ear has not ruled on the result.
CONTINUOUS_FLOW_IDIOMS: frozenset[str] = frozenset({
    "dialogue", "broken_chord",
})

# IDIOM_FIGURE_FAMILY was EXCISED at T10: the figuration Form is dissolved (axes.md S5), so an
# idiom no longer maps to a whole-piece figure family. Idiom survives as a taxonomy-axis value; the
# device_schedule model owns the surface (device_isa stamps the per-span family).

# The occasion groups (genre_taxonomy.md S5.3): a display/organisation heading,
# validated against the legality YAML so a typo'd group is caught. Dances are
# occasions grouped under `dance` (ruling S1.5), grounds under `ground`.
VALID_OCCASION_GROUPS: frozenset[str] = frozenset({
    "free", "imitative", "dance", "ground", "song", "assembly",
})

# SHELVED genres -- preset stem -> why, and the ruling that shelved it. The operator, 2026-09-21:
# *"dances keep being a nuisance. find a way to shelve the genres we're not working on"*, after
# ruling the same day that bourree, hornpipe, minuet and sarabande are STOPPED for any purpose --
# not a sweep, a census, a blast-radius probe, nor a single confirming compose. Until this existed
# the ruling lived only in prose, so every session that read a sweep recipe composed dances again.
#
# It keys on the resolved PRESET rather than the occasion, because that is the one name BOTH
# routes agree on: `--genre bourree` names it directly, and a bare `--occasion bourree` resolves
# to it through `Legality.preset`. The guard is `brief.vector_resolver.assert_not_shelved`, and
# its callers are the SESSION's hands -- `tools/compose.py`, the genre survey
# (`tools.genresamples_combo.partition`), which skips shelved combos before the worker pool so a
# sweep never composes one, and the every-preset audition sweep (`tools.allgenres._select`), whose
# default roster skips and reports every shelved preset and whose `--only` refuses one by name.
# `tests.genre_fixture.roster_genres` reads it too, so the suite's vehicle genre is never a
# shelved one.
#
# Deliberately NOT enforced inside `resolve_vectors`: every compose in the repository goes through
# it, including the five test files that keep the periodic Form's machinery alive while it is
# shelved (gait, periodic, render_outputs, tempo_term, assembly). A shelf that rots what it stores
# is not a shelf. Those five name their dance directly and are now the only dance composes left,
# which is an auditable state -- and `shelved_genre_test` pins the hole so nobody closes it by
# accident. If the operator wants the engine itself to refuse, that is one call to move.
#
# NOT `charter_blocked` in data/taxonomy/legality.yaml, which is a different thing wearing a
# similar name. It dates from the original taxonomy commit (4d0219ac9); its one reader is the
# genre SURVEY (`tools/genresamples_combo.partition`), where it means "valid per the matrix, out
# of the survey's scope"; and it sits on `sinfonia` alone -- a genre that is LIVE, composes, and
# carries open work (#0411). definitions.md's own roster row says so: "[live] (charter_blocked in
# the matrix)". Keying shelving on it would shelve the genre under active work and leave every
# dance composable, which is exactly backwards. The survey honours both, shelved first.
#
# To un-shelve: delete the entry. Nothing else holds the genre back -- the presets, the Forms and
# the grammars all stay on disk, because shelving is a decision about what is being WORKED ON and
# is meant to be reversed by one line when he wants the dances again.
SHELVED_PRESETS: dict[str, str] = {
    "bourree":   "the dances are shelved (operator, 2026-09-21)",
    "hornpipe":  "the dances are shelved (operator, 2026-09-21)",
    "minuet":    "the dances are shelved (operator, 2026-09-21)",
    "sarabande": "the dances are shelved (operator, 2026-09-21)",
}
