"""The prizes of a committed frame: the rows that meet the grail rung on their own profile."""
from pathlib import Path

from common.constants import INTRICACY_GRAIL
from subject_source_dcp_select import _library_rows, _meets_intricacy


def prize_rows(*, manifest: dict, manifest_path: Path) -> list[dict]:
    """Every committed row that meets the grail rung. The prize is the query `_meets_intricacy` answers over each row's
    own profile, never the manifest's stored `prizes:` list, which a re-layered frame (the 3-voice layer) may leave
    empty while its rows still certify the rung."""
    return [row for row in _library_rows(manifest=manifest, manifest_path=manifest_path)
            if _meets_intricacy(row=row, level=INTRICACY_GRAIL)]
