"""The plain batch compose writes the resolved .brief beside the .note, so a batch bundle
reproduces its run (SOP: full bundles carry the .brief -- runbook S2). The falsifiable
counter-fixture is the old behaviour, where only --publish wrote a .brief and a plain compose
left none.
"""

import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

from compose_run import _SeedTask, _compose_seed  # noqa: E402


def check_plain_batch_writes_the_brief_beside_the_note(tmp_path) -> None:
    task = _SeedTask(
        brief_dict={"genre": "prelude", "home_key": "C"}, seed=1000, out=tmp_path,
        tempo=None, bars=None, humanise=None, annotate=False, pdf=False, target=None,
    )
    _compose_seed(task)
    briefs = list(tmp_path.glob("*.brief"))
    assert briefs, (
        f"the plain batch wrote no .brief to {tmp_path}: "
        f"{sorted(p.name for p in tmp_path.iterdir())}")
    assert briefs[0].with_suffix(".note").exists(), "the .brief must sit beside its .note"
    data = yaml.safe_load(briefs[0].read_text(encoding="utf-8"))
    assert isinstance(data, dict) and data.get("genre") == "prelude", data
    # the prelude states no subject, so the piece played no library row
    assert "drawn_subject" in data and data["drawn_subject"] is None, data
