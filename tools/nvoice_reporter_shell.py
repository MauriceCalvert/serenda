"""nvoice_reporter_shell -- the nvoice stage reporters' CLI SHELL, stated once (A007) for every reporter that
measures the S0 plan census's population (`nvoice_s1_3_reporter`, `nvoice_s1_4_reporter`) and every one that stages
one table beside its provenance (`nvoice_s1_1a_reporter` too). The S1.5a and S1.5b reporters, which COMPOSED their
plans, were deleted at figure memory's M1.2 with their staged data (figure_memory.md S6, C9): their measurements stand
in prelude_voices.md S10 with their commit pins.

  plan_seeds         the `genre:seed,seed,...` argument (argparse's `type=`, which calls it with the text alone);
  population         the census population's plans, narrowed to a trial's `--plans`, each of which must be one of
                     them;
  approved_plans     the P4-approved plans: the registration's referent seeds of its genre and each `--approved`
                     genre's seeds, each of which must be a plan of the population;
  file_sha256        a census artefact's digest, for the provenance, as git stores the file (CRLF read as LF), so a
                     pin is one on every checkout;
  staged_rows        a census artefact's `rows` and the digest of the file they were read from;
  MATCH, MISMATCH    a census cross-check's verdict;
  stage              the staging order: the old provenance first (a part-written topic never pins a HEAD to a table
                     it did not write), the table, the provenance LAST.

The census topic is the caller's (`census_nvoice_plans.DEFAULT_TOPIC`), passed in, so this shell imports no census.
"""
from __future__ import annotations

from pathlib import Path
from typing import Mapping, Sequence

import yaml

from corpus.tools.canonical.canonical_inputs import text_digest_of
from nvoice_code_state import write_plan_provenance
from nvoice_plan_population_load import PlanKey, load_plan_population
from nvoice_settings import PROVENANCE_FILE

MATCH, MISMATCH = "match", "mismatch"   # a census cross-check's verdict, every nvoice reporter's


def plan_seeds(text: str) -> tuple[str, tuple[int, ...]]:
    """`genre:seed,seed,...` read as (genre, seeds). One positional parameter: argparse's `type=` contract."""
    genre, sep, seeds = text.partition(":")
    assert sep and genre and seeds and all(part.isdigit() for part in seeds.split(",")), (
        f"nvoice reporter: {text!r} is not `genre:seed,seed,...`")
    return genre, tuple(int(part) for part in seeds.split(","))


def population(*, census_topic: Path, filters: Sequence[tuple[str, tuple[int, ...]]]) -> tuple[PlanKey, ...]:
    """The census population's plans, narrowed to `filters` (none = all), each of which must be one of them."""
    keys = load_plan_population(directory=census_topic)
    wanted = {(genre, seed) for genre, seeds in filters for seed in seeds}
    unknown = sorted(wanted - {(genre, seed) for genre, seed, _key in keys})
    assert not unknown, f"nvoice reporter: {unknown} are not plans of the census population {census_topic}"
    return tuple(key for key in keys if not wanted or key[:2] in wanted)


def approved_plans(*, census_topic: Path, referent_genre: str, referent: Sequence[int] | None,
                   extra: Sequence[tuple[str, tuple[int, ...]]]) -> set[tuple[str, int]]:
    """The P4-approved plans: the registration's referent seeds of its genre, and each `--approved` genre's seeds --
    every one a plan of the census population."""
    approved = {(referent_genre, seed) for seed in referent or ()} | {
        (genre, seed) for genre, seeds in extra for seed in seeds}
    unknown = sorted(approved - {(genre, seed) for genre, seed, _key in load_plan_population(directory=census_topic)})
    assert not unknown, f"nvoice reporter: the approved plans {unknown} are not plans of the census population"
    return approved


def file_sha256(*, path: Path) -> str:
    """A staged YAML artefact's sha256 hex digest AS GIT STORES IT, every CRLF read as LF: the corpus build's one
    text-digest rule (`corpus.tools.canonical.canonical_inputs.text_digest_of`, which refuses a non-YAML path).
    `* text=auto` stores text LF and checks it out native, so a digest of the raw bytes would name the CHECKOUT, not
    the file, and a staged pin would reproduce on no other checkout (a Windows one reads CRLF). Every nvoice plan
    provenance pin is this digest: the census's (`census_nvoice_plans`), the reporters' and S2.1's."""
    return text_digest_of(path=str(path))


def staged_rows(*, census_topic: Path, name: str) -> tuple[list[Mapping[str, object]], str]:
    """The census artefact *name*'s `rows` and the digest (`file_sha256`) of the file they were read from, so the
    provenance stamps what the cross-check read. An artefact with no `rows` list of mappings is refused -- re-stage
    the census."""
    path = census_topic / name
    digest = file_sha256(path=path)
    artefact = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(artefact, dict) and isinstance(artefact.get("rows"), list) and all(
        isinstance(row, dict) for row in artefact["rows"]), (
        f"nvoice reporter: {path} holds no `rows` list of mappings -- re-stage the census (census_nvoice_plans)")
    return artefact["rows"], digest


def stage(*, topic: Path, name: str, artefact: Mapping[str, object], record: Mapping[str, object]) -> None:
    """The old provenance first (a part-written topic never pins a HEAD to a table it did not write), the table
    `name`, the provenance LAST."""
    topic.mkdir(parents=True, exist_ok=True)
    (topic / PROVENANCE_FILE).unlink(missing_ok=True)
    (topic / name).write_text(yaml.safe_dump(dict(artefact), sort_keys=False, width=120, allow_unicode=False),
                              encoding="utf-8")
    write_plan_provenance(out_dir=topic, record=record)
