"""Does the plan still hold for the pair that PLAYED? (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S7 "Substitution time",
check E12 plan_holds_for_played_pair), REPORT-ONLY.

The plan is built on draw 0's pair; when the weave refuses it, ``driver_weave`` substitutes another pool pair and
weaves the SAME plan. Every plan field the planner derived from the pair may then disagree with the pair that sounds.
Each such field is re-derived here for the played pair with the planner's own function and compared with the plan; a
disagreement is PLAN_PAIR_RESIDUE (pending R17), its detail naming the field and both values:

  exposition key  ``entry_planner_answer.exposition_key`` per exposition entry: (local_key, key_windows);
  treatment       the played pair's exhibition ledger (``exhibition_ledger.ledger_for``, which reads the certifications
                  ``treatment_for`` places) at each entry's ``combination`` ordinal: its treatment and its offset;
  stretto delay   a planned stretto's delay among ``entry_planner_treatment.certified_stretto_delays``;
  mirror delay    a planned mirror stretto's delay among ``entry_planner_mirror.certified_inversion_stretto_delays``
                  (the played pair's ``inversion_stretto_offsets``);
  inversion       a planned inversion needs ``counterpoint.inversion_counter`` to construct a counter-line;
  entry-slot fit  each entry bar's best-fit root (``harmonic_planner_lines._entry_bar_proto`` /
                  ``harmonic_planner_answer._entry_window_protos``, named private reads, as ``spun_plans`` does) against
                  the grid's root, over the bars the entry owns (``harmonic_planner._bar_owners``).

SKIPPED, because the plan does not keep their inputs: ``treatment_for`` itself (the development's stations), a key
ARRIVAL's slot (the key journey: an arrival bar is the tonic whatever the pair, so a grid tonic whose played fit is
another root is not compared), and a slot a later pass re-rooted (dominant prep, seam grade, an applied dominant).
The entries' ``register``/``octaves`` are pair-derived too but the weave reads neither (R4 pending, S7).
"""
from fractions import Fraction

from checker.woven_fidelity_types import FidelityBreach, classify
from common.domain import EntrySpec, FormalPlan, GeneratedSubjectPair, ResolvedBrief
from common.domain_deviation import Deviation
from counterpoint.answer_transposition import answer_step_runs
from counterpoint.inversion_counter import inversion_counter
from exordium.exordium_recipe import answer_voices
from planner.entry_planner_answer import exposition_key
from planner.entry_planner_mirror import certified_inversion_stretto_delays
from planner.entry_planner_treatment import certified_stretto_delays
from planner.exhibition_ledger import ledger_for
from planner.harmonic_planner import _bar_owners
from planner.harmonic_planner_answer import _entry_window_protos
from planner.harmonic_planner_lines import _entry_bar_proto
from theory.grid_harmony import degree_of_pc, slot_at

_EXPOSITION: str = "exposition"
_APPLIED: str = "/"      # an applied dominant's numeral, "V/V": a pass re-rooted the slot


def plan_pair_breaches(plan: FormalPlan, brief: ResolvedBrief, played: GeneratedSubjectPair) -> list[FidelityBreach]:
    """Every pair-derived plan field that disagrees with *played* (module docstring)."""
    found: list[tuple[int, int | None, str]] = [*_exposition(plan, brief, played), *_devices(plan, brief, played),
                                                *_slot_fit(plan, played)]
    breaches = (classify(fact="E12", bar=bar, part=part, detail=detail, member=Deviation.PLAN_PAIR_RESIDUE)
                for bar, part, detail in found)
    return [b for b in breaches if b is not None]


def _exposition(plan: FormalPlan, brief: ResolvedBrief, played: GeneratedSubjectPair) -> list[tuple[int, int, str]]:
    voices: frozenset[int] = answer_voices(brief.exordium)
    runs: tuple[tuple[Fraction, int], ...] = answer_step_runs(played)
    exposition: list[EntrySpec] = [e for e in plan.entries if e.cause == _EXPOSITION]
    wants = (exposition_key(home=brief.home_key, index=i, voice=e.lead_voice, answer_type=played.answer_type,
                            answer_voices=voices, answer_runs=runs) for i, e in enumerate(exposition))
    return [(e.bar, e.lead_voice, f"exposition key: planned {(e.local_key, e.key_windows)}, played pair {want}")
            for e, want in zip(exposition, wants) if want != (e.local_key, e.key_windows)]


def _devices(plan: FormalPlan, brief: ResolvedBrief, played: GeneratedSubjectPair) -> list[tuple[int, int, str]]:
    ledger = ledger_for(brief=brief, pair=played) if any(e.combination is not None for e in plan.entries) else None
    combos = {} if ledger is None else {c.ordinal: (c.treatment(), c.offset) for c in ledger.combinations}
    certified: dict[str, list[Fraction]] = {"stretto": certified_stretto_delays(played),
                                            "mirror_stretto": certified_inversion_stretto_delays(played)}
    out: list[tuple[int, int, str]] = []
    for e in plan.entries:
        if e.combination is not None and combos.get(e.combination) != (e.treatment, e.delay):
            out.append((e.bar, e.lead_voice, f"treatment: planned ({e.treatment}, {e.delay}) at ledger ordinal "
                                             f"{e.combination}, played pair's ledger {combos.get(e.combination)}"))
        if e.treatment in certified and e.delay not in certified[e.treatment]:
            out.append((e.bar, e.lead_voice, f"{e.treatment} delay: planned {e.delay}, played pair certifies "
                                             f"{certified[e.treatment]}"))
        if e.treatment == "inversion" and inversion_counter(played) is None:
            out.append((e.bar, e.lead_voice, "inversion: planned, played pair constructs no counter-line"))
    return out


def _slot_fit(plan: FormalPlan, played: GeneratedSubjectPair) -> list[tuple[int, int, str]]:
    bl: Fraction = plan.bar_length
    owner = _bar_owners(entries=plan.entries, episodes=plan.episodes, figurations=plan.figurations,
                        cadences=plan.cadences, total_bars=plan.body_bars)
    out: list[tuple[int, int, str]] = []
    for bar, (kind, e) in sorted(owner.items()):
        if kind != "entry":
            continue
        assert isinstance(e, EntrySpec)
        protos = _entry_window_protos(bar=bar, entry=e, bl=bl, pair=played) if e.key_windows else [
            _entry_bar_proto(bar=bar, entry=e, key=e.local_key, bl=bl, pair=played)]
        for p in protos:
            slot = slot_at(plan.harmonic_grid, p.start)
            got: int = degree_of_pc(pc=slot.root_pc, key=p.local_key)
            if slot.is_dominant_prep or slot.seam_grade or _APPLIED in slot.numeral or got in (1, p.root_degree):
                continue
            out.append((bar, e.lead_voice, f"entry-slot fit at {p.start}: grid root degree {got} in {p.local_key}, "
                                           f"the played pair's best fit {p.root_degree}"))
    return out
