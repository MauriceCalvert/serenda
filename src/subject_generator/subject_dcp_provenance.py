"""WHICH composer built a DCP sweep's rows -- the manifest's provenance stamps.

A frame built by the joint head-first solve and one built by the complex product (composed subjects,
each frozen against a solved countersubject) are otherwise indistinguishable on disk. So the manifest
header carries `subject_source`, read from the sweep's RESOLVED state -- the product and head-source
modes every worker inherits, and the class-quota archetype and rhythm table of the brief every unit
resolves -- never from the CLI string; and each composed row carries its subject's `gesture`.
Promotion copies the header stamp into provenance.json. A manifest written before the stamp reads
`product: unrecorded`: the absence is recorded, the product is not guessed.

Engine-free at module scope: the promoter imports this module and must promote without the solver,
so the two mode readers are imported where they are called.
"""
from common.domain import GeneratedSubjectPair, ResolvedBrief

PRODUCT_JOINT: str = "joint"
PRODUCT_COMPLEX: str = "complex"
PRODUCT_UNRECORDED: str = "unrecorded"
_PRODUCTS: tuple[str, ...] = (PRODUCT_JOINT, PRODUCT_COMPLEX, PRODUCT_UNRECORDED)
_SOURCE_KEY: str = "subject_source"
_CONSTRUCTED: str = "constructed"
# The gesture is written as a single-quoted YAML scalar; a quote inside it would end the scalar.
_QUOTE: str = "'"


def sweep_subject_source(*, brief: ResolvedBrief) -> dict[str, str]:
    """The stamp for a sweep whose units resolve *brief*: the active product and what decides its
    subjects -- the head source for a joint sweep (it has no class quota or rhythm table), the
    class-quota archetype and the rhythm table for a complex one (it has no head pool). A LINE frame's
    stamp adds `countersubject: constructed` (sg_engaging_subjects_solution.md 4.7): its countersubjects
    are built from the figure mine, not solved, and an invertible frame's header stays as it was."""
    from counterpoint.head_gesture import head_source_mode
    from subject_generator.subject_dcp_bridge import subject_product_mode
    from subject_generator.subject_dcp_brief import sweep_head_rhythm_policy
    product: str = subject_product_mode()
    if product == PRODUCT_JOINT:
        return {"product": product, "head_source": head_source_mode()}
    stamp: dict[str, str] = {"product": product, "archetype": brief.archetype,
                             "rhythm_source": brief.subject_rhythm_source,
                             "head_rhythms": sweep_head_rhythm_policy(length_bars=brief.subject_length_bars)}
    if not brief.invertible:
        stamp["countersubject"] = _CONSTRUCTED
    return stamp


def _validated(source: object) -> dict[str, str]:
    """*source* as a stamp: a mapping of plain-word strings naming a known product. External data
    (a hand-edited or foreign manifest) is refused with the fix named, never repaired."""
    assert isinstance(source, dict) and all(
        isinstance(k, str) and isinstance(v, str) and v.isidentifier() for k, v in source.items()), (
        f"{_SOURCE_KEY} must be a mapping of plain-word strings, got {source!r}; re-run the sweep")
    assert source.get("product") in _PRODUCTS, (
        f"{_SOURCE_KEY} names product {source.get('product')!r}, not one of {list(_PRODUCTS)}; "
        f"re-run the sweep with the current writer")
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
    carries one, so a joint row is unchanged. The row format has no per-note SOUNDING length, so a
    subject that rests is refused rather than silently written legato."""
    assert pair.subject_sounding is None, (
        f"subject {pair.gesture!r} carries sounding lengths (it rests), which a manifest row cannot "
        f"record; sweep with the inventions rhythm table, or add subject_sounding to the row format")
    if pair.gesture is None:
        return
    assert _QUOTE not in pair.gesture, (
        f"gesture {pair.gesture!r} holds a single quote, so it cannot be written as a quoted scalar")
    lines.append(f"    gesture: '{pair.gesture}'")
