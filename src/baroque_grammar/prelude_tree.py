"""The Prelude-line grammar tree as DATA (doc SS4, build step 7).

Authored as declarative GrammarNode data (the composition_model MODELS pattern):
root BaroqueGrammar -> Prelude family -> ThroughComposed / RoundedBinary, each with
Major/Minor leaves, plus the two mode mixins. A genre YAML addresses a leaf id
(doc SS10); the node objects are trivially YAML-serialisable if that migration is
wanted later. The ThroughComposed sentence is the shipped ``_phase_spans`` arch
(SS10) -- the regression anchor. No logic here, only tree construction.
"""
from common.constants_prelude import (
    DOMINANT_PEDAL_BARS, HEAD_BARS, STATIONS_HEAD, STATIONS_SPIN, TONIC_PEDAL_BARS,
)

from baroque_grammar.grammar_node import GrammarNode, grammar_node
from baroque_grammar.phase import phase
from baroque_grammar.prelude_ids import (
    CAD_INTERIOR_AWAY, CAD_INTERIOR_HOME, CAD_TERMINAL_HOME, CADENCE_RESERVE_BARS,
    HEAD, LEAD_BASS, LEAD_SOPRANO, MIXIN_MAJOR, MIXIN_MINOR, PRELUDE, RB_MAJOR,
    RB_MINOR, RETRANS_BARS, ROOT, ROUNDED_BINARY, TC_MAJOR, TC_MINOR,
    THROUGH_COMPOSED, TRAIT_MINOR_THIRD, TRAIT_SPINNABLE, TRAIT_SWAP_COMPLEMENTARY,
)
from baroque_grammar.sentence_patch import Bind, Insert, Override
from baroque_grammar.sigma_state import Region
from baroque_grammar.verb_name import Verb

_PICARDY = (Override(target="fin", params=(("picardy", "allowed"),)),)


def _arch_base() -> tuple:
    """The Prelude family body: STATE -> SPIN -> SWAP -> GATHER(tonic) -> CLOSE(terminal)."""
    return (
        phase(id="state", verb=Verb.STATE, params={
            "referent": HEAD, "stations": STATIONS_HEAD, "lead_role": LEAD_SOPRANO,
            "bars_fixed": HEAD_BARS}),
        phase(id="spin", verb=Verb.SPIN, params={
            "referent": HEAD, "stations": STATIONS_SPIN, "lead_role": LEAD_SOPRANO}),
        phase(id="swap", verb=Verb.SWAP, params={
            "referent": HEAD, "stations": STATIONS_SPIN, "lead_role": LEAD_BASS}),
        phase(id="gather", verb=Verb.GATHER, params={
            "target_region": Region.home, "bars_fixed": TONIC_PEDAL_BARS}),
        phase(id="fin", verb=Verb.CLOSE, params={
            "finality": "terminal", "locus_region": Region.home,
            "bars_fixed": CADENCE_RESERVE_BARS}),
    )


def _tc_inserts() -> tuple:
    """ThroughComposed inserts the DOMINANT pedal before the tonic pedal (3-then-2)."""
    return (Insert(anchor="gather", before=True, phase=phase(
        id="gather_dom", verb=Verb.GATHER,
        params={"target_region": Region.dominant_of_home,
                "bars_fixed": DOMINANT_PEDAL_BARS})),)


def _rb_inserts() -> tuple:
    """RoundedBinary: strain A goes away, medial close, relaunch, wider spin,
    retransition (locks the dominant), then the head recap (doc SS5 worked example)."""
    # The figure TRADES between the hands so the texture is not 22 uniform bars of
    # soprano-figure-over-bass (operator 2026-07-13). The mandatory Prelude SWAP stays
    # in strain A (the inserts go AFTER it), and each material span alternates the
    # carrier: state/spin soprano -> swap/relaunch bass -> spinB soprano -> retrans bass
    # -> reprise soprano (the recap recalls the head's treble).
    head_sop: dict = {"stations": STATIONS_HEAD, "lead_role": LEAD_SOPRANO, "bars_fixed": HEAD_BARS}
    head_bass: dict = {"stations": STATIONS_HEAD, "lead_role": LEAD_BASS, "bars_fixed": HEAD_BARS}
    spin_sop: dict = {"stations": STATIONS_SPIN, "lead_role": LEAD_SOPRANO}
    spin_bass: dict = {"stations": STATIONS_SPIN, "lead_role": LEAD_BASS}
    away: dict = {"target_region": Region.away1}
    return (
        Override(target="spin", params=(("target_region", Region.away1),)),   # strain A -> away
        Override(target="swap", params=(("target_region", Region.away1),)),   # swap stays in strain A (away, bass)
        Insert(anchor="swap", before=False, phase=phase(
            id="medial", verb=Verb.CLOSE, params={
                "finality": "interior", "locus_region": Region.away1,
                "bars_fixed": CADENCE_RESERVE_BARS})),  # elided (D017): 0 bars, no span
        Insert(anchor="medial", before=False, phase=phase(
            id="relaunch", verb=Verb.RESTATE, params={"referent": HEAD, **away, **head_bass})),
        Insert(anchor="relaunch", before=False, phase=phase(
            id="spinB", verb=Verb.SPIN, params={"referent": HEAD, **away, **spin_sop})),
        Insert(anchor="spinB", before=False, phase=phase(
            id="retrans", verb=Verb.TRANSIT,
            params={"purpose": "retransition", "bars_fixed": RETRANS_BARS, **spin_bass})),
        Insert(anchor="retrans", before=False, phase=phase(
            id="reprise", verb=Verb.RESTATE,
            params={"referent": HEAD, "recap": True, "target_region": Region.home, **head_sop})),
    )


def _nodes() -> list[GrammarNode]:
    return [
        grammar_node(
            id=ROOT, base_sentence=(phase(id="BODY", hole=True),),
            constraints={"mode": frozenset({"major", "minor"}), "voices": (1, 4),
                         "panel_ceiling": None, "cell_traits": frozenset(),
                         "cadence_inventory": frozenset(
                             {CAD_TERMINAL_HOME, CAD_INTERIOR_HOME, CAD_INTERIOR_AWAY})}),
        grammar_node(
            id=PRELUDE, extends=ROOT,
            constraints={"panel_ceiling": 1, "voices": (2, 2),
                         "cell_traits": frozenset({TRAIT_SPINNABLE, TRAIT_SWAP_COMPLEMENTARY})},
            patches=(Bind(target="BODY", verb=None, sub=_arch_base()),)),
        grammar_node(
            id=THROUGH_COMPOSED, extends=PRELUDE, patches=_tc_inserts(),
            constraints={"panel_ceiling": 0,
                         "cadence_inventory": frozenset({CAD_TERMINAL_HOME})}),
        grammar_node(id=TC_MAJOR, extends=THROUGH_COMPOSED, abstract=False,
                     mixins=(MIXIN_MAJOR,), seed_surface=("home_key", "cell")),
        grammar_node(id=TC_MINOR, extends=THROUGH_COMPOSED, abstract=False,
                     mixins=(MIXIN_MINOR,), patches=_PICARDY,
                     seed_surface=("home_key", "cell", "picardy")),
        grammar_node(id=ROUNDED_BINARY, extends=PRELUDE, patches=_rb_inserts()),
        grammar_node(id=RB_MAJOR, extends=ROUNDED_BINARY, abstract=False,
                     mixins=(MIXIN_MAJOR,), seed_surface=("home_key", "cell", "away_pole")),
        grammar_node(id=RB_MINOR, extends=ROUNDED_BINARY, abstract=False,
                     mixins=(MIXIN_MINOR,), patches=_PICARDY,
                     seed_surface=("home_key", "cell", "away_pole", "picardy")),
        grammar_node(id=MIXIN_MAJOR, is_mixin=True, mixin_class="mode",
                     constraints={"mode": frozenset({"major"})}),
        grammar_node(id=MIXIN_MINOR, is_mixin=True, mixin_class="mode",
                     constraints={"mode": frozenset({"minor"}),
                                  "cell_traits": frozenset({TRAIT_MINOR_THIRD})}),
    ]


def registry() -> dict:
    """The Prelude-line node registry; asserts every node id is unique."""
    nodes = _nodes()
    reg = {node.id: node for node in nodes}
    assert len(reg) == len(nodes), "duplicate node id in the Prelude tree"
    return reg
