"""Phase 7 writes the grammar it mined, and the CLI can mine a slice (#0260, E007/E008).

HEAD serialised `grammar["imitation"]` with `json.dumps` under the whole grammar's
filename: 2 of the mine's 236 leaf scalars, 71 of its 5,675 bytes. What it dropped was
`marginals` + `succession` + `conversation` -- the per-voice figure vocabulary, the
succession bigrams and P(bass_rhythm | melody_rhythm), which IS the vocabulary tier the
gesture leg exists to extract -- plus `composer` and `pieces`, the two keys that disclose
an empty mine. Every `gesture_grammar.yaml` in the checkout held the same 2-key fragment,
and 25 of 68 addressable slices wrote a byte-identical 40-character file in which a reader
could not tell "mined 13 pieces, imitation degree 0.0" from "mined nothing".
"""
from __future__ import annotations

import os

import yaml

from analysis.gesture.gesture_mine import mine_composer, save_grammar
from analysis.io.corpus_reader import open_ro
from analysis.io.selection import Slice, select_movements

_KEYS = {"composer", "pieces", "marginals", "succession", "conversation", "imitation"}
# WTC I no. 2's prelude: TWO actuators, so the reduction accepts it and the mine is
# non-empty. Addressed by catalogue so it survives a rebuild -- the ids the finding also
# quoted do not.
_SLICE = Slice(name="bwv847", catalog="BWV", numbers=(847,), ordinals=(1,))
# WTC I no. 1's prelude: THREE actuators, so `melody_bass` rejects it and the mine is a
# legal, reportable zero. That is the state HEAD wrote as an undisclosed empty file.
_EMPTY = Slice(name="bwv846", catalog="BWV", numbers=(846,), ordinals=(1,))


def _movements(db: str, sl: Slice) -> tuple[int, ...]:
    conn = open_ro(db)
    chosen = tuple(sorted(select_movements(conn, sl).values()))
    conn.close()
    return chosen


def check_the_written_grammar_round_trips_to_all_six_keys(canonical_db, tmp_path) -> None:
    """MUST REJECT HEAD, which yields two keys."""
    grammar = mine_composer(canonical_db, "fixture",
                            movements=_movements(canonical_db, _SLICE))
    path = str(tmp_path / "g.yaml")
    save_grammar(grammar, path)
    loaded = yaml.safe_load(open(path, encoding="utf-8"))
    assert set(loaded) == _KEYS, sorted(loaded)
    assert loaded["composer"] == "fixture"
    assert isinstance(loaded["marginals"], dict) and loaded["marginals"]


def check_an_empty_mine_says_so_on_disk(canonical_db, tmp_path) -> None:
    """MUST REJECT THE UNDISCLOSED EMPTY. A slice with no eligible two-actuator movement
    is a LEGAL state -- phase 7's docstring says so and #0228 relaxed the assert for it --
    but the FILE must say it, not just the terminal. HEAD wrote a file in which the field
    does not exist."""
    grammar = mine_composer(canonical_db, "empty",
                            movements=_movements(canonical_db, _EMPTY))
    assert grammar["pieces"] == 0, "the fixture must actually mine nothing"
    path = str(tmp_path / "e.yaml")
    save_grammar(grammar, path)
    loaded = yaml.safe_load(open(path, encoding="utf-8"))
    assert "pieces" in loaded, "a reader must be able to see that nothing was mined"
    assert set(loaded) == _KEYS, "an empty mine is still a whole grammar document"


def check_a_zero_valued_measurement_is_not_an_error(canonical_db, tmp_path) -> None:
    """MUST NOT REJECT: a slice that mined real pieces whose imitation degree genuinely
    computes to 0.0 must still be written and must stay distinguishable from the empty
    case. Without this the checker degenerates into "0.0 is an error"."""
    grammar = mine_composer(canonical_db, "fixture",
                            movements=_movements(canonical_db, _SLICE))
    grammar = dict(grammar, imitation={"degree": 0.0, "bass_sustain": 0.0})
    path = str(tmp_path / "z.yaml")
    save_grammar(grammar, path)
    loaded = yaml.safe_load(open(path, encoding="utf-8"))
    assert loaded["imitation"] == {"degree": 0.0, "bass_sustain": 0.0}
    assert loaded["pieces"] >= 1, "a real mine with a zero measurement is not an empty one"


def check_the_cli_mines_the_slice_it_is_given(canonical_db, tmp_path, monkeypatch) -> None:
    """MUST REJECT A SLICE-BLIND CLI -- the same fixture shape #0228 used, applied to the
    caller it missed. Given a two-movement slice over a 1,313-movement corpus the CLI must
    mine that slice; HEAD passed no `movements` at all and mined the whole corpus."""
    import sys

    from analysis.gesture import gesture_mine
    seen: dict[str, object] = {}
    real = gesture_mine.mine_composer

    def spy(db_path, composer, *, movements=None):
        seen["movements"] = movements
        return real(db_path, composer, movements=movements)

    import tools.analysis.gesture_mine_cli as cli
    monkeypatch.setattr(cli, "mine_composer", spy)
    out = str(tmp_path / "cli.yaml")
    monkeypatch.setattr(sys, "argv", [
        "gesture_mine_cli", "--out", out, "--name", "fixture",
        "--corpus", os.path.dirname(canonical_db), "--db", os.path.basename(canonical_db),
        "--catalog", "BWV", "--numbers", "846"])
    assert cli.main() == 0
    assert seen["movements"] is not None, "the CLI mined the whole corpus, not the slice"
    assert len(seen["movements"]) == 2, seen["movements"]      # prelude + fugue
    assert set(yaml.safe_load(open(out, encoding="utf-8"))) == _KEYS


def check_an_unnamed_slice_still_means_the_whole_corpus(canonical_db, tmp_path,
                                                        monkeypatch) -> None:
    """MUST NOT REJECT: `movements=None` and `movements=()` are different answers --
    `mine_composer` asserts on an empty WHOLE-corpus mine and permits an empty SLICE, so a
    CLI that passed `()` for "no filters" would turn a broken corpus into a silent zero."""
    import sys

    import tools.analysis.gesture_mine_cli as cli
    seen: dict[str, object] = {}
    monkeypatch.setattr(cli, "mine_composer",
                        lambda db, name, *, movements=None: (
                            seen.update(movements=movements),
                            {"composer": name, "pieces": 0, "marginals": {},
                             "succession": {}, "conversation": {}, "imitation": {}})[1])
    monkeypatch.setattr(sys, "argv", [
        "gesture_mine_cli", "--out", str(tmp_path / "all.yaml"),
        "--corpus", os.path.dirname(canonical_db),
        "--db", os.path.basename(canonical_db)])
    assert cli.main() == 0
    assert seen["movements"] is None
