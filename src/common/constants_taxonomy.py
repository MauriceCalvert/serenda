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
    "fortspinnung",       # woven odd-note run (the tower, wandering mined head)
    "arpeggio",           # fixed broken-chord cell over a held dyad (the tower, BWV 846)
    "broken_chord",       # arpeggiated chord tones (brise)
    "chromatic",          # chromatic lower-neighbour figuration
    "walking_bass",       # a stepwise running lead line
    "scalar",             # scale passaggi
    "chordal",            # homophonic block harmony
    "dialogue",           # carrier-swap / answer
    "pedal",              # pedal point / ostinato
    "suspension_chain",   # durezze e ligature
    "batterie",           # broken-octave hammering
})

# The fortspinnung idiom name -- the load-bearing migration target (Phase 1):
# `form: figuration, idiom: fortspinnung` re-homes the tower that used to be its
# own composition_model (genre_pluralism.md S6). Named so the figuration model's
# idiom dispatch and the resolver reference one spelling.
FORTSPINNUNG_IDIOM: str = "fortspinnung"

# The 846 fixed-arpeggio idiom (Reddit-feedback build 2026-07-07): also a TOWER
# idiom, but it selects the `arpeggio` prelude form (a fixed broken-chord cell
# over a held dyad, with a dominant-pedal climax) instead of the wandering mined
# head. Named so the figuration model's idiom dispatch and the FortspinnungModel's
# form selection reference one spelling.
ARPEGGIO_IDIOM: str = "arpeggio"

# The idioms the figuration Form delegates to the self-contained prelude TOWER
# (FigurationModel._idiom_delegate) rather than the shared figure engine. Both
# route to the FortspinnungModel; they differ in the prelude FORM the model picks
# (fortspinnung -> the seed-picked concert pool; arpeggio -> the 846 form).
TOWER_IDIOMS: frozenset[str] = frozenset({FORTSPINNUNG_IDIOM, ARPEGGIO_IDIOM})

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
}

# The occasion groups (genre_taxonomy.md S5.3): a display/organisation heading,
# validated against the legality YAML so a typo'd group is caught. Dances are
# occasions grouped under `dance` (ruling S1.5), grounds under `ground`.
VALID_OCCASION_GROUPS: frozenset[str] = frozenset({
    "free", "imitative", "dance", "ground", "song", "assembly",
})
