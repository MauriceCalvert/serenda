"""nvoice_reporter_shell -- the nvoice stage reporters' CLI SHELL, stated once (A007) for every dark reporter that
measures the S0 plan census's population (`nvoice_s1_3_reporter`, `nvoice_s1_4_reporter`, `nvoice_s1_5a_reporter`,
`nvoice_s1_5b_reporter`) and every one that stages one table beside its provenance (`nvoice_s1_1a_reporter` too).

  plan_seeds         the `genre:seed,seed,...` argument (argparse's `type=`, which calls it with the text alone);
  population         the census population's plans, narrowed to a trial's `--plans`, each of which must be one of
                     them;
  approved_plans     the P4-approved plans: the registration's referent seeds of its genre and each `--approved`
                     genre's seeds, each of which must be a plan of the population;
  spun_models        genre -> model for every live genre on a spun-path Form, read off the genre files;
  spun_population    the reporters that COMPOSE a plan (S1.5a, S1.5b): those models and the population's plans of
                     their genres, a trial's `--plans` of any other genre REFUSED, never silently dropped;
  file_sha256        a census artefact's digest, for the provenance, as git stores the file (CRLF read as LF), so a
                     pin is one on every checkout;
  staged_rows        a census artefact's `rows` and the digest of the file they were read from;
  MATCH, MISMATCH    a census cross-check's verdict;
  provenance_record  the generic half of a composing reporter's provenance (S1.5a, S1.5b): the run, its plans, the
                     census digests, the draw path ASSERTED clean; the caller adds its own columns and digests, never
                     over a stamped one;
  stage              the staging order: the old provenance first (a part-written topic never pins a HEAD to a table
                     it did not write), the table, the provenance LAST.

The census topic is the caller's (`census_nvoice_plans.DEFAULT_TOPIC`), passed in, so this shell imports no census.
"""
from __future__ import annotations

import datetime
from pathlib import Path
from typing import Mapping, Sequence

import yaml

from common.testing.spun_plans import genres_on, spun_path_forms
from composition_model import MODELS
from composition_model.base import CompositionModel
from corpus.tools.canonical.canonical_inputs import text_digest_of
from nvoice_code_state import (PLAN_MEASUREMENT_ROOTS, REPO, dirty_paths, import_closure, plan_draw_state,
                               write_plan_provenance)
from nvoice_plan_population_load import POPULATION_FILE, PlanKey, load_plan_population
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


def spun_models() -> dict[str, CompositionModel]:
    """genre -> its model, for every live genre on a Form that renders through the shared span loop (a Form requiring
    a texture preset), read off the genre files -- through the spun-path plan tests' own statement of both
    (`common.testing.spun_plans`: `spun_path_forms`, `genres_on`), never restated here."""
    return {genre: MODELS[form] for form in spun_path_forms() for genre in genres_on(form=form)}


def spun_population(*, census_topic: Path, filters: Sequence[tuple[str, tuple[int, ...]]]
                    ) -> tuple[dict[str, CompositionModel], tuple[PlanKey, ...]]:
    """The composing reporters' models (`spun_models`) and the census population's plans of their genres, narrowed to
    `filters` (`population`). A filter of a genre no spun-path Form plans is REFUSED: it would measure nothing and
    stage an empty table as a clean run."""
    models = spun_models()
    off = sorted({genre for genre, _seeds in filters} - set(models))
    assert not off, (f"nvoice reporter: --plans names {off}, which no spun-path Form plans; a composing reporter "
                     f"measures only {sorted(models)}")
    return models, tuple(key for key in population(census_topic=census_topic, filters=filters) if key[0] in models)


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


def provenance_record(*, tool: str, topic: Path, census_topic: Path, keys: Sequence[PlanKey],
                      approved: set[tuple[str, int]], census_shas: Mapping[str, str], artefacts: Sequence[str],
                      extra: Mapping[str, object]) -> dict[str, object]:
    """A composing reporter's run record, nothing written: the tool and the run time, its plans and the approved
    ones, the census topic with the population's digest beside the caller's (`census_shas`: the registration and
    every census artefact it read), the draw path ASSERTED clean over the whole import closure (`plan_draw_state`),
    the dirty measurement files, and the artefacts with the provenance LAST. `extra` is the caller's own columns
    (S1.5a's folders); a caller's digest or column that would overwrite a stamped one is refused."""
    stamped = {"topic": census_topic.relative_to(REPO).as_posix(),
               "population_sha256": file_sha256(path=census_topic / POPULATION_FILE)}
    clash = sorted(set(stamped) & set(census_shas))
    assert not clash, f"nvoice reporter: the caller's census digests {clash} would overwrite stamped ones"
    record: dict[str, object] = {
        "tool": tool, "run_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "plans": [list(key) for key in keys], "p4_approved": sorted([list(a) for a in approved]),
        "census": {**stamped, **census_shas},
        "code": plan_draw_state(out_dir=topic),
        "dirty_measurement_files": sorted(set(dirty_paths(roots=PLAN_MEASUREMENT_ROOTS)) & set(import_closure())),
        "artefacts": [*artefacts, PROVENANCE_FILE]}
    taken = sorted(set(record) & set(extra))
    assert not taken, f"nvoice reporter: the caller's provenance columns {taken} would overwrite stamped ones"
    return {**record, **extra}


def stage(*, topic: Path, name: str, artefact: Mapping[str, object], record: Mapping[str, object]) -> None:
    """The old provenance first (a part-written topic never pins a HEAD to a table it did not write), the table
    `name`, the provenance LAST."""
    topic.mkdir(parents=True, exist_ok=True)
    (topic / PROVENANCE_FILE).unlink(missing_ok=True)
    (topic / name).write_text(yaml.safe_dump(dict(artefact), sort_keys=False, width=120, allow_unicode=False),
                              encoding="utf-8")
    write_plan_provenance(out_dir=topic, record=record)
