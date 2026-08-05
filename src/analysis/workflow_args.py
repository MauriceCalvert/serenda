"""The workflow hand-off CONTRACT: what phase 8 writes, and what a workflow may read.

`src/analysis/workflows/*.js` used to be handed the whole payload BY VALUE -- the caller
had to materialise `args.json` in its own context and re-emit it verbatim into each
`Workflow(...)` call, twice at `grammar` depth. At the inventions' 15 movements that was a
few thousand tokens; at the preludes' 92 it is 60KB of hand-transcribed floats with no
downstream check, so every slice the harness was built for was unreachable (#0276).

The correction is the one `analysis.io.selection` made when it stopped pinning movement ids
and started re-resolving a QUERY: **hand over the address, not the bytes.** A workflow is
launched with `{repo_root, slice}` and nothing else, which is O(1) in slice size forever.

Two facts make that possible, and this module holds both:

1. **The payload's addresses are derivable.** `opening_notes`, `form_digests` and
   `tier2_reports` were `{id -> absolute path}` maps -- 32KB of the 60KB -- rebuildable
   from `repo_root` + `slice` + the roster. They are no longer written; `payload_path`
   below is the one definition of the layout, and the JS spells the same rule.
2. **Nothing needs the payload in the SCRIPT.** The feature rows were only ever
   interpolated into agent prompts, and the agents have file tools. So each row is written
   beside the movement's other payload files and the agent that uses it opens it itself.
   Nothing is copied through a model, so nothing can be silently mangled by one.

What still crosses the boundary is the ROSTER -- the movement ids -- because a script
cannot list a directory. That is 92 integers rather than 60KB, and the workflow
cross-checks the count it was told against the number of files actually present.

The SAMPLE rides in the same file and is the other half of the same problem, arriving from
the other side (#0277): the per-movement agent phase is one agent per movement and its
profiles come back BY VALUE, so it reads `sample` while the mine keeps reading the whole
slice. `analysis.workflow_sample` decides it and says why; this module carries it and checks
it on the way back.

A schema-validated agent read of `feats` was the other candidate and is REFUSED: a schema
constrains shape, not values, so it would accept `axis: 0.28` where the file says `0.208`.
Automating the transcription is not removing it. Measured on the preludes: `imit` is null
in 62 of 92 rows, `curr` is a string that is `16th` in some rows and `0.0417` in others,
and `work_genre` is empty in 5 -- the three shapes a model most reliably normalises away.

`load_args` is the reader for both, and it is deliberately hostile: the slice folder is
committed data that outlives the run that wrote it, and a payload that has drifted from its
folder must fail here rather than produce a plausible analysis of the wrong movements.
"""
from __future__ import annotations

import json
import os

# The slice folder's layout, defined ONCE. `analysis.run.prepare` writes through it, the
# loader below checks against it, and `src/analysis/workflows/*.js` rebuilds the same paths
# from `{repo_root, slice}`. The JS spelling is a second copy that no import can prevent (a
# workflow script has no filesystem and no Python), so it names this module as its source
# and `load_args` is what proves the two agree.
MINED_ROOT = ("data", "mined")
PAYLOAD = "payload"
ARGS = "args.json"

OPENING = "opening"
FORM = "form"
TIER2 = "tier2"
FEATS = "feats"
# Every kind the payload writes per movement, and the suffix each carries.
KINDS: dict[str, str] = {OPENING: ".note", FORM: ".txt", TIER2: ".txt", FEATS: ".json"}

# Feat field -> the short key the workflow indexes by f.n (the old DATA_FEATS shape).
#
# It lives HERE rather than in the driver because it is the contract, not an implementation
# detail of one writer: the loader below validates against it, and a projection the reader
# does not know about is how a field is dropped silently.
#
# `mode` and `key_auth` joined it at #0255. The anchor in `form.js`/`opening.js` has always
# tested `f.key_auth` and this projection has never carried it, so the anchor returned ''
# for every movement ever prepared -- a socket built in July 2026 and fed exactly once, by
# a hand-enriched args.json. `key` alone is not enough for it: the agent is asked to
# produce a home key AND a mode, and an anchor stating the tonic while the mode is left to
# judgement is where #0232 measured the disagreements (17 of 77, "almost all of them the
# MODE").
PROJECT: dict[str, str] = {
    # `tempo` is NOT projected. The canonical corpus drops tempo entire (E13), so
    # `Feat.tempo` is 0 for every movement it can read -- and 0 is not "no tempo", it is a
    # number an agent would compare against. The PICK phase still asks for one and now says
    # plainly that it is an authoring proposal rather than a reading.
    "num": "n", "key": "key", "mode": "mode", "key_auth": "key_auth", "metre": "metre",
    "homorhythm": "homo", "fastest_currency": "curr", "running_share": "run",
    "treble_axis_share": "axis", "treble_max_pedal_run": "ped",
    "bass_step": "bassstep", "bass_leap": "bassleap", "imitation_lag": "imit",
    "treble_onsets": "treb", "bass_onsets": "bass",
    # The onsets in NEITHER named stream (#0256). `args.json` used to carry the two counts
    # without `total_notes`, so the shortfall was not computable from the payload the
    # model-interpretation leg actually reads: a reader saw 68:39 with no way to learn that
    # 21 further notes existed in the window (D003).
    "unnamed_onsets": "unnamed",
}

# The CATALOGUE address merged in beside the projection (#0226). A movement id does not
# survive a rebuild, so a payload keyed only on it cannot express a relation BETWEEN
# movements -- the agent could not be asked how a WTC prelude prepares its own fugue. A
# LEGACY corpus has no `vMovement` and therefore no address to give, so a row carries all
# six or none; a row carrying some is a writer that half-answered, and is rejected.
ADDRESS_KEYS: tuple[str, ...] = ("cat", "num", "ord", "title", "genre", "work_genre")

# What `args.json` holds, exactly. The three `{id -> absolute path}` maps and `repo_root`
# are GONE (#0276): they were two thirds of the file, they are derivable from the address
# the workflow is launched with, and the absolute paths pinned a committed slice folder to
# one machine's checkout -- the preludes' were rooted in a WORKTREE, which is by
# construction temporary. Extra keys are rejected rather than ignored, so a stale writer is
# loud.
ARGS_KEYS: tuple[str, ...] = ("workset", "label", "db", "nums", "sample", "feats")

_PROJECTED = frozenset(PROJECT.values())
_ADDRESSED = _PROJECTED | frozenset(ADDRESS_KEYS)


def slice_dir(repo_root: str, name: str) -> str:
    """`<repo_root>/data/mined/<name>` -- the slice's one data home."""
    assert name and not any(sep in name for sep in ("/", "\\")), (
        f"slice name {name!r} must be a bare folder name under data/mined/, not a path")
    return os.path.join(repo_root, *MINED_ROOT, name)


def payload_dir(folder: str, kind: str) -> str:
    """`<slice_dir>/payload/<kind>` for one of the four per-movement kinds."""
    assert kind in KINDS, f"payload kind must be one of {sorted(KINDS)}, got {kind!r}"
    return os.path.join(folder, PAYLOAD, kind)


def payload_path(folder: str, kind: str, num: int) -> str:
    """The per-movement file the agent that needs it opens for itself."""
    return os.path.join(payload_dir(folder, kind), f"{num}{KINDS[kind]}")


def args_path(folder: str) -> str:
    return os.path.join(folder, ARGS)


def write_feat_rows(folder: str, feats: list[dict]) -> int:
    """One `payload/feats/<n>.json` per movement -- the row the PROFILE agent reads.

    The aggregate stays in `args.json` for the taxonomy phase, which wants the whole table
    in one read; this is the same objects, per movement, so 92 profile agents do not each
    read a 33KB file to reach 350 bytes of it. One writer, called from `prepare`.
    """
    directory = payload_dir(folder, FEATS)
    os.makedirs(directory, exist_ok=True)
    for row in feats:
        num = row["n"]
        with open(payload_path(folder, FEATS, num), "w", encoding="utf-8") as handle:
            handle.write(json.dumps(row, indent=1))
    return len(feats)


def load_args(folder: str) -> dict:
    """Read and CHECK a slice's `args.json` against the folder it sits in.

    Every assertion here is a way the agent step could otherwise have analysed the wrong
    music without saying so: a truncated payload, a feature row missing the field an anchor
    tests, a roster naming a movement whose digest was never written. The slice folder is
    committed and outlives its run, so none of that is hypothetical.

    A truncated file raises `json.JSONDecodeError` from `json.loads` and that is left to
    propagate: it names the byte offset, the caller named the path, and wrapping it would
    need a try block this module does not earn (L001).
    """
    path = args_path(folder)
    assert os.path.isfile(path), (
        f"{path} is missing, so this slice folder has no workflow hand-off. Run "
        f"`python tools/analysis/run_cli.py --name <slice> --out {folder} ...` (or the "
        f"whole engine) to write it.")
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    assert text.strip(), f"{path} is empty; the run that wrote it did not finish."
    payload = json.loads(text)
    assert isinstance(payload, dict), (
        f"{path} must hold a JSON object, got {type(payload).__name__}")
    assert set(payload) == set(ARGS_KEYS), (
        f"{path} must hold exactly {sorted(ARGS_KEYS)}, got {sorted(payload)}. The "
        f"`repo_root` / `opening_notes` / `form_digests` / `tier2_reports` keys were "
        f"REMOVED at #0276 -- a workflow is launched with {{repo_root, slice}} and derives "
        f"the paths. Re-run the payload leg for this slice.")
    for field in ("workset", "label", "db"):
        value = payload[field]
        assert isinstance(value, str) and value, (
            f"{path}: {field!r} must be a non-empty string, got {value!r}")
    _check_roster(path, payload["nums"])
    _check_sample(path, payload["sample"], payload["nums"])
    _check_feats(path, payload["feats"], payload["nums"])
    _check_files(folder, payload["nums"])
    return payload


def _check_roster(path: str, nums: object) -> None:
    """The roster is the ONE thing a workflow's preamble copies, so its shape is a
    contract the JS asserts on the other side: strictly ascending positive ids."""
    assert isinstance(nums, list) and nums, (
        f"{path}: `nums` must be a non-empty list of movement ids, got {nums!r}. An empty "
        f"selection is an error, never an empty analysis reported as success.")
    assert all(isinstance(n, int) and not isinstance(n, bool) and n > 0 for n in nums), (
        f"{path}: every entry of `nums` must be a positive integer movement id, got "
        f"{[n for n in nums if not (isinstance(n, int) and not isinstance(n, bool) and n > 0)]}")
    assert all(later > earlier for earlier, later in zip(nums, nums[1:])), (
        f"{path}: `nums` must be strictly ascending and unique -- the workflow asserts the "
        f"same, because a re-ordered or duplicated roster is what a lossy read looks like.")


def _check_sample(path: str, sample: object, nums: list[int]) -> None:
    """The sample is a SUBSET of the roster, and the workflow copies it the way it copies
    the roster -- so it gets the same shape contract and the same subset check on the other
    side. A sample naming a movement the slice does not hold is a payload built from two
    different runs, and it would profile music the taxonomy then attributes to this slice."""
    assert isinstance(sample, list) and sample, (
        f"{path}: `sample` must be a non-empty list of movement ids -- the movements the "
        f"per-movement agent phase reads (#0277). Whole-roster is expressed by listing "
        f"every id, never by an empty list.")
    assert all(isinstance(n, int) and not isinstance(n, bool) for n in sample), (
        f"{path}: every entry of `sample` must be an integer movement id, got "
        f"{[n for n in sample if not (isinstance(n, int) and not isinstance(n, bool))]}")
    assert all(later > earlier for earlier, later in zip(sample, sample[1:])), (
        f"{path}: `sample` must be strictly ascending and unique -- the workflow asserts "
        f"the same, because that is what a lossy read of it breaks.")
    stray = sorted(set(sample) - set(nums))
    assert not stray, (
        f"{path}: `sample` names movement(s) {stray} that `nums` does not, so the sample "
        f"and the roster were written by different runs.")


def _check_feats(path: str, feats: object, nums: list[int]) -> None:
    assert isinstance(feats, list), f"{path}: `feats` must be a list, got {type(feats).__name__}"
    assert len(feats) == len(nums), (
        f"{path}: {len(feats)} feature rows for {len(nums)} movements in `nums`. The two "
        f"are written from the same selection, so a mismatch means one was edited.")
    assert all(isinstance(row, dict) for row in feats), (
        f"{path}: every entry of `feats` must be an object, got "
        f"{[type(r).__name__ for r in feats if not isinstance(r, dict)]}")
    shapes = {frozenset(row) for row in feats}
    assert len(shapes) == 1, (
        f"{path}: the feature rows do not agree on their fields -- {len(shapes)} distinct "
        f"key sets, differing on "
        f"{sorted(frozenset().union(*shapes) - frozenset.intersection(*shapes))}")
    shape = next(iter(shapes))
    assert shape in (_PROJECTED, _ADDRESSED), (
        f"{path}: a feature row must carry the projected fields "
        f"{sorted(_PROJECTED)} -- plus the catalogue address {sorted(ADDRESS_KEYS)} on a "
        f"canonical corpus, or none of it on a legacy one. Missing: "
        f"{sorted(_PROJECTED - shape)}; unexpected: {sorted(shape - _ADDRESSED)}")
    listed = [row["n"] for row in feats]
    assert listed == nums, (
        f"{path}: `feats` is indexed by `n` and must list exactly the movements `nums` "
        f"names, in the same order. In feats but not nums: {sorted(set(listed) - set(nums))}; "
        f"in nums but not feats: {sorted(set(nums) - set(listed))}")


def _check_files(folder: str, nums: list[int]) -> None:
    """Every movement the roster names has all four of its per-movement files.

    This is the check the old payload could not make: it CARRIED the paths, so a path that
    resolved to nothing was discovered by an agent, one movement at a time, as a quiet
    empty read.
    """
    for kind in KINDS:
        missing = [n for n in nums if not os.path.isfile(payload_path(folder, kind, n))]
        assert not missing, (
            f"{payload_dir(folder, kind)}: no file for movement(s) {missing[:8]}"
            f"{' ...' if len(missing) > 8 else ''} ({len(missing)} of {len(nums)}). The "
            f"roster and the payload disagree; re-run the payload leg for this slice.")
