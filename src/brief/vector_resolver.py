"""Resolve the Occasion / Form / Idiom vector triple (genre_taxonomy.md S3/S4).

`genre` is a named shorthand for one (occasion, form, idiom) point. This module
turns the raw brief -- a `genre` preset and/or explicit `--occasion/--form/--idiom`
overrides -- into a fully-pinned triple, using the legality matrix
(data/taxonomy/legality.yaml, A003) to:

  * infer an omitted Form from the resolved occasion's default (ruling S9.3),
  * seed-draw an omitted Idiom from the Form's legal set (ruling S1.7, A005:
    the draw is Random(seed) in the resolver and replayed in the executor),
  * throw with the legality in the message on an illegal occasion x Form pair or
    an idiom illegal for its Form (obvious-default-or-throw; no silent coercion).

Resolution / override order (last writer wins, monotonic, genre_taxonomy.md S4):
    occasion defaults  <  genre preset file  <  explicit --occasion/--form/--idiom
The brief dict handed in has the explicit-flag / brief-YAML layer already merged
(tools/compose.py builds it); the genre preset FILE is read here for its declared
occasion/form/idiom, and the occasion defaults come from the legality matrix.

The output triple is written back onto the brief (`genre` = the preset to load,
plus `occasion`/`form`/`idiom`) so the downstream genre loader overlays the
resolved Form and Idiom onto the preset file.

The matrix itself -- loading, validating and answering questions about
data/taxonomy/legality.yaml -- is `legality_matrix.py`. This module only resolves
against it.
"""

from dataclasses import dataclass
from pathlib import Path
from random import Random

import yaml

from brief.legality_matrix import Legality, load_legality
from common.constants import LEGALITY_PATH, VALID_IDIOMS
from common.constants_taxonomy import SHELVED_PRESETS

# Decorrelates the idiom draw from the form/cadence/content streams (A005).
_SEED_IDIOM_SALT: int = 90210

# Idioms retired from VALID_IDIOMS 2026-09-15 (operator ruling, #0375), each admitted by no live Form, and `sequence`
# 2026-10-09 (the sectional Form's sequence body, deleted on his ear).
# A brief, a genre file or --idiom naming one is REFUSED with the reason, never reported as a bare
# unknown name -- the treatment brief_resolver_genre._RETIRED_KNOBS gives a retired knob. Idiom ->
# where it went. Restoring one is constants_taxonomy.VALID_IDIOMS's recipe (a consumer first): `arioso`
# was restored so on 2026-10-08, the sectional Form its consumer (toccata/toccata_implement.md S4f).
_RETIRED_IDIOMS: dict[str, str] = {
    "fortspinnung": "its engine, the self-sizing tower, was excised (#0280) and it left every Form's "
                    "roster at T1 (eef62753)",
    "chromatic": "the figuration and variation Forms that rendered it were excised (T10 ea2e17f3, "
                 "T1 eef62753)",
    "scalar": "it left device_schedule's roster at #0306 (the device ISA owns that surface), and the "
              "figuration, variation, sectional and ritornello Forms that listed it were excised",
    "pedal": "the figuration, variation and sectional Forms that rendered it were excised (T10 "
             "ea2e17f3, T1 eef62753); a held pedal is the device_schedule D.pedal device now",
    "suspension_chain": "the figuration and variation Forms that rendered it were excised (T10 "
                        "ea2e17f3, T1 eef62753)",
    "bariolage": "the figuration and sectional Forms that rendered it were excised (T10 ea2e17f3, "
                 "T1 eef62753)",
    "sequence": "the sectional Form's sequence body was retired on his ear and deleted 2026-10-09 "
                "(toccata_implement.md S4i: one model through the keys is one V7 -> I every bar)",
}


@dataclass(frozen=True)
class ResolvedVectors:
    """The pinned triple + the genre preset that carries performance defaults."""

    preset: str            # data/genres/<preset>.yaml to load for defaults
    occasion: str
    form: str
    idiom: str | None      # None on a Form with an empty legal set (assembly, device_schedule)


def assert_not_shelved(*, preset: str) -> None:
    """Refuse a SHELVED genre (`constants_taxonomy.SHELVED_PRESETS`).

    Reads the RESOLVED PRESET, which is the one name both routes into the engine agree on:
    `--genre bourree` gives it directly and a bare `--occasion bourree` has resolved to it by the
    time `ResolvedVectors` exists. So one call covers both, and there is no third spelling.

    Defined HERE, beside the resolution it guards, and deliberately NOT called by
    `resolve_vectors`. The engine must stay able to compose a shelved genre: five test files exist
    to keep the periodic Form's machinery alive while it is shelved, and a shelf that rots what it
    stores is not a shelf. The callers are the SESSION's hands -- `tools/compose.py`; the genre
    survey, which skips shelved combos before the pool so no worker is ever spawned for one; and the
    all-genres sweep (`tools/allgenres.py`), whose roster skips and reports them and whose `--only`
    refuses one here.

    It REFUSES rather than substituting. The caller has almost always arrived from a roster that
    names the genre in a list, so the message says which name to drop; quietly composing something
    else would be a fallback and would hide the roster that needs editing."""
    assert preset not in SHELVED_PRESETS, (
        f"genre {preset!r} is SHELVED and does not compose: {SHELVED_PRESETS[preset]}. This is "
        f"not a capability gap -- the preset, its Form and its grammar are all still on disk, and "
        f"deleting its line from common.constants_taxonomy.SHELVED_PRESETS brings it straight "
        f"back. Drop {preset!r} from whatever roster, sweep or census sent you here, or ask the "
        f"operator to un-shelve it. Shelved today: {sorted(SHELVED_PRESETS)}."
    )


def _load_preset(*, preset: str, genres_dir: Path, required: bool) -> dict:
    """The occasion/form/idiom (+ performance defaults) a genre preset file
    declares. A named `genre` MUST exist (required=True -> FileNotFoundError, the
    honest "unknown genre"); a bare `occasion` whose preset file is not built yet
    resolves its triple from the legality matrix (required=False -> {})."""
    path: Path = genres_dir / f"{preset}.yaml"
    if not path.exists():
        if required:
            raise FileNotFoundError(path)
        return {}
    with path.open(encoding="utf-8") as fh:
        data: object = yaml.safe_load(fh)
    assert isinstance(data, dict), f"{path} must be a YAML mapping"
    return data


def resolve_vectors(
    *, brief: dict, genres_dir: Path, legality: Legality | None = None,
) -> ResolvedVectors:
    """Pin the (occasion, form, idiom) triple for a raw brief. Pure and
    deterministic per seed."""
    legality = legality if legality is not None else load_legality()

    has_genre: bool = "genre" in brief and brief["genre"] is not None
    has_occasion: bool = "occasion" in brief and brief["occasion"] is not None
    assert has_genre or has_occasion, (
        "brief must contain genre (a preset) or occasion to resolve the "
        "occasion/form/idiom vector triple"
    )

    # The preset supplies performance defaults + a declared triple. A named
    # `genre` must resolve to an existing file; a bare `occasion` uses that
    # occasion's preset (which may not be built yet -> legality-only defaults).
    if has_genre:
        preset: str = str(brief["genre"])
        pf: dict = _load_preset(preset=preset, genres_dir=genres_dir, required=True)
    else:
        preset = legality.preset(str(brief["occasion"]))
        pf = _load_preset(preset=preset, genres_dir=genres_dir, required=False)

    # NOTE ON SHELVING (`constants_taxonomy.SHELVED_PRESETS`): the shelf is NOT enforced here,
    # deliberately. `resolve_vectors` is the engine, and every compose in the repository passes
    # through it -- including the five test files whose whole job is to keep the periodic Form's
    # machinery alive (`gait_test`, `periodic_test`, `render_outputs_test`, `tempo_term_test`,
    # `assembly_test`). Refusing here would take their coverage with it, and a shelf that rots
    # what it stores is not a shelf. The refusal sits at the SESSION's hands instead --
    # `tools/compose.py` and the genre survey's static skip -- which is every route a session
    # actually uses and none of the routes that keep the machinery warm.

    # Occasion: explicit flag > preset file's declared occasion. The genre file
    # is the source of truth for a preset whose name differs from its occasion
    # (e.g. `fortspinnung` -> occasion prelude).
    occasion: str = str(brief.get("occasion") or pf.get("occasion") or "").strip()
    assert occasion, (
        f"could not determine the occasion for preset {preset!r}: neither the "
        f"brief nor {preset}.yaml declares `occasion`"
    )

    # Form: explicit > preset file > the occasion's default (ruling S9.3).
    form: str = str(
        brief.get("form") or pf.get("form") or legality.default_form(occasion)
    )
    legal_forms: list[str] = legality.legal_forms(occasion)
    assert form in legal_forms, (
        f"occasion {occasion!r} cannot take Form {form!r}. Legal Forms for "
        f"{occasion!r}: {legal_forms} (legality matrix {LEGALITY_PATH.name})."
    )

    idiom: str | None = _resolve_idiom(
        brief=brief, pf=pf, occasion=occasion, form=form, legality=legality,
    )
    return ResolvedVectors(preset=preset, occasion=occasion, form=form, idiom=idiom)


def _resolve_idiom(
    *, brief: dict, pf: dict, occasion: str, form: str, legality: Legality,
) -> str | None:
    """Pin the idiom: requested (brief > preset file) > occasion default >
    seed-draw from the Form's legal set. Throws if the pinned idiom is unknown or
    illegal for the Form; a Form with an empty legal set takes no idiom."""
    legal_idioms: list[str] = legality.legal_idioms(form)
    # A REQUEST names the idiom for THIS piece: the brief (--idiom) or the genre
    # preset file. The occasion default is INHERITED and Form-BLIND -- `invention`
    # defaults to `dialogue` for its imitative Form, yet device_schedule is also in
    # its legal_forms and takes no idiom (#0306). So the two are separated: a
    # request on an idiom-less Form is an error the operator must see, while an
    # inherited default is merely inapplicable there and drops.
    requested: str | None = brief.get("idiom") or pf.get("idiom")

    if not legal_idioms:
        assert requested is None, (
            f"Form {form!r} takes no idiom -- its surface is owned elsewhere (the "
            f"device ISA per span, or the movements of a container) -- but idiom "
            f"{requested!r} was requested. Drop the `idiom:` key or --idiom, or "
            f"choose a Form that admits one ({LEGALITY_PATH.name}, `forms:`)."
        )
        return None

    explicit: str | None = requested or legality.default_idiom(occasion)

    if explicit is not None:
        assert explicit not in _RETIRED_IDIOMS, (
            f"idiom {explicit!r} is RETIRED (operator rulings: #0375 2026-09-15, the sequence body 2026-10-09): "
            f"{_RETIRED_IDIOMS[explicit]}. Drop the `idiom:` key or --idiom, or choose one Form "
            f"{form!r} admits: {sorted(legal_idioms)}."
        )
        assert explicit in VALID_IDIOMS, (
            f"unknown idiom {explicit!r}; known idioms: {sorted(VALID_IDIOMS)}"
        )
        assert explicit in legal_idioms, (
            f"idiom {explicit!r} is illegal for Form {form!r}. Legal idioms for "
            f"{form!r}: {sorted(legal_idioms)} (legality matrix {LEGALITY_PATH.name})."
        )
        return explicit

    # Seed-draw (A005): deterministic per seed, replayed in the executor.
    seed: int = int(brief.get("seed", 42))
    return Random(seed + _SEED_IDIOM_SALT).choice(sorted(legal_idioms))
