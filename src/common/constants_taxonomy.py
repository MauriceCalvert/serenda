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

# The fortspinnung idiom name. Its engine (the self-sizing tower) and the figuration
# Form that once dispatched on it are GONE (VM migration, #0280), and the idiom left
# every form's legal_idioms with its engine (T1), so no live path selects it. The
# constant is retained deliberately (vm_implementation.md): an idiom is a taxonomy-axis
# value that outlives its engine, and "fortspinnung" stays in VALID_IDIOMS as vocabulary.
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

# The pedal idiom name. On the figuration Form the pedal idiom rendered "as a
# span" (operator 2026-07-12): the figuration model split the body into
# alternating drone (pedal family) and walking-bass (walk family) blocks rather
# than one whole-piece drone, and its render dispatch referenced this spelling.
# Corrected 2026-09-15: that Form is dissolved (T10, below), so no dispatch reads
# this constant; its only reference is the `common.constants` re-export, while
# "pedal" itself stays in VALID_IDIOMS.
PEDAL_IDIOM: str = "pedal"

# IDIOM_FIGURE_FAMILY was EXCISED at T10: the figuration Form is dissolved (axes.md S5), so an
# idiom no longer maps to a whole-piece figure family. Idiom survives as a taxonomy-axis value; the
# device_schedule model owns the surface (device_isa stamps the per-span family).

# The occasion groups (genre_taxonomy.md S5.3): a display/organisation heading,
# validated against the legality YAML so a typo'd group is caught. Dances are
# occasions grouped under `dance` (ruling S1.5), grounds under `ground`.
VALID_OCCASION_GROUPS: frozenset[str] = frozenset({
    "free", "imitative", "dance", "ground", "song", "assembly",
})
