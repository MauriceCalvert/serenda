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
# suspension_chain, bariolage and arioso. No live Form admitted any of them, so each was vocabulary
# no piece could select. A brief, genre file or --idiom naming one is refused with its reason
# (vector_resolver._RETIRED_IDIOMS). To restore one, give a live Form a consumer for it FIRST (the
# #0306 rule: an idiom nothing reads is silently different music), then add it back here and to
# that Form's `legal_idioms`. FORTSPINNUNG_IDIOM and PEDAL_IDIOM, read by nothing but the
# common.constants re-export, went with them.
VALID_IDIOMS: frozenset[str] = frozenset({
    "broken_chord",       # arpeggiated chord tones (brise)
    "walking_bass",       # a stepwise running lead line
    "chordal",            # homophonic block harmony
    "dialogue",           # carrier-swap / answer
    "batterie",           # broken-octave hammering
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
