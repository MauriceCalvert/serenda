"""Mine an invertible subject+answer+countersubject pair from a real Bach
2-voice imitative opening -- the mined replacement for the CP-SAT generator.

Bach's counterpoint is invertible by construction, so the pair is ADOPTED and
VERIFIED (D013 parallel-clean), never solved. Major keys only for now (a
mined chromatic note rides GeneratedSubjectPair.*_alteration; minor keys and
the development entries' alteration are follow-ups).
"""

from fractions import Fraction

from checker.piece_checker_parallels import find_pair_parallels
from common.domain import GeneratedSubjectPair, Note, SubjectZones
from theory.harmony_scale import KEY_PC
from theory.metre import is_compound_metre
from subject_mining.degrees import reduce_line
from subject_mining.mine_voices import MinedNote, exposition_voices
from subject_mining.note_parse import header_int

_GRID_MIN: Fraction = Fraction(1, 16)   # the engine's rhythmic floor
_MAX_CHROMATIC: int = 4                  # cap on snapped chromatics per pair
_MIN_ANSWER_MATCH: int = 4              # contour intervals a real answer shares


def _major_root(header: dict[str, str]) -> int | None:
    """Root pitch class for a MAJOR-key opening, or None (minor deferred)."""
    if header.get("infermode") != "major":
        return None
    return KEY_PC.get(header.get("inferpitch", ""))


def _is_real_answer(subject_pl: list[int], answer_pl: list[int]) -> bool:
    """True if the follower's entry is a genuine ANSWER: its contour matches the
    subject's (a transposition), allowing up to two tonal-answer mutations."""
    subj: list[int] = [subject_pl[i + 1] - subject_pl[i] for i in range(len(subject_pl) - 1)]
    ans: list[int] = [answer_pl[i + 1] - answer_pl[i] for i in range(len(answer_pl) - 1)]
    n: int = min(len(subj), len(ans))
    if n < _MIN_ANSWER_MATCH:
        return False
    return sum(1 for i in range(n) if subj[i] == ans[i]) >= n - 2


def _voice_notes(window: list[MinedNote], voice: int) -> list[Note]:
    """MinedNotes -> checker Notes (pitch-only fields matter for D013)."""
    return [Note(pitch=m, onset=o, duration=d, voice=voice, degree=1)
            for o, d, m in window]


def _zones(n: int) -> SubjectZones:
    """Heuristic head/spin/cadence boundaries for an n-note subject."""
    kopf: int = max(2, round(n * 0.25))
    fort: int = min(n - 1, max(kopf + 1, round(n * 0.7)))
    return SubjectZones(kopfmotiv_end=kopf, fortspinnung_end=fort, kadenz_end=n, codetta_end=None)


def _grid_fits(subject: list[MinedNote], counter: list[MinedNote]) -> bool:
    return all(dur >= _GRID_MIN for _, dur, _ in subject + counter)


def mine_pair(
    header: dict[str, str],
    rows: list[dict[str, str]],
) -> GeneratedSubjectPair | None:
    """A GeneratedSubjectPair mined from a Bach 2-voice opening, or None when it
    is not a clean, grid-fitting, major-key fugal exposition."""
    root_pc: int | None = _major_root(header)
    if root_pc is None:
        return None
    metre: tuple[int, int] = (header_int(header, "timenum", 4), header_int(header, "timeden", 4))
    # Through `theory.metre`, never a local copy. The copy this replaces read
    # `den == 8 and num % 3 == 0`, which drops the canonical predicate's `num > 3` and so
    # rejected simple triple 3/8 as compound -- two predicates for one concept, with the
    # wrong one deciding what may be composed (#0234). It cost BWV 774 and 777.
    if is_compound_metre(metre=metre):
        return None  # compound metre: the cadence engine has no realisation
    voices = exposition_voices(rows)
    if voices is None:
        return None
    subject, answer, counter, entry = voices
    bar: Fraction = Fraction(metre[0], metre[1])
    if not (Fraction(1, 2) <= entry <= 3 * bar):
        return None
    if len(subject) < 5 or len(counter) < 3 or len(answer) < 5 or not _grid_fits(subject, counter):
        return None
    s_deg, s_pl, s_alt, s_ch = reduce_line([m for _, _, m in subject], root_pc)
    c_deg, c_pl, c_alt, c_ch = reduce_line([m for _, _, m in counter], root_pc)
    a_deg, a_pl, _a_alt, _a_ch = reduce_line([m for _, _, m in answer], root_pc)
    if s_ch + c_ch > _MAX_CHROMATIC or not _is_real_answer(s_pl, a_pl):
        return None
    # Bach's answer+CS are invertible by construction; VERIFY they are D013
    # parallel-clean and drop the pair otherwise (never solve/repair).
    if find_pair_parallels(a_notes=_voice_notes(answer, 0), b_notes=_voice_notes(counter, 1)):
        return None
    home_key: str = header.get("inferpitch", "C")
    return GeneratedSubjectPair(
        subject_degrees=s_deg, subject_durations=[d for _, d, _ in subject],
        answer_degrees=a_deg, answer_durations=[d for _, d, _ in answer], answer_type="real",
        cs1_degrees=c_deg, cs1_durations=[d for _, d, _ in counter],
        cs2_degrees=None, cs2_durations=None,
        subject_pitch_levels=s_pl, cs1_pitch_levels=c_pl, cs2_pitch_levels=None,
        zones=_zones(len(s_deg)), home_key=home_key, metre=metre,
        cs1_transform="mined", cell_catalogue=None, cell_tables=None,
        gesture=f"mined:{header.get('sourceFile', '?')}",
        subject_alteration=s_alt, cs1_alteration=c_alt)
