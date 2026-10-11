"""The line's least EXCURSION above the arc's apex over its compass-valid octaves -- the perforation check's reading
(``weave_register_check``, ``weave_fidelity_register``), not the deployment seat. Split out of ``weave_place`` at the
M008 gate when its seat learned the drawn homes (plan_execute.md S7.3.1)."""
from weave.weave_line import WeaveLine
from weave.weave_place import SEAT_OCTAVES, Band, realized_midis


def min_apex_excursion(*, line: WeaveLine, key: str, level: int, compass: Band, apex: int) -> int:
    """The SMALLEST top-excursion above ``apex`` any compass-valid octave of ``line`` achieves --
    ``0`` if the line fits entirely under the apex somewhere, positive if it pierces the apex in every
    octave. The perforation check reads this (a line's best case against the arch), NOT the deployment
    seat (which trades a small overshoot for register balance). Asserts the line fits the compass."""
    best: int | None = None
    for octave in SEAT_OCTAVES:
        midis: list[int] = realized_midis(line, key, octave, level)
        top, bot = max(midis), min(midis)
        if bot < compass[0] or top > compass[1]:
            continue
        excursion: int = max(0, top - apex)
        best = excursion if best is None else min(best, excursion)
    assert best is not None, f"no compass seat for {line.name}@{level:+d} in {compass} ({key})"
    return best
