"""Constants of the FORMATION data (docs/Tier3_Design/nvoice_parts.md S2): the closed vocabularies a formation
file may use, and where the files live. Cross-module (the types, the loader, the rules and their tests read
them), so they live here, once.
"""
from pathlib import Path

from common.constants_root import _ROOT

FORMATIONS_DIR: Path = _ROOT / "data" / "formations"
FORMATION_SCHEMA: str = "formation"
FORMATION_DEFAULTS_STEM: str = "_defaults"
# The pair relations' DEFINITION thresholds (fusion and collision, nvoice_parts.md S5.3): one file beside the
# formations, read by the checker's part kinds and, through its loader, by the parts census (the K9d move).
PAIR_RELATIONS_PATH: Path = FORMATIONS_DIR / "_pair_relations.yaml"
PAIR_RELATIONS_SCHEMA: str = "pair_relations"

# A part's FUNCTION: a line, or the foundation (the one part that carries the harmonic bass when it sounds;
# the root pin, the close floor and the final floor read it).
PART_FUNCTION_LINE: str = "line"
PART_FUNCTION_FOUNDATION: str = "foundation"
PART_FUNCTIONS: frozenset[str] = frozenset({PART_FUNCTION_LINE, PART_FUNCTION_FOUNDATION})

# What ACCOMPANIES: the producer of a part OUTSIDE `eligible` (never thematic: it never leads, never states the
# subject), composed after the thematic core by the one accompany stage (docs/Tier3_Design/trio_continuo.md S3).
# `support`: the continuo's right hand, chord tones at the 8th/beat; `walk`: the walking bass, steady 8ths.
ACCOMPANY_SUPPORT: str = "support"
ACCOMPANY_WALK: str = "walk"
ACCOMPANY_KINDS: frozenset[str] = frozenset({ACCOMPANY_SUPPORT, ACCOMPANY_WALK})

# A part's planning BAND: its body's union band (a wandering keyboard hand), or its own actuator's (a hand
# held for the piece, #0400; every single-line player).
PART_BAND_BODY: str = "body"
PART_BAND_OWN: str = "own"
PART_BANDS: frozenset[str] = frozenset({PART_BAND_BODY, PART_BAND_OWN})

# Where a part's home comes from (nvoice_parts.md S3.1).
HOME_ARTEFACT_ROW: str = "artefact_row"
HOME_MINED: str = "mined"
HOME_BOUND: str = "bound"
HOME_BAND_CENTRE: str = "band_centre"
HOME_KINDS: frozenset[str] = frozenset({HOME_ARTEFACT_ROW, HOME_MINED, HOME_BOUND, HOME_BAND_CENTRE})
# The kinds that give a home CENTRE only, and so need an authored window half-width.
HOME_KINDS_CENTRE_ONLY: frozenset[str] = frozenset({HOME_MINED, HOME_BOUND, HOME_BAND_CENTRE})
# The kinds whose centre is DRAWN per piece (`planner.part_home_draw`), and so read from the piece's PartHomes.
HOME_KINDS_DRAWN: frozenset[str] = frozenset({HOME_MINED, HOME_BOUND})

# Where a home group's max gap comes from (nvoice_parts.md S2.2 GapSource).
GAP_MINED: str = "mined"
GAP_BOUND: str = "bound"
GAP_KINDS: frozenset[str] = frozenset({GAP_MINED, GAP_BOUND})

# A body's staves: a keyboard's grand staff, or one staff.
STAVES_GRAND: str = "grand"
STAVES_ONE: str = "one"
STAVES_KINDS: frozenset[str] = frozenset({STAVES_GRAND, STAVES_ONE})

# The causes a formation may admit for a span T seat (nvoice_parts.md S4.7).
TACET_CAUSES: frozenset[str] = frozenset({"solo", "entry", "breath"})

# The pair relation (nvoice_parts.md S5.1): the one body test in the tree.
PAIR_SHARED: str = "shared"
PAIR_DISTINCT: str = "distinct"
# The side a partner sits on relative to a runner (nvoice_parts.md S4.5, `Formation.partner_side`): above or below;
# `free` (overlapping home windows between bodies) is T1's and returned by nothing before it.
SIDE_ABOVE: str = "above"
SIDE_BELOW: str = "below"

# A ruled hand span belongs only to a body of at least this many parts (R8: three- and four-part keyboards).
HAND_SPAN_MIN_PARTS: int = 3
