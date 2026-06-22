"""Key-transform arithmetic for the grammar's tonicization productions.

A KeyTransform re-roots a tonal region in a new key. The chromatic engine
(s3.3) reaches arbitrarily remote keys by STACKING these local moves, so the
arithmetic here is the whole chromatic vocabulary. The diatonic moves
(fifth, relative) duplicate key_planner's intent; they are re-expressed here
as data-dispatched transforms so the chromatic moves (chromatic mediant,
tritone pivot) sit in the same closed table (A001: declarative dispatch, not
an if-chain on transform kind).
"""

from subject_generator.harmony import parse_key

from chromatic.cp_types import KeyTransform

# Pitch-class -> root name accepted by subject_generator.harmony.KEY_PC.
# Spelling is cosmetic downstream (consumers read pitch classes); these
# roots all round-trip through parse_key.
_PC_TO_ROOT: tuple[str, ...] = (
    "C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B",
)

# Chromatic-mediant parameter -> (semitone offset from tonic, result mode).
# Only b6 is used by the shipped grammar; the others are present so the
# closed table covers the standard mediant set without code edits (A003).
_CHROMATIC_MEDIANT: dict[str, tuple[int, str]] = {
    "b6":  (8, "major"),   # bVI  - the classic flat-submediant mediant
    "b3":  (3, "major"),   # bIII
    "#3":  (4, "minor"),   # iii# (sharp mediant)
    "#6":  (9, "major"),   # VI
}


def _name_for(pc: int, mode: str) -> str:
    """A key string for pitch class *pc* in *mode*."""
    root: str = _PC_TO_ROOT[pc % 12]
    return f"{root}m" if mode == "minor" else root


def _identity(pc: int, mode: str, _param: str) -> tuple[int, str]:
    return pc, mode


def _fifth(pc: int, mode: str, param: str) -> tuple[int, str]:
    assert param in ("up", "down"), f"fifth transform param {param!r} not up/down"
    return (pc + 7 if param == "up" else pc + 5) % 12, mode


def _relative(pc: int, mode: str, _param: str) -> tuple[int, str]:
    if mode == "major":
        return (pc + 9) % 12, "minor"
    return (pc + 3) % 12, "major"


def _chromatic_mediant(pc: int, _mode: str, param: str) -> tuple[int, str]:
    assert param in _CHROMATIC_MEDIANT, (
        f"chromatic_mediant degree {param!r} not in {sorted(_CHROMATIC_MEDIANT)}"
    )
    offset, result_mode = _CHROMATIC_MEDIANT[param]
    return (pc + offset) % 12, result_mode


def _enharmonic_pivot(pc: int, mode: str, param: str) -> tuple[int, str]:
    assert param == "tritone", f"enharmonic_pivot interval {param!r} not tritone"
    return (pc + 6) % 12, mode


# Closed dispatch table: kind -> arithmetic. The grammar's key_transform.kind
# must be a key of this table (asserted on apply), so an unknown transform is
# a loud construction error, not silent misbehaviour.
_TRANSFORMS = {
    "identity":         _identity,
    "fifth":            _fifth,
    "relative":         _relative,
    "chromatic_mediant": _chromatic_mediant,
    "enharmonic_pivot": _enharmonic_pivot,
}


def apply_transform(key: str, transform: KeyTransform) -> str:
    """The key reached from *key* by *transform*."""
    assert transform.kind in _TRANSFORMS, (
        f"unknown key_transform kind {transform.kind!r}; "
        f"known: {sorted(_TRANSFORMS)}"
    )
    pc, mode = parse_key(key=key)
    new_pc, new_mode = _TRANSFORMS[transform.kind](pc, mode, transform.param)
    return _name_for(pc=new_pc, mode=new_mode)
