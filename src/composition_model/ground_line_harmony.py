"""The chord over each window of a ground statement, DERIVED from its bass path (`docs/Tier3_Design/chaconne/_readme.md`
S8.2; the rules in the slice's `harmony.yaml`).

The rules apply in order -- the cadence, its approach, a pedal, a leading tone, a chromatic descent, a repeat, a step by
the rule of the octave, a leap -- and the first that matches decides a window. A FIGURE names intervals above the bass,
counted on the mode's natural scale from the bass's scale degree (`#` raises one); an APPLIED chord is a set of
semitones above the bass. A chord is returned as pitch classes above the statement's tonic.
"""
from __future__ import annotations

from composition_model.ground_line_rules import GroundLineRules
from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_SCALE_ST

_SCALES: dict[str, tuple[int, ...]] = {"minor": MINOR_SCALE_ST, "major": MAJOR_SCALE_ST}
_STEPS = 7
_PITCH_CLASSES = 12
_UP = (1, 2)
_DOWN = (_PITCH_CLASSES - 1, _PITCH_CLASSES - 2)
_SEMITONE_DOWN = _PITCH_CLASSES - 1
_DOMINANT = 5
_SEVENTH = 7
_APPLIED = "applied"
_HOLD = "hold"


def window_chords(*, path: tuple[int, ...], mode: str, cadence_mode: str,
                  rules: GroundLineRules) -> tuple[frozenset[int], ...]:
    """The chord over every window of `path` in `mode`; the cadence window reads `cadence_mode`."""
    chords: list[frozenset[int]] = []
    cadence = rules.value("harmony", "rules", "cadence")
    for index, bass in enumerate(path):
        sounding = cadence_mode if index == cadence["window"] else mode
        figure = cadence["figure"] if index == cadence["window"] else _figure(
            index=index, path=path, mode=mode, rules=rules)
        chords.append(chords[-1] if figure == _HOLD else _realise(figure=figure, bass=bass, mode=sounding, rules=rules))
    return tuple(chords)


def _degree(*, bass: int, mode: str, rules: GroundLineRules) -> tuple[int, int]:
    degree, alteration = rules.value("harmony", "degrees", mode)[bass]
    return degree, alteration


def _figure(*, index: int, path: tuple[int, ...], mode: str, rules: GroundLineRules) -> str:
    """The first rule that matches window `index`: its figure, `applied`, or `hold`."""
    bass = path[index]
    degree, alteration = _degree(bass=bass, mode=mode, rules=rules)
    approach = rules.value("harmony", "rules", "approach")
    if index == approach["window"] and degree in approach["by_degree"][mode]:
        return approach["by_degree"][mode][degree]
    pedal = _pedal(index=index, path=path, rules=rules)
    if pedal is not None:
        return rules.value("harmony", "rules", "pedal")["dominant"][mode] if pedal == "root" and degree == _DOMINANT \
            else rules.value("harmony", "rules", "pedal")["alternate"][pedal != "root"]
    rising = index + 1 < len(path) and (path[index + 1] - bass) % _PITCH_CLASSES == 1  # lawcheck: L028 pitch-class fold
    if rising and (alteration > 0 or (mode == "major" and degree == _SEVENTH)):
        return _APPLIED
    descent = _descent(index=index, path=path, mode=mode, rules=rules)
    if descent is not None:
        chromatic = rules.value("harmony", "rules", "chromatic_descent")
        return chromatic["dominant"][mode] if descent == "dominant" else chromatic["figure"]
    move = None if index == 0 else (bass - path[index - 1]) % _PITCH_CLASSES  # lawcheck: L028 pitch-class fold
    if move == 0:
        return _HOLD
    if move in _UP or move in _DOWN:
        direction = "ascending" if move in _UP else "descending"
        return rules.docs["harmony"]["rules"]["octave"][mode][direction]["value"][degree]
    leap = rules.value("harmony", "rules", "leap")
    return leap["dominant"][mode] if degree == _DOMINANT else leap["by_degree"][degree]


def _pedal(*, index: int, path: tuple[int, ...], rules: GroundLineRules) -> str | None:
    """`root` or `six_four` for a window inside a run of `run` or more equal windows, alternating from root."""
    start, end = index, index
    while start > 0 and path[start - 1] == path[index]:
        start -= 1
    while end + 1 < len(path) and path[end + 1] == path[index]:
        end += 1
    if end - start + 1 < rules.value("harmony", "rules", "pedal")["run"]:
        return None
    return "six_four" if (index - start) % 2 else "root"  # lawcheck: L028 the pedal alternates window by window


def _descent(*, index: int, path: tuple[int, ...], mode: str, rules: GroundLineRules) -> str | None:
    """`member` or `dominant` for a window of a chromatic descent after its first window, else None."""
    def falls(a: int, b: int) -> bool:
        return (path[b] - path[a]) % _PITCH_CLASSES in (0, _SEMITONE_DOWN)  # lawcheck: L028 pitch-class fold

    start = index
    while start > 0 and falls(start - 1, start) and _degree(bass=path[start - 1], mode=mode, rules=rules)[0] != _DOMINANT:
        start -= 1
    end = index
    while end + 1 < len(path) and falls(end, end + 1) and _degree(bass=path[end], mode=mode, rules=rules)[0] != _DOMINANT:
        end += 1
    semitones = sum(1 for a in range(start, end) if path[a] != path[a + 1])
    if index == start or semitones < rules.value("harmony", "rules", "chromatic_descent")["run"]:
        return None
    if path[index - 1] == path[index] and _degree(bass=path[index], mode=mode, rules=rules)[0] == _DOMINANT:
        return None
    return "dominant" if _degree(bass=path[index], mode=mode, rules=rules)[0] == _DOMINANT else "member"


def _realise(*, figure: str, bass: int, mode: str, rules: GroundLineRules) -> frozenset[int]:
    """The pitch classes above the tonic that `figure` names over `bass`."""
    if figure == _APPLIED:
        return frozenset((bass + s) % _PITCH_CLASSES for s in rules.value("harmony", "rules", "leading_tone")["applied"])  # lawcheck: L028 pitch-class fold
    degree, _ = _degree(bass=bass, mode=mode, rules=rules)
    scale = _SCALES[mode]
    tones = {bass}
    for token in str(figure).split("/"):
        raised = token.startswith("#")
        step = (degree - 1 + int(token.lstrip("#")) - 1) % _STEPS  # lawcheck: L028 diatonic-degree wrap
        tones.add((scale[step] + raised) % _PITCH_CLASSES)  # lawcheck: L028 pitch-class fold
    return frozenset(tones)
