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
the path the ear rejected back into the library. Each row also stores its `faults` (emit_row_provenance): the
listener-fault ledger's ids for its subject line, the judgement the quality-first order stratifies by.

The LIBRARY composer's stamp (subject_quality_first.md addendum A10, D003) also names how its subjects are
built -- `head_source: voice_faithful` (Bach's voice-faithful heads, P2/P3), `spin: operator_chain` (the operation
chain, P5/P6), `laying: metric_grid` (A1/A2), `unit_stream: key_degree_seed` (A8's streams), `endings:
bach_full` (E1) -- and `restrike_max`, the re-strike cap its countersubject makers and gates ran under (P7),
the stamp's one value that is a count (a bare non-negative int), never a word. The sweep binds the cap ONCE
and hands the same value to the stamp and the gates, so the record cannot disagree with what was gated. A
3-voice layering inherits its subjects and countersubjects from the committed 2-voice frame, so it refuses a
frame not swept under its own cap (assert_swept_at).

Engine-free at module scope: the promoter imports this module and must promote without the solver,
so the brief reader is imported where it is called (the fault ledger is pure line arithmetic).
"""
from common.domain import GeneratedSubjectPair, ResolvedBrief
from subject_generator.subject_faults import subject_faults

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
# An INVERTIBLE sweep's countersubjects are solved with the metric class priced LEXICOGRAPHICALLY (M3c.2, operator
# ruling 2026-10-02; counterpoint.solve_class): a frame swept before it carries no such key.
_CLASS_PRICE: tuple[str, str] = ("class_price", "lexicographic")
# ... and SHADOWING after it (lane C 2026-10-03; counterpoint.law_shadow): a frame swept before it carries no such key.
_SHADOW_PRICE: tuple[str, str] = ("shadow_price", "lexicographic")
# The stamp's one count-valued key: the countersubject re-strike cap the sweep's makers and gates ran under.
_RESTRIKE_KEY: str = "restrike_max"
# How the LIBRARY composer builds its subjects (addendum A10): each value a plain word the stamp records.
_LIBRARY_COMPOSER: dict[str, str] = {
    "head_source": "voice_faithful",     # Bach's voice-faithful head vocabulary (P2/P3), not the canons' table
    "spin": "operator_chain",            # the drawn operation chain (P5/P6, addendum A6)
    "laying": "metric_grid",             # values laid under the metric grid (addendum A1/A2)
    "unit_stream": "key_degree_seed",    # subject i's stream from (home_key, opening_degree, seed, i) (A8)
    "endings": "bach_full",              # the final degree from Bach's endings over all seven degrees (E1)
}
# The gesture is written as a single-quoted YAML scalar; a quote inside it would end the scalar.
_QUOTE: str = "'"


def sweep_subject_source(*, brief: ResolvedBrief, restrike_max: int) -> dict[str, str | int]:
    """The stamp for a library sweep whose units resolve *brief* and whose countersubjects re-strike at most
    *restrike_max* notes (REQUIRED: the sweep binds the cap once, for this stamp and its gates): the product,
    what decides its subjects -- the class-quota archetype, the rhythm table, the head-rhythm policy and the
    library composer's construction -- and the cap. A LINE frame's stamp adds `countersubject: constructed`
    (sg_engaging_subjects_solution.md 4.7): its countersubjects are built from the figure mine, not solved. An
    INVERTIBLE frame's adds `class_price: lexicographic` (M3c.2): its solved countersubjects price the metric class."""
    from subject_generator.subject_dcp_brief import sweep_head_rhythm_policy
    stamp: dict[str, str | int] = {
        "product": PRODUCT_COMPLEX, "archetype": brief.archetype, "rhythm_source": brief.subject_rhythm_source,
        "head_rhythms": sweep_head_rhythm_policy(length_bars=brief.subject_length_bars), **_LIBRARY_COMPOSER,
        _RESTRIKE_KEY: restrike_max}
    if not brief.invertible:
        stamp["countersubject"] = _CONSTRUCTED
    else:
        stamp[_CLASS_PRICE[0]] = _CLASS_PRICE[1]
        stamp[_SHADOW_PRICE[0]] = _SHADOW_PRICE[1]
    return _validated(stamp)


def _plain(key: object, value: object) -> bool:
    """One stamp entry: a string key, and a plain-word value -- or, for restrike_max alone, a non-negative int
    that is not a bool (True would pass for 1)."""
    if key == _RESTRIKE_KEY:
        return type(value) is int and value >= 0
    return isinstance(key, str) and isinstance(value, str) and value.isidentifier()


def _validated(source: object) -> dict[str, str | int]:
    """*source* as a stamp: a mapping of plain-word strings (restrike_max a count) naming a known product.
    External data (a hand-edited or foreign manifest, or a sweep of the retired joint product) is refused with
    the fix named, never repaired."""
    assert isinstance(source, dict) and all(_plain(k, v) for k, v in source.items()), (
        f"{_SOURCE_KEY} must be a mapping of plain-word strings, with {_RESTRIKE_KEY} a non-negative int (not a "
        f"string, a bool or a float), got {source!r}; re-run the sweep")
    assert source.get("product") in _PRODUCTS, (
        f"{_SOURCE_KEY} names product {source.get('product')!r}, not one of {list(_PRODUCTS)}; the joint "
        f"head-first product was retired (sg_engaging_subjects_solution.md 6, Session 4) -- re-run the sweep "
        f"with the current writer")
    return dict(source)


def read_subject_source(manifest: dict) -> dict[str, str | int]:
    """A manifest's validated `subject_source`; `product: unrecorded` when it predates the stamp."""
    source: object = manifest.get(_SOURCE_KEY)
    if source is None:
        return {"product": PRODUCT_UNRECORDED}
    return _validated(source)


def assert_swept_at(*, source: dict[str, str | int], restrike_max: int, frame: str) -> None:
    """Refuse to layer onto the committed 2-voice *frame* unless its stamp *source* records that it was swept
    under *restrike_max*, the cap the layering binds (D003): its CS1 lines were made and gated under the
    recorded cap, and a frame with none recorded (it predates the stamp) or another is re-swept, never layered."""
    swept: object = source.get(_RESTRIKE_KEY)
    assert type(swept) is int and swept == restrike_max, (
        f"the committed 2-voice frame {frame!r} records {_RESTRIKE_KEY} {swept!r}, not {restrike_max}: its "
        f"countersubjects were not made and gated under this sweep's re-strike cap. Re-sweep the 2-voice frame "
        f"{frame!r} under the cap first (tools/dcp_subject_search.py, then tools/dcp_promote_subjects.py), then "
        f"layer")


def emit_subject_source(*, lines: list[str], source: dict[str, str | int]) -> None:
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


def emit_row_provenance(*, lines: list[str], pair: GeneratedSubjectPair) -> None:
    """A row's provenance: its `gesture:` (emit_gesture) and its `faults:` -- the listener-fault ledger's
    judgement of the SUBJECT line (subject_faults; subject_quality_first.md P8), written on every row, [] when
    fault-free. Stored so the manifest says why the quality-first order put a row where it did, and so a later
    ledger change is REPORTED (tools/dcp_rerank_manifest.py) rather than silently re-judged."""
    emit_gesture(lines=lines, pair=pair)
    faults: tuple[str, ...] = subject_faults(pitch_levels=pair.subject_pitch_levels,
                                             alteration=pair.subject_alteration)
    lines.append(f"    faults: [{', '.join(faults)}]")
