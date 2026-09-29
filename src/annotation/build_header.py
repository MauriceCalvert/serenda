"""The plan header block (annotation.md S4): field-by-field from the plan,
brief and scores.

Every value is ASCII-canonical; keys are stored as key strings (`Eb`, `D#m`)
and the sink upgrades the accidental. The scores rows are a diagnostic
dashboard, never a gate -- `hard_fault_count` is a COUNT and prints as an
integer (the source `as_dict()` widens it to float for a uniform trace dict).
"""

from annotation import vocab
from common import voice_layout
from common.voice_layout import VoiceLayout
from annotation.model import PlanHeader, ScoreLine
from annotation.provenance import Provenance
from common.domain import FormalPlan, Note, ResolvedBrief
from common.domain_formation import Formation
from common.formation_binding import default_instrument
from scorer.evaluation_scorer import PieceScores


def _force(brief: ResolvedBrief) -> str:
    """The Instrumentation axis value (S4): a bare keyboard render is `keyboard`; a
    consort binding (instrumentation / consort) is `consort`. Never a keyboard render
    mislabelled as a consort."""
    consort: bool = brief.instrumentation is not None or brief.consort is not None
    return "consort" if consort else "keyboard"


def _instrument(brief: ResolvedBrief) -> str:
    """The sounding instrument(s) (S4): the consort name when one is bound, else
    the per-voice instrumentation consort (distinct instruments joined), else the default
    binding's instrument (`data/formations/_defaults.yaml`, the scoring a consort-less piece
    composes on; read from data, never named here, M011). Sourced from the actual binding --
    replaces the retired scalar instrument_profile.name, which labelled every consort a
    `harpsichord`."""
    if brief.consort is not None:
        return brief.consort
    if brief.instrumentation is not None:
        return " + ".join(dict.fromkeys(brief.instrumentation))   # order-preserving unique
    instrument: str = default_instrument()
    return instrument


def _opening_register(notes: list[Note]) -> str:
    """The first note of the TOP voice -- the first sounding part in part order (the highest seat before T1's home
    windows, as the smoothness gloss names them, S1.0 C22) -- as a scientific pitch name (S7)."""
    assert notes, "no notes -- cannot state the opening register"
    sounding: set[int] = {n.voice for n in notes}
    top: int = min(sounding)
    first: Note = min((n for n in notes if n.voice == top), key=lambda n: (n.onset, n.pitch))
    return vocab.pitch_name(first.pitch)


def _tempo(brief: ResolvedBrief, tempo_bpm: int) -> str:
    """`term (bpm)` when the affect names a tempo term, else the bpm alone --
    the word is never fabricated (#0065)."""
    if brief.tempo_term is None:
        return str(tempo_bpm)
    return f"{brief.tempo_term} ({tempo_bpm})"


def _score_lines(scores: PieceScores, layout: VoiceLayout, formation: Formation) -> tuple[ScoreLine, ...]:
    lines: list[ScoreLine] = []
    for name, value in scores.as_dict().items():
        if name == "hard_fault_count":
            lines.append(ScoreLine(name, str(int(value)), vocab.SCORE_GLOSS[name]))
            continue
        if name.startswith("smoothness_v"):
            voice: int = int(name[len("smoothness_v"):])
            # `smoothness_v{k}` numbers the k-th SEATED voice (evaluation_scorer); that part is named by its label
            # (nvoice_parts.md S10.6 item 87)
            gloss: str = f"step-fraction, {formation.label_of(layout.present[voice])} (voice {voice})"
            lines.append(ScoreLine(name, f"{value:.4f}", gloss))
            continue
        lines.append(ScoreLine(name, f"{value:.4f}", vocab.SCORE_GLOSS[name]))
    return tuple(lines)


def build_header(
    *,
    plan: FormalPlan,
    brief: ResolvedBrief,
    scores: PieceScores,
    notes: list[Note],
    tempo_bpm: int,
    provenance: Provenance,
    key_areas: tuple[tuple[int, str], ...],
    tension_arc: tuple[float, ...],
    region_count: int,
    formation: Formation,
) -> PlanHeader:
    """One header, generated from the plan / brief / scores (S4). The baseline
    (S7): the first three fields state the Occasion/Form/Idiom, the Key states
    the home key -- the initial value of every layer that never changes. A score
    row names a part by *formation*'s label for it."""
    occasion: str = brief.occasion if brief.occasion else brief.genre
    idiom: str = brief.idiom if brief.idiom is not None else "-"
    fields: tuple[tuple[str, str], ...] = (
        ("Occasion", occasion),
        ("Form", brief.composition_model),
        ("Idiom", idiom),
        ("Affect", brief.affect),
        ("Key", vocab.key_words(brief.home_key)),
        ("Metre", f"{brief.metre[0]}/{brief.metre[1]}"),
        ("Bars", str(plan.total_bars)),
        ("Voices", str(plan.voice_count)),
        ("Tempo", _tempo(brief, tempo_bpm)),
        ("Harmonic rhythm", brief.harmonic_rhythm),
        ("Scope", brief.scope),
        ("Force", _force(brief)),
        ("Instrument", _instrument(brief)),
        ("Opening register", _opening_register(notes)),
    )
    provenance_fields: tuple[tuple[str, str], ...] = (
        ("seed", str(provenance.seed)),
        ("gen", provenance.gen_commit),
        ("brief", provenance.brief_hash),
        ("", provenance.date),           # the bare date closes the line (S4)
    )
    return PlanHeader(
        fields=fields,
        key_areas=key_areas,
        tension_arc=tension_arc,
        region_count=region_count,
        provenance=provenance_fields,
        scores=_score_lines(scores, voice_layout.from_present(indices={n.voice for n in notes}), formation),
    )
