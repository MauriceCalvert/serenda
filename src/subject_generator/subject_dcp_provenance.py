"""WHICH composer built a DCP sweep's rows -- the manifest's provenance stamps.

Every sweep builds its rows with the complex product (subjects composed gesture-first, each frozen against
its countersubjects), but a committed frame may predate it: the joint head-first S+CS solve built every
frame before 2026-09-15 and was retired after the ear preferred the complex frame
(sg_engaging_subjects_solution.md 6, Session 4). So the manifest header carries `subject_source`, read from
the RESOLVED brief every unit of the sweep resolves -- the class-quota archetype, the rhythm table and the
head-rhythm policy -- never from the CLI string; and each composed row carries its subject's `gesture`.
Promotion copies the header stamp into provenance.json. A manifest written before the stamp reads
`product: unrecorded`: the absence is recorded, the product is not guessed. A manifest stamped
`product: joint` -- a sweep of the retired path -- is refused wherever it is read, so promotion cannot put
the path the ear rejected back into the library.

Engine-free at module scope: the promoter imports this module and must promote without the solver,
so the brief reader is imported where it is called.
"""
from common.domain import GeneratedSubjectPair, ResolvedBrief

PRODUCT_COMPLEX: str = "complex"
PRODUCT_UNRECORDED: str = "unrecorded"
# The IMPORTED product (operator request 2026-09-19): the row's subject was not composed here at
# all -- it was read from the operator's own monophonic `.mid` (subject_dcp_import) and frozen, and
# only its countersubject was solved. Its stamp carries `source`, the import name, so a manifest
# says whose subject it holds. Imported rows live in their own tree and no sweep writes them, so
# this product never reaches a committed frame.
PRODUCT_IMPORTED: str = "imported"
_PRODUCTS: tuple[str, ...] = (PRODUCT_COMPLEX, PRODUCT_UNRECORDED, PRODUCT_IMPORTED)
_SOURCE_KEY: str = "subject_source"
_CONSTRUCTED: str = "constructed"
# The gesture is written as a single-quoted YAML scalar; a quote inside it would end the scalar.
_QUOTE: str = "'"


def sweep_subject_source(*, brief: ResolvedBrief) -> dict[str, str]:
    """The stamp for a sweep whose units resolve *brief*: the product, and what decides its subjects --
    the class-quota archetype, the rhythm table and the head-rhythm policy. A LINE frame's stamp adds
    `countersubject: constructed` (sg_engaging_subjects_solution.md 4.7): its countersubjects are built
    from the figure mine, not solved, and an invertible frame's header stays as it was."""
    from subject_generator.subject_dcp_brief import sweep_head_rhythm_policy
    stamp: dict[str, str] = {"product": PRODUCT_COMPLEX, "archetype": brief.archetype,
                             "rhythm_source": brief.subject_rhythm_source,
                             "head_rhythms": sweep_head_rhythm_policy(length_bars=brief.subject_length_bars)}
    if not brief.invertible:
        stamp["countersubject"] = _CONSTRUCTED
    return stamp


def _validated(source: object) -> dict[str, str]:
    """*source* as a stamp: a mapping of plain-word strings naming a known product. External data
    (a hand-edited or foreign manifest, or a sweep of the retired joint product) is refused with the fix
    named, never repaired."""
    assert isinstance(source, dict) and all(
        isinstance(k, str) and isinstance(v, str) and v.isidentifier() for k, v in source.items()), (
        f"{_SOURCE_KEY} must be a mapping of plain-word strings, got {source!r}; re-run the sweep")
    assert source.get("product") in _PRODUCTS, (
        f"{_SOURCE_KEY} names product {source.get('product')!r}, not one of {list(_PRODUCTS)}; the joint "
        f"head-first product was retired (sg_engaging_subjects_solution.md 6, Session 4) -- re-run the sweep "
        f"with the current writer")
    return dict(source)


def read_subject_source(manifest: dict) -> dict[str, str]:
    """A manifest's validated `subject_source`; `product: unrecorded` when it predates the stamp."""
    source: object = manifest.get(_SOURCE_KEY)
    if source is None:
        return {"product": PRODUCT_UNRECORDED}
    return _validated(source)


def emit_subject_source(*, lines: list[str], source: dict[str, str]) -> None:
    """The header line `subject_source: {product: ..., ...}`, a flow mapping of plain words."""
    body: str = ", ".join(f"{key}: {value}" for key, value in _validated(source).items())
    lines.append(f"{_SOURCE_KEY}: {{{body}}}")


def emit_gesture(*, lines: list[str], pair: GeneratedSubjectPair) -> None:
    """A row's `gesture:` -- the composed subject's construction recipe -- emitted only when the pair
    carries one, so a row whose subject was not composed here (a layered triple over a committed frame)
    writes none. The row format has no per-note SOUNDING length, so a subject that rests is refused rather
    than silently written legato."""
    assert pair.subject_sounding is None, (
        f"subject {pair.gesture!r} carries sounding lengths (it rests), which a manifest row cannot "
        f"record; sweep with the inventions rhythm table, or add subject_sounding to the row format")
    if pair.gesture is None:
        return
    assert _QUOTE not in pair.gesture, (
        f"gesture {pair.gesture!r} holds a single quote, so it cannot be written as a quoted scalar")
    lines.append(f"    gesture: '{pair.gesture}'")
