"""The workflow hand-off contract: `analysis.workflow_args` (#0276).

A workflow is launched with `{repo_root, slice}` and rebuilds every path from that
address, so the LAUNCH can no longer detect a slice folder that has drifted -- there is
nothing in the call left to be wrong. `load_args` is where that detection went, and a
loader nothing has ever rejected certifies nothing: every accept case below is paired with
a fixture it MUST refuse.

The folder these break is `workflow_args_fixture.py`. The other two halves of the same
contract have their own modules: `workflow_scripts_test.py` holds the JS side of the layout,
and `workflow_sample_test.py` the sample the payload carries.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from analysis.workflow_args import (ARGS_KEYS, KINDS, args_path, load_args, payload_path,
                                    slice_dir)
from tests.analysis.workflow_args_fixture import NUMS, rewrite, slice_folder


class CheckTheLoaderAcceptsAWellFormedSlice:

    def check_a_complete_folder_loads(self, tmp_path) -> None:
        payload = load_args(str(slice_folder(tmp_path / "preludes")))
        assert payload["nums"] == NUMS
        assert len(payload["feats"]) == len(NUMS)
        assert set(payload) == set(ARGS_KEYS)

    def check_the_per_movement_feature_row_is_on_disk(self, tmp_path) -> None:
        """The row the PROFILE agent opens for itself -- the reason the script no longer
        needs the feature table, and therefore the reason the launch is O(1)."""
        folder = slice_folder(tmp_path / "preludes")
        row = json.loads(Path(payload_path(str(folder), "feats", 42)).read_text("utf-8"))
        assert row["n"] == 42
        assert row["imit"] is None, "a null lag must survive the write as null, not 0"
        assert row["curr"] == "16th"
        assert row["work_genre"] == "", "an empty work_genre is a legal value, not absence"

    def check_the_layout_is_derived_from_the_address_alone(self, tmp_path) -> None:
        """What replaces the three `{id -> absolute path}` maps: `repo_root` + the slice
        name + the roster is all the addressing there ever was."""
        folder = slice_dir(str(tmp_path), "preludes")
        assert folder == os.path.join(str(tmp_path), "data", "mined", "preludes")
        assert payload_path(folder, "opening", 42).endswith(
            os.path.join("preludes", "payload", "opening", "42.note"))
        assert payload_path(folder, "form", 42).endswith(os.path.join("form", "42.txt"))
        assert payload_path(folder, "tier2", 42).endswith(os.path.join("tier2", "42.txt"))
        assert payload_path(folder, "feats", 42).endswith(os.path.join("feats", "42.json"))


class CheckTheLoaderRejectsADriftedSlice:
    """Each fixture is a way the agent step could otherwise have analysed the wrong music
    -- or nothing -- and reported a dossier about it."""

    def check_a_truncated_args_json_is_refused(self, tmp_path) -> None:
        folder = slice_folder(tmp_path / "preludes")
        path = Path(args_path(str(folder)))
        path.write_text(path.read_text(encoding="utf-8")[:400], encoding="utf-8")
        with pytest.raises(json.JSONDecodeError):
            load_args(str(folder))

    def check_an_empty_args_json_is_refused(self, tmp_path) -> None:
        folder = slice_folder(tmp_path / "preludes")
        Path(args_path(str(folder))).write_text("", encoding="utf-8")
        with pytest.raises(AssertionError, match="did not finish"):
            load_args(str(folder))

    def check_a_missing_args_json_is_refused(self, tmp_path) -> None:
        folder = slice_folder(tmp_path / "preludes")
        os.remove(args_path(str(folder)))
        with pytest.raises(AssertionError, match="missing"):
            load_args(str(folder))

    def check_a_feature_row_missing_a_key_is_refused(self, tmp_path) -> None:
        """The anchor tests `key_auth`; a row that lost it silently returns a movement to
        the agent's own judgement about its home key (#0255 all over again)."""
        folder = slice_folder(tmp_path / "preludes")
        rewrite(folder, lambda p: p["feats"][1].pop("key_auth"))
        with pytest.raises(AssertionError, match="key_auth"):
            load_args(str(folder))

    def check_a_feature_row_with_a_surprise_key_is_refused(self, tmp_path) -> None:
        folder = slice_folder(tmp_path / "preludes")
        rewrite(folder, lambda p: p["feats"][0].update({"tempo": 96}))
        with pytest.raises(AssertionError, match="tempo"):
            load_args(str(folder))

    def check_the_old_by_value_payload_is_refused(self, tmp_path) -> None:
        """A folder written before #0276 carries `repo_root` and the three path maps, and
        those paths are rooted in whatever checkout produced it -- the preludes' named a
        WORKTREE. Re-run the payload leg; do not repoint it."""
        folder = slice_folder(tmp_path / "preludes")
        rewrite(folder, lambda p: p.update({"repo_root": "D:/gone",
                                             "opening_notes": {"7": "D:/gone/7.note"}}))
        with pytest.raises(AssertionError, match="REMOVED at #0276"):
            load_args(str(folder))

    def check_a_roster_out_of_order_is_refused(self, tmp_path) -> None:
        """What a lossy read looks like: the workflow asserts the same on its side, so the
        two ends agree on what a faithful roster is."""
        folder = slice_folder(tmp_path / "preludes")
        rewrite(folder, lambda p: p.update({"nums": [42, 7, 913]}))
        with pytest.raises(AssertionError, match="ascending"):
            load_args(str(folder))

    def check_a_duplicated_movement_is_refused(self, tmp_path) -> None:
        folder = slice_folder(tmp_path / "preludes")
        rewrite(folder, lambda p: p.update({"nums": [7, 7, 913]}))
        with pytest.raises(AssertionError, match="ascending"):
            load_args(str(folder))

    def check_a_roster_the_feature_table_does_not_match_is_refused(self, tmp_path) -> None:
        folder = slice_folder(tmp_path / "preludes")
        rewrite(folder, lambda p: p["feats"].pop())
        with pytest.raises(AssertionError, match="feature rows"):
            load_args(str(folder))

    def check_an_empty_roster_is_refused(self, tmp_path) -> None:
        """An empty selection is an error, never an empty analysis reported as success."""
        folder = slice_folder(tmp_path / "preludes")
        rewrite(folder, lambda p: p.update({"nums": [], "feats": []}))
        with pytest.raises(AssertionError, match="non-empty"):
            load_args(str(folder))

    @pytest.mark.parametrize("kind", sorted(KINDS))
    def check_a_movement_with_no_payload_file_is_refused(self, tmp_path, kind: str) -> None:
        """The check the by-value payload could not make: it CARRIED the paths, so one
        that resolved to nothing was met by an agent as a quiet empty read."""
        folder = slice_folder(tmp_path / "preludes")
        os.remove(payload_path(str(folder), kind, 42))
        with pytest.raises(AssertionError, match="42"):
            load_args(str(folder))
