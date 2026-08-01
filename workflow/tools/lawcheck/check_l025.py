"""L025 checker: no function may DERIVE an octave count and shift a pitch by it.

L025 forbids inferring a MIDI octave "from proximity, register bounds, prior pitch, or any
contextual guess". The shape this rejects is the one that actually landed and survived seven
weeks of review (#0229, `_thread_bar_octave`): compute HOW MANY octaves by dividing some
distance, clamp it, then transpose real pitches by that many octaves.

    k_ideal = (diff + 6) // 12          # how many octaves away is the previous note?
    k = max(k_min, min(k_max, k_ideal)) # clamped by register bounds
    shift = 12 * k                      # ...now move the notes

So a function is flagged when it BOTH floor-divides by an octave constant AND multiplies an
octave constant by a name -- "measure the gap in octaves, then move by that many". Either half
alone is ordinary arithmetic (a pitch-class fold, an octave-to-semitone conversion), so both
are required and the constant must be a bare 12 (semitones) or 7 (diatonic positions).

SCOPED TIGHTLY on purpose (the A001 precedent: false positives are the enemy). It therefore
does NOT catch the other L025 shape -- searching a range of octaves and keeping the one
nearest a target (`_skeleton._find_octave`). That is a real and much wider question, recorded
in #0229 rather than legislated here, because a checker that reddens the whole tree on the day
it lands gets switched off instead of obeyed.
"""
import ast

from violation import Violation

_LAW = "L025"
_OCTAVE_CONSTS: frozenset[int] = frozenset({12, 7})


def _octave_floordiv(node: ast.AST) -> bool:
    """`(a - b) // 12` -- measuring the DISTANCE BETWEEN TWO PITCHES in whole octaves.

    The dividend must contain a subtraction. That is what separates the illegal shape from
    its legal neighbours: `midi // 12` (a pitch-class fold) and `octave * 12` (converting a
    caller-owned octave) divide or scale a GIVEN value, never the gap between two pitches."""
    if not isinstance(node, ast.BinOp) or not isinstance(node.op, ast.FloorDiv):
        return False
    if not isinstance(node.right, ast.Constant) or node.right.value not in _OCTAVE_CONSTS:
        return False
    return any(
        isinstance(inner, ast.BinOp) and isinstance(inner.op, ast.Sub)
        for inner in ast.walk(node.left)
    )


def _octave_times_name(node: ast.AST) -> bool:
    """`12 * k` or `k * 12` -- turning an octave COUNT back into a transposition."""
    if not isinstance(node, ast.BinOp) or not isinstance(node.op, ast.Mult):
        return False
    left, right = node.left, node.right
    for const, other in ((left, right), (right, left)):
        if (isinstance(const, ast.Constant) and const.value in _OCTAVE_CONSTS
                and isinstance(other, ast.Name)):
            return True
    return False


def check(*, path: str, source: str) -> list[Violation]:
    """One violation per function that derives an octave count and shifts by it."""
    tree = ast.parse(source, filename=path)
    out: list[Violation] = []
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        body = list(ast.walk(fn))
        if not any(_octave_floordiv(n) for n in body):
            continue
        if not any(_octave_times_name(n) for n in body):
            continue
        out.append(Violation(
            law=_LAW, path=path, line=fn.lineno,
            message=(
                f"{fn.name}() measures a distance in octaves and transposes by that many "
                f"(L025). The octave belongs to the caller -- plan it, do not infer it "
                f"from proximity, prior pitch or register bounds"
            ),
        ))
    return out
