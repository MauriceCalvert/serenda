"""Which movements the agent phase reads: `analysis.workflow_sample` (#0277).

The per-movement phase is one agent per movement, so it reads a SAMPLE -- and WHICH
movements then decides whether the taxonomy sees the family or one corner of it. That makes
the sampler a correctness surface, not a convenience: the cheap wrong implementation,
`nums[:cap]`, satisfies every shape assertion the loader and the workflow make (ascending,
unique, a subset of the roster, the right length) while analysing whatever the catalogue
happens to start with -- and for a BWV slice catalogue order is close to key order. So the
central check below is a REJECT of that implementation.

The last class is the other end of the same contract: the sample rides in `args.json`, so
`load_args` must refuse one that has drifted from the roster beside it.

Hermetic: feature rows are built here, no corpus DB.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from analysis.workflow_args import load_args
from analysis.workflow_sample import SAMPLE_CAP, SPAN_FIELDS, spanning_sample
from tests.analysis.workflow_args_fixture import rewrite, slice_folder


def _row(num: int, **shares: float) -> dict:
    """A feature row seated at a named point in texture space."""
    row = {field: 0.0 for field in SPAN_FIELDS}
    row.update(shares)
    row["n"] = num
    return row


# Four corners of texture space and two near-duplicates of the first. A sample of three must
# reach the corners; a sample that takes the roster's head takes the duplicates.
_SPREAD = [
    _row(1, homo=0.0, run=0.0, axis=0.0, bassstep=0.0, bassleap=0.0),
    _row(2, homo=0.02, run=0.01, axis=0.0, bassstep=0.01, bassleap=0.0),
    _row(3, homo=0.01, run=0.02, axis=0.01, bassstep=0.0, bassleap=0.01),
    _row(4, homo=1.0, run=1.0, axis=1.0, bassstep=1.0, bassleap=1.0),
    _row(5, homo=1.0, run=0.0, axis=1.0, bassstep=0.0, bassleap=1.0),
]


def check_the_default_is_the_measured_one() -> None:
    """15 is where the mine's own return flattens (6.4x the movements moved one median).
    A cap that drifted from that number silently changes what every banalysis costs."""
    assert SAMPLE_CAP == 15


class CheckTheSampleSpansTheSlice:

    def check_it_reaches_the_extremes(self) -> None:
        got = spanning_sample(_SPREAD, 3)
        assert 4 in got and 5 in got, (
            f"the two extreme textures are missing from {got} -- a sample that cannot reach "
            f"them yields a taxonomy of whatever the roster happens to start with")

    def check_the_head_of_the_roster_is_not_the_sample(self) -> None:
        """REJECT the cheap wrong implementation. It passes every other assertion in the
        tree and analyses one corner of the family."""
        assert spanning_sample(_SPREAD, 3) != [1, 2, 3], (
            "the sample is the head of the roster, i.e. no spanning happened at all")

    def check_it_is_deterministic(self) -> None:
        """No RNG reaches an analysis: the same folder must yield the same sample forever,
        or two runs of one slice are two different claims about it."""
        assert spanning_sample(_SPREAD, 3) == spanning_sample(_SPREAD, 3)
        assert spanning_sample(list(reversed(_SPREAD)), 3) == spanning_sample(_SPREAD, 3), \
            "the sample depends on the ORDER of the feature rows"

    def check_it_is_ascending_and_a_subset(self) -> None:
        got = spanning_sample(_SPREAD, 3)
        assert got == sorted(got), "the workflow asserts ascending on its side"
        assert set(got) <= {int(r["n"]) for r in _SPREAD}
        assert len(got) == 3


class CheckTheCapIsHonest:

    @pytest.mark.parametrize("cap", [0, 5, 9])
    def check_a_cap_at_or_past_the_roster_samples_nothing(self, cap: int) -> None:
        """0 means the whole roster, and so does any cap the slice cannot fill. The caller
        reads that off the LENGTH rather than off a flag."""
        assert spanning_sample(_SPREAD, cap) == [1, 2, 3, 4, 5]

    def check_a_negative_cap_is_refused(self) -> None:
        with pytest.raises(AssertionError, match="must be >= 0"):
            spanning_sample(_SPREAD, -1)

    def check_a_row_without_the_spanning_fields_is_refused(self) -> None:
        """REJECT: a stale projection. Every spanning field is in `workflow_args.PROJECT`,
        so a row missing one was written by an older writer -- and imputing a value would
        seat that movement at a coordinate it does not occupy."""
        maimed = [dict(r) for r in _SPREAD]
        maimed[2].pop(SPAN_FIELDS[0])
        with pytest.raises(AssertionError, match=SPAN_FIELDS[0]):
            spanning_sample(maimed, 3)


class CheckTheLoaderRejectsADriftedSample:

    def check_a_sample_naming_a_stranger_is_refused(self, tmp_path) -> None:
        """The sample and the roster are written by one run; a sample naming a movement the
        roster does not is two runs' output in one folder, and it profiles music this
        slice's taxonomy would then describe."""
        folder = slice_folder(tmp_path / "preludes")
        rewrite(folder, lambda p: p.update({"sample": [7, 999]}))
        with pytest.raises(AssertionError, match="999"):
            load_args(str(folder))

    def check_a_sample_out_of_order_is_refused(self, tmp_path) -> None:
        folder = slice_folder(tmp_path / "preludes")
        rewrite(folder, lambda p: p.update({"sample": [42, 7]}))
        with pytest.raises(AssertionError, match="ascending"):
            load_args(str(folder))

    def check_an_empty_sample_is_refused(self, tmp_path) -> None:
        """Whole-roster is expressed by listing every id. An empty list would launch a
        workflow that profiles nothing and still returns a taxonomy."""
        folder = slice_folder(tmp_path / "preludes")
        rewrite(folder, lambda p: p.update({"sample": []}))
        with pytest.raises(AssertionError, match="non-empty"):
            load_args(str(folder))

    def check_a_payload_with_no_sample_at_all_is_refused(self, tmp_path) -> None:
        """A folder mined before #0277. Re-run the payload leg rather than defaulting it:
        a default here would silently profile the whole slice, which is the spend the
        finding exists to stop."""
        folder = slice_folder(tmp_path / "preludes")
        rewrite(folder, lambda p: p.pop("sample"))
        with pytest.raises(AssertionError, match="must hold exactly"):
            load_args(str(folder))
