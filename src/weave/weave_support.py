"""The support grammar: WHICH voice holds while the other two weave (finding #0411).

The dwell law (`weave_dwell`, weaver_algorithm.md sec 2.4) says WHERE a held tone sits and that a
copy without one refuses its device. It says nothing about WHO holds, and the weave answered that
with a constant: `weaver_episode.march_candidates` named `n - 2` -- the voice between the outer
pair -- for every copy of every episode of every woven piece, so one voice supported 100% of the
time. Blind Bob, on the error-clean sinfonia: *"There is no middle voice. There is a top line, a
bass line, and a hand holding down chords."* Measured on master (sinfonia C/1000, C/1002, Am/1002,
body bars): the inner voice is the silent support in **81-89%** of the two-attack beats, against
**47.5%** in Bach.

The corpus already held the answer and no module read it. `data/mined/sinfonias/weave_grammar.yaml`
(`tools/research/mine_sinfonia_weave.py`, the 15 keyboard Sinfonias) carries `support_role_identity` -- of
the quarter-beats where exactly two voices attack, which role is the non-attacking one:

    treble 30.1   inner 47.5   bass 22.4

That is a SPINE with two partners, not a constant: the inner voice supports most, and the other two
take nearly half the postures between them. This module turns those three shares into the order in
which a copy offers its support role, so the role ROTATES at Bach's own rate instead of being
assigned once in code.

The rotation is a deterministic APPORTIONMENT, never a draw (L025: no RNG through the engraved
music). `support_order` walks the highest-averages (D'Hondt) sequence of the mined shares: at step
i the role taken is the one maximising `share / (already_taken + 1)`, which both reproduces the
shares in the limit and interleaves them, so no role takes two consecutive postures while another
is still owed one. The step index is the copy's own half-bar position on the surface, so the
sequence is a pure function of WHERE a copy sits -- the same property `weaver_episode`'s
position-seeded model walk already relies on.

The mined roles are named by TESSITURA, and the shares are read and ranked in the one statement of
them, `weave_parts.TESSITURA_ROLES` (treble, inner, bass, top to bottom), which
`weave_rest_pass`'s cell-length targets are keyed by too. So `support_order` ranks ROLE indices,
never parts: `weaver_episode.march_candidates` maps each role onto the part that takes it in the
vertical order (`WeaveParts.tessitura`).

The order is a PREFERENCE, not an assignment: `weave_march.march_notes` takes the first part in
it whose dwell is lawful and gate-clean at that copy, exactly as `weave_dwell.dwell_candidates`
takes the first lawful tone. That is a candidate walk, not a sec 9.10 fallback -- the mined premise
is "one voice supports (holds or rests) while two weave", and which one is precisely what the
shares rank.
"""
import itertools
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import yaml

from common.constants import MINED_DIR
from weave.weave_parts import TESSITURA_ROLES, TESSITURA_ROLES_4, tessitura_roles

GRAMMAR_PATH: Path = MINED_DIR / "sinfonias" / "weave_grammar.yaml"
GRAMMAR_4V_PATH: Path = MINED_DIR / "nvoice" / "weave_support_4v" / "weave_support_4v.yaml"


@dataclass(frozen=True)
class SupportShares:
    """The mined share of supporting postures each support SET takes, and the corpus population it was measured
    over. A set is the tessitura role indices that hold together while the rest weave: one role at three parts
    (`sets` left empty: the singletons of `TESSITURA_ROLES`, top to bottom), a PAIR at four (`TESSITURA_ROLES_4`,
    `load_support_shares_4v`)."""

    share: tuple[float, ...]
    population: int
    sets: tuple[tuple[int, ...], ...] = ()

    def __post_init__(self) -> None:
        if not self.sets:
            assert len(self.share) == len(TESSITURA_ROLES), (
                f"support shares cover the three tessitura roles, one share per role "
                f"{TESSITURA_ROLES} top to bottom, got {self.share}")
        assert not self.sets or len(self.sets) == len(self.share), (
            f"one share per support set: {len(self.sets)} sets {self.sets}, {len(self.share)} shares {self.share}")
        assert all(tuple(sorted(set(s))) == s and s for s in self.sets), (
            f"a support set is its role indices top first, each once: got {self.sets}")
        assert len({len(s) for s in self.sets}) <= 1, f"every support set holds the same number of roles: {self.sets}"
        assert all(s > 0 for s in self.share), (
            f"every role takes some support in Bach; a zero share cannot rotate: {self.share}")
        assert self.population > 0, f"support shares need a corpus population, got {self.population}"

    @property
    def role_sets(self) -> tuple[tuple[int, ...], ...]:
        """The support sets, in share order: the singleton roles when `sets` is left empty."""
        return self.sets or tuple((r,) for r in range(len(self.share)))


def _share_of(raw: object, *, role: str, source: Path) -> float:
    """One role's share off the mined file. External data is faulty until proven otherwise."""
    assert isinstance(raw, dict), (
        f"{source}: weave.support_role_identity must be a mapping of role to percent, got {raw!r}")
    value: object = raw.get(role)
    assert isinstance(value, (int, float)) and not isinstance(value, bool) and 0 < value < 100, (
        f"{source}: weave.support_role_identity.{role} must be a percent in (0, 100), "
        f"got {value!r}")
    return float(value)


@lru_cache(maxsize=None)
def load_support_shares(path: Path = GRAMMAR_PATH) -> SupportShares:
    """The mined support-role shares, read live from `data/mined/sinfonias/` as the canon register
    bands are (A003/D018: a measured distribution is DATA the engine draws from, never a constant
    in code). Cached on the path: the file is immutable corpus output and the search reads it once
    per candidate."""
    assert path.is_file(), (
        f"no mined weave grammar at {path}; regenerate it with tools/research/mine_sinfonia_weave.py "
        f"--db corpus/canonical.db --write (main checkout only)")
    raw: object = yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)
    assert isinstance(raw, dict), f"{path}: the mined grammar must be a mapping"
    weave: object = raw.get("weave")
    assert isinstance(weave, dict), f"{path}: no `weave` section, so no support grammar"
    population: object = raw.get("population")
    assert isinstance(population, int), f"{path}: population must be an integer, got {population!r}"
    identity: object = weave.get("support_role_identity")
    return SupportShares(
        share=tuple(_share_of(identity, role=role, source=path) for role in TESSITURA_ROLES),
        population=population)


@lru_cache(maxsize=None)
def load_support_shares_4v(path: Path = GRAMMAR_4V_PATH) -> SupportShares:
    """The mined 4-part support-PAIR shares (`tools/research/mine_weave_support_4v.py` over `trusted4`): of the quarter
    beats where exactly two of four lines attack, which pair holds, keyed `<role>+<role>` over `TESSITURA_ROLES_4`.
    Cached on the path, as `load_support_shares`."""
    assert path.is_file(), (
        f"no mined 4-part support grammar at {path}; regenerate it with tools/research/mine_weave_support_4v.py "
        f"--db corpus/canonical.db (main checkout's corpus)")
    raw: object = yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)
    assert isinstance(raw, dict) and raw.get("roles") == list(TESSITURA_ROLES_4), (
        f"{path}: the 4-part grammar must name roles {list(TESSITURA_ROLES_4)} top to bottom")
    population: object = raw.get("population")
    assert isinstance(population, dict) and isinstance(population.get("movements"), int), (
        f"{path}: population.movements must be an integer, got {population!r}")
    identity: object = raw.get("support_pair_identity")
    assert isinstance(identity, dict), f"{path}: support_pair_identity must be a mapping of role pair to percent"
    sets: tuple[tuple[int, ...], ...] = tuple(itertools.combinations(range(len(TESSITURA_ROLES_4)), 2))
    keys: list[str] = ["+".join(TESSITURA_ROLES_4[r] for r in s) for s in sets]
    assert sorted(identity) == sorted(keys), f"{path}: support_pair_identity must key exactly the pairs {keys}"
    return SupportShares(share=tuple(_share_of(identity, role=k, source=path) for k in keys),
                         population=population["movements"], sets=sets)


def support_shares_for(count: int) -> SupportShares:
    """The mined support grammar of a weave of *count* parts: the sinfonias' roles at three, the 4-part pairs at
    four (`weave_parts.tessitura_roles` refuses any other count)."""
    assert len(tessitura_roles(count)) == count
    return load_support_shares() if count == len(TESSITURA_ROLES) else load_support_shares_4v()


@lru_cache(maxsize=None)
def _sequence(share: tuple[float, ...], count: int) -> tuple[int, ...]:
    """The first ``count`` role indices of the highest-averages sequence over ``share``: at each
    step the role maximising `share / (taken + 1)`, ties to the earlier role. Pure in its
    arguments -- memoisation, not state (L025)."""
    taken: list[int] = [0] * len(share)
    out: list[int] = []
    for _step in range(count):
        best: int = max(range(len(share)), key=lambda v: (share[v] / (taken[v] + 1), -v))
        taken[best] += 1
        out.append(best)
    return tuple(out)


def support_order(*, shares: SupportShares, index: int) -> tuple[int, ...]:
    """The support SET indices (into ``shares.role_sets``; at three parts the role indices into
    `TESSITURA_ROLES`) a copy at step ``index`` offers the support role to, most preferred first: the
    apportioned set, then the rest by share descending (the order a copy falls back through when the
    apportioned set's parts hold no lawful dwell there); the march maps each set's roles onto their parts
    (`WeaveParts.tessitura`)."""
    assert index >= 0, f"a support step index counts from the start of the piece, got {index}"
    first: int = _sequence(shares.share, index + 1)[index]
    rest: list[int] = sorted((v for v in range(len(shares.share)) if v != first),
                             key=lambda v: (-shares.share[v], v))
    return (first, *rest)
