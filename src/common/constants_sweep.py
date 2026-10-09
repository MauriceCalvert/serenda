"""The SECTIONAL Form's section families (docs/Tier3_Design/toccata.md S6d): the free line a capriccio opens on and
the running line over a struck support that follows it, and the Adagio's chordal body (S6h).

A SWEEP span is ONE running line carried by both keyboard parts in turn, travelling across most of the keyboard and
landing a semitone from the next section's first support note (`realizer.realize_sweep`). A STRUCK-SUPPORT span is a
running upper line over a lower part that strikes once per harmony slot, single notes or chords, and holds to the
next strike (`realizer.realize_support`). Neither is spun: neither is in `SPUN_FIGURE_FAMILIES`, and only the
sectional Form stamps them.

A module of its own because `constants_figuration` sits at the M008 statement cap; the facade (`common.constants`)
re-exports these beside the other families.
"""

FIGURE_FAMILY_SWEEP: str = "sweep"
FIGURE_FAMILY_STRUCK_SUPPORT: str = "struck_support"
# The Adagio's CHORDAL body (toccata.md S6h.3): four parts struck together, every part a voice, planned once across
# the body's key areas (`planner.chordal_search`) and emitted span by span (`realizer.realize_chordal`).
FIGURE_FAMILY_CHORDAL: str = "chordal"
# The sectional Form's IDIOMS (toccata.md S6q.2; `data/taxonomy/legality.yaml` `forms: sectional`): which process
# the Adagio BODY after the opening is built by -- the CHORDAL body (S6h-S6n), or IMITATION (toccata_implement.md S4e:
# the body is the suite's NEXT movement, an imitative slow section, and the capriccio's own body shrinks to the home
# tonic before its approach), or the ARIOSO (toccata_implement.md S4f: the chordal body carrying ONE sigh, ornamented
# in 32nds, its key arrivals struck with the bass in octaves). The brief's `idiom` carries it (the taxonomy's own
# surface axis, axes.md), pinned by the genre file, a suite movement or `--idiom`. The SEQUENCE body (S6q) was deleted
# 2026-10-09 (toccata_implement.md S4i).
SECTIONAL_IDIOM_CHORDAL: str = "chordal"
SECTIONAL_IDIOM_IMITATION: str = "imitation"
SECTIONAL_IDIOM_ARIOSO: str = "arioso"
# FAST_ARIOSO (toccata.md S6s): Bach's order inside the first movement -- a short FAST section in the home key (one
# COUNTER idea, `planner.fast_plan`) ending on a half close, then the ARIOSO -- one chordal plan across both.
SECTIONAL_IDIOM_FAST_ARIOSO: str = "fast_arioso"
SECTIONAL_IDIOMS: frozenset[str] = frozenset({SECTIONAL_IDIOM_CHORDAL, SECTIONAL_IDIOM_IMITATION,
                                              SECTIONAL_IDIOM_ARIOSO, SECTIONAL_IDIOM_FAST_ARIOSO})

# The bars of the APPROACH, where the top runs into the home close over the body's last two (toccata.md S6h.1 rule 5):
# the layout cuts them (`composition_model.sectional_body`) and the witness rows give the top's notes in each
# (`planner.body_witnesses`).
APPROACH_BARS: int = 2
# What a head of the struck support's inner parts, the chordal body's parts and the runner's beat heads may be, read
# alike by their three searches (`planner.support_inner`, `planner.chordal_cost`, `realizer.support_beats`): a chord
# TONE, any quality, as semitones above the chord's root -- the root, the third, the fifth (diminished to augmented) --
# and the chord's THIRD among them; an inner part's move beyond a fourth costs one (Bach's inner parts: 44 of 47 moves
# within it, toccata.md S6e).
CHORD_TONE_INTERVALS: frozenset[int] = frozenset({0, 3, 4, 6, 7, 8})
CHORD_THIRD_INTERVALS: frozenset[int] = frozenset({3, 4})
INNER_LEAP_MAX: int = 5
