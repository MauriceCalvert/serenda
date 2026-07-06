"""MinedSubjectSource -- the injectable subject engine backed by mined Bach
expositions instead of CP-SAT (the subject_source.SubjectSource port).

Loads the committed data/mined_subjects/*.note fixtures once, mines each into a
GeneratedSubjectPair, and returns one deterministically per brief seed. A drop-in
replacement for DEFAULT_SUBJECT_SOURCE: `ImitativeModel.generate_pair(...,
subject_source=MinedSubjectSource())`.
"""

from common.constants import _ROOT
from common.domain import GeneratedSubjectPair, ResolvedBrief
from subject_mining.mine import mine_pair
from subject_mining.note_parse import parse_note

_PAIRS_DIR = _ROOT / "data" / "mined_subjects"


class MinedSubjectSource:
    """A SubjectSource whose `generate` returns a mined Bach subject+CS pair.
    The mined pairs are cached on first use (the fixtures are read-only)."""

    def __init__(self) -> None:
        self._pairs: list[GeneratedSubjectPair] | None = None

    def _load(self) -> list[GeneratedSubjectPair]:
        if self._pairs is not None:
            return self._pairs
        pairs: list[GeneratedSubjectPair] = []
        for path in sorted(_PAIRS_DIR.glob("*.note")):
            header, rows = parse_note(path=path)
            pair: GeneratedSubjectPair | None = mine_pair(header=header, rows=rows)
            if pair is not None:
                pairs.append(pair)
        assert pairs, (
            f"no mineable pairs under {_PAIRS_DIR}; the committed fixtures are "
            f"missing or none is a clean major-key 2-voice exposition"
        )
        self._pairs = pairs
        return pairs

    def generate(
        self,
        *,
        brief: ResolvedBrief,
        max_attempts: int | None = None,
    ) -> GeneratedSubjectPair:
        """Return a mined pair, selected deterministically by the brief seed.

        The mined pair carries its own key and metre; a caller composing a piece
        must resolve the brief to match (the piece-level wiring is separate)."""
        pairs: list[GeneratedSubjectPair] = self._load()
        return pairs[brief.seed % len(pairs)]
