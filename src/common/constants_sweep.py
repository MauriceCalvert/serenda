"""The SECTIONAL Form's section families (docs/Tier3_Design/toccata.md S6d): the free line a toccata opens on and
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
