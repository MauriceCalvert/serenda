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
an occasion or an idiom stays a YAML edit (genre_pluralism.md S8 economics).
"""
from common.constants_root import _ROOT

# The taxonomy data directory + the legality matrix file (A003: the
# occasion/form/idiom legality is data, not code).
TAXONOMY_DIR = _ROOT / "data" / "taxonomy"
LEGALITY_PATH = TAXONOMY_DIR / "legality.yaml"

# The canonical idiom vocabulary (genre_taxonomy.md S5.2, ruled S9.2 stable).
# These are the CLI --idiom values and the genre-YAML `idiom:` keys. A closed
# set so an unknown idiom is a hard error at resolution, not a silent miss.
VALID_IDIOMS: frozenset[str] = frozenset({
    "fortspinnung",       # woven odd-note run (the tower)
    "broken_chord",       # arpeggiated chord tones (brise)
    "chromatic",          # chromatic lower-neighbour figuration
    "walking_bass",       # a stepwise running lead line
    "scalar",             # scale passaggi
    "chordal",            # homophonic block harmony
    "dialogue",           # carrier-swap / answer
    "pedal",              # pedal point / ostinato
    "suspension_chain",   # durezze e ligature
    "batterie",           # broken-octave hammering
    "bariolage",          # varied single-carrier passaggi with a reiterated axis
    "arioso",             # cantabile singing melody over a pulsing chordal accompaniment
})

# The fortspinnung idiom name -- the load-bearing migration target (Phase 1):
# `form: figuration, idiom: fortspinnung` re-homes the tower that used to be its
# own composition_model (genre_pluralism.md S6). Named so the figuration model's
# idiom dispatch and the resolver reference one spelling.
FORTSPINNUNG_IDIOM: str = "fortspinnung"

# Idioms that FLOW continuously (D017): a durezze e ligature suspension chain is a
# continuous genre, and the imitative `dialogue` surface (invention / fugue /
# fughetta / ricercar / canzona / capriccio) is too -- a subject spun and answered
# through elided key arrivals, not punctuated by interior cadence stamps, closing on
# one final PAC (operator ruling 2026-07-17: interior cadences are forbidden for the
# imitative form). The brief resolver defaults `continuous_flow` True for these so the
# idiom flows whether composed from a genre preset or inline vectors (an explicit
# `continuous_flow:` in the YAML still overrides -- a present value wins over the
# default). Scoped to the idioms that are inherently continuous; other idioms keep the
# D017 default (False).
#
# `broken_chord` joined them for finding #0289. A running-figuration prelude is continuous
# in exactly the sense `dialogue` is -- BWV 846 spins one unbroken sixteenth-note fabric to
# a single final cadence -- and without this it defaulted False and the interior-cadence
# loop stamped two PACs into a 29-bar prelude, which the operator ruled against by ear (no
# interior cadences; only the FINAL one). Note the removal is of the cadence RENDERER: the
# grid still closes each span `IV V | V I`, so an arrival may remain audible in the harmony
# (#0290). MEASURED, NOT JUDGED -- the ear has not ruled on the result.
CONTINUOUS_FLOW_IDIOMS: frozenset[str] = frozenset({
    "suspension_chain", "dialogue", "broken_chord",
})

# The pedal idiom name. On the figuration Form the pedal idiom renders "as a
# span" (operator 2026-07-12): the figuration model splits the body into
# alternating drone (pedal family) and walking-bass (walk family) blocks rather
# than one whole-piece drone. Named so the model's render dispatch references one
# spelling (like FORTSPINNUNG_IDIOM).
PEDAL_IDIOM: str = "pedal"

# Idioms the figuration Form renders through the existing figure engine, mapped
# to the `figure_family` the figuration renderer already realises (Phase 2). An
# idiom NOT in this map is either the tower (fortspinnung, dispatched separately)
# or not yet built on the figuration Form (a hard, named error when selected).
# broken_chord is the historical default (arpeggio), so a genre that pins
# `idiom: broken_chord` renders byte-identically to the pre-taxonomy prelude.
IDIOM_FIGURE_FAMILY: dict[str, str] = {
    "broken_chord": "arpeggio",
    "chromatic":    "chromatic",
    "walking_bass": "walk",
    "scalar":       "scalar",
    "bariolage":    "bariolage",
    "chordal":      "chordal",
    "pedal":        "pedal",
    "suspension_chain": "suspension",
}

# The occasion groups (genre_taxonomy.md S5.3): a display/organisation heading,
# validated against the legality YAML so a typo'd group is caught. Dances are
# occasions grouped under `dance` (ruling S1.5), grounds under `ground`.
VALID_OCCASION_GROUPS: frozenset[str] = frozenset({
    "free", "imitative", "dance", "ground", "song", "assembly",
})
