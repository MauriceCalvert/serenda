"""The per-composer gesture GRAMMAR: a frozen A003 data contract (finding #118, D2).

The mined statistics of one composer's two-voice texture, frozen into YAML (corpus =
data, not a runtime sampler): per-voice marginal verb frequencies, per-voice tonal +
rhythm bigram SUCCESSION tables, the CONVERSATION table P(bass_rhythm |
melody_rhythm), and the IMITATION degree + bass-sustain fraction. All counts are
integer (the mined data); deployment (D3) reads them and selects DETERMINISTICALLY
by position via ``ordered_preference`` -- never rng.choices (A005; the runtime-Markov
ceiling prove_v2 hit). The loader validates defensively (A003): a malformed grammar
raises, it does not degrade.
"""

from dataclasses import dataclass

import yaml

from analysis.gesture_grammar_verbs import GEN_RHYTHM, GEN_TONAL

_VOICES: tuple[str, str] = ("melody", "bass")


@dataclass(frozen=True)
class GestureGrammar:
    """One composer's frozen grammar. ``marginals``/``succession``/``conversation``
    hold integer COUNTS (the mined data); ``imitation`` two [0,1] floats."""

    composer: str
    pieces: int
    marginals: dict     # {voice: {"tonal": {verb: count}, "rhythm": {verb: count}}}
    succession: dict    # {voice: {"tonal": {from: {to: count}}, "rhythm": {...}}}
    conversation: dict  # {melody_rhythm: {bass_rhythm: count}}
    imitation: dict     # {"degree": float, "bass_sustain": float}


def ordered_preference(counts: dict[str, int]) -> list[str]:
    """The frozen DETERMINISTIC selection order for a count table: verbs by
    descending count, ties broken by verb name -- the freeze-not-sample rule (no
    RNG). Deployment picks along this order by position (V001)."""
    return sorted(counts, key=lambda verb: (-counts[verb], verb))


def _check_counts(counts: dict, valid: tuple[str, ...], where: str) -> None:
    for verb, count in counts.items():
        assert verb in valid, f"{where}: unknown verb {verb!r} (valid: {valid})"
        assert isinstance(count, int) and count >= 0, (
            f"{where}: count for {verb!r} must be a non-negative int, got {count!r}")


def _check_bigrams(table: dict, frm_valid: tuple[str, ...], to_valid: tuple[str, ...],
                   where: str) -> None:
    for frm, tos in table.items():
        assert frm in frm_valid, f"{where}: unknown from-verb {frm!r}"
        _check_counts(tos, to_valid, f"{where}[{frm}]")


def _validate(g: GestureGrammar) -> None:
    """Falsifiable structural checks (A003): known voices, known verbs, sane
    imitation. Every corrupt shape a fixture feeds must raise here."""
    assert g.pieces >= 1, f"grammar {g.composer!r}: pieces must be >= 1, got {g.pieces}"
    for voice in _VOICES:
        assert voice in g.marginals, f"grammar {g.composer!r}: no marginals for {voice}"
        _check_counts(g.marginals[voice]["tonal"], GEN_TONAL, f"{voice} marginal tonal")
        _check_counts(g.marginals[voice]["rhythm"], GEN_RHYTHM, f"{voice} marginal rhythm")
        _check_bigrams(g.succession[voice]["tonal"], GEN_TONAL, GEN_TONAL, f"{voice} succ tonal")
        _check_bigrams(g.succession[voice]["rhythm"], GEN_RHYTHM, GEN_RHYTHM, f"{voice} succ rhythm")
    _check_bigrams(g.conversation, GEN_RHYTHM, GEN_RHYTHM, "conversation")
    for key in ("degree", "bass_sustain"):
        assert 0.0 <= g.imitation[key] <= 1.0, (
            f"grammar {g.composer!r}: imitation {key}={g.imitation[key]} not in [0,1]")


def load_grammar(path: str) -> GestureGrammar:
    """Load + validate a grammar YAML (raises on malformed -- A003 defensive)."""
    with open(path, encoding="utf-8") as handle:
        raw = yaml.safe_load(handle)
    assert isinstance(raw, dict), f"{path}: grammar is not a mapping"
    grammar = GestureGrammar(
        composer=raw["composer"], pieces=raw["pieces"], marginals=raw["marginals"],
        succession=raw["succession"], conversation=raw["conversation"],
        imitation=raw["imitation"])
    _validate(grammar)
    return grammar


def save_grammar(g: GestureGrammar, path: str) -> None:
    """Serialise a grammar to YAML (block style, stable key order)."""
    doc = {"composer": g.composer, "pieces": g.pieces, "marginals": g.marginals,
           "succession": g.succession, "conversation": g.conversation,
           "imitation": g.imitation}
    with open(path, "w", encoding="utf-8") as handle:
        yaml.safe_dump(doc, handle, sort_keys=False, default_flow_style=False,
                       allow_unicode=False)
