# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.
"""WHICH committed DCP row a brief draws -- the library selection, and nothing else.

Split from `subject_source_dcp` (M008): that module answers *produce a subject/pair for this
brief*, which since the solo rung landed is often answered without touching a manifest at all (a
product-A subject is COMPOSED on demand). This one answers the separate question the library path
still asks -- given the committed rows of a frame, which one is this brief's. The committed rows
are the UNION of the manifest's two spans (`_library_rows`), and then the ordered
filters a row must survive: the INTRICACY rung over its stamped invertibility profile, the
consort's PLAYABILITY, the register ARCH on the apex-seating weave path, and answer-cleanliness
where the exposition sounds a countersubject against the answer. Then a seed index over what is
left, or exactly the row a `subject_stem` pins. The seed-indexed walk also passes a MINOR row whose
subject never sounds its tonic (`_states_its_tonic`).

Every filter is a NECESSARY draw property applied BEFORE the seed index, so a blind seed can never
land on a row the piece cannot use; each one refuses with the fix named rather than widening the
pool (L021). A pin names its row directly and skips the pool filters -- EXCEPT answer-cleanliness.
The others narrow a blind draw (a pinned subject still deploys, warned), but a pair that is not
answer-clean cannot sound the exposition at all, so a pin on one is refused here, cause named,
rather than deep in the exordium recipe mid-compose. Both gates judge the pair the piece will PLAY, answering at
the brief's interval (`subject_source_answer.played_pair`). The `pair_from_survivor` (inside `played_pair`) and
`load_recipe` imports stay lazy for the reason the parent module's docstring gives: they pull the DCP bridge and would reintroduce the import cycle
the subject-source seam exists to break.
"""
from collections.abc import Callable
from itertools import islice
from pathlib import Path

from common.constants import (
    INTRICACY_LEVELS,
    INTRICACY_ORDINARY,
    INTRICACY_RICH,
    INTRICACY_SOLO,
    INTRICACY_TOUR_DE_FORCE,
    WEAVE_LINE_COUNT,
)
from common.domain import ResolvedBrief
from subject_draw_exhaustion import exhausted
from common.domain_formation_binding import FormationBinding
from common.subject_stem import stem_names
from mix.consort import load_consort_binding
from subject_source_admits import consort_admits
from subject_source_answer import answer_key, played_pair
from subject_source_exposition_seats import exposition_seats
from subject_source_register_admits import register_admits
from subject_head_rank import ranked_walk

# Double counterpoint at BOTH the tenth and the twelfth -- the `rich` rung's requirement.
_RICH_DISTANCES: frozenset[int] = frozenset({10, 12})


def _meets_intricacy(*, row: dict, level: str) -> bool:
    """Does the committed *row* satisfy intricacy *level*? An ORDERED rung over the row's
    stamped invertibility profile: `ordinary` admits any legal subject; `rich` requires
    double counterpoint at the tenth AND twelfth; `tour_de_force` requires that AND a
    viable stretto (the prize); `grail` requires that AND a viable MIRROR stretto (the
    subject strettos against its own melodic inversion -- the full four-capability grail,
    duetto_genre.md S1.4). The prize/grail is thus a QUERY over the profile, not a stored
    list (settled 2026-08-19), so the draw needs no re-sweep."""
    assert level in INTRICACY_LEVELS, (
        f"unknown intricacy level {level!r}; expected one of {list(INTRICACY_LEVELS)}"
    )
    if level in (INTRICACY_SOLO, INTRICACY_ORDINARY):
        return True     # solo (any subject, on-demand) and ordinary (any legal pair) admit all rows
    invertible: set[int] = {int(x) for x in (row.get("invertible_at") or [])}
    if not _RICH_DISTANCES <= invertible:
        return False
    if level == INTRICACY_RICH:
        return True
    if not row.get("stretto_offsets"):        # tour_de_force and grail: a viable stretto
        return False
    if level == INTRICACY_TOUR_DE_FORCE:
        return True
    # grail: also a viable mirror stretto (the fourth capability)
    return bool(row.get("inversion_stretto_offsets"))


def _recipe_needs_answer_clean(exordium: str) -> bool:
    """Does the brief's exposition recipe sound a countersubject against the ANSWER? Only the
    recipes that use `counter_subject_with_answer` (standard / three-part exposition) require an
    answer-clean pair -- `inverted_answer` / `stretto_exposition` use the countersubject against
    the SUBJECT and are answer-clean-agnostic (exordium_recipe_material). Lazy-imported: the
    exordium loader is a leaf (common.domain + material resolver), no engine, cycle-safe."""
    from exordium.exordium_recipe import load_recipe
    recipe = load_recipe(name=exordium)
    return any(spec.material == "counter_subject_with_answer" for spec in recipe.events)


def _row_answer_clean(row: dict, frame: dict, brief: ResolvedBrief) -> bool:
    """Whether a committed row's pair, answering at the brief's interval (`subject_source_answer.played_pair`), is
    answer-clean, always RECOMPUTED from the row's own pitches (`answer_profile`); the row's `answer_clean` stamp is
    a sweep-time cache and is not read, because it goes stale whenever the answer transform moves.
    The seam that filters a non-answer-clean row out of an answer-recipe draw and refuses a pin on
    one -- the DCP sweep refuses such pairs (subject_dcp_search), but a frame swept before stage D
    (2026-09-02) can hold non-clean rows (287 of 982 on the pre-stage-D 1-bar frame), and so can any
    frame swept before a change to `counterpoint.answer` (8 rows, 2026-09-21, #0510)."""
    return played_pair(row, frame, brief=brief).answer_clean


def _states_its_tonic(row: dict) -> bool:
    """Whether a row's subject can sound its own key: a MINOR subject must sound degree 1. One that never
    does, over the natural seventh, is heard in the relative major -- prize_Am_1502_336 (5 6 7 6 5 4 3 2 4 3)
    closes as III, and Bob, of the D-minor fugue4 pieces on it: "ends in the wrong key ... the subject never
    once states the key the piece ends in" (3 of 5 blind reads, 2026-10-03). Bach's minor fugue subjects
    sound their tonic. A major subject is not read: its relative key does not pull it (none named)."""
    assert isinstance(row.get("subject_degrees"), list) and row["subject_degrees"] and all(
        isinstance(d, int) and 1 <= d <= 7 for d in row["subject_degrees"]), (
        f"row {row.get('stem')!r}: subject_degrees must be a non-empty list of degrees 1-7, got "
        f"{row.get('subject_degrees')!r} -- the manifest row is malformed; re-promote the frame")
    return row["home_mode"] != "minor" or 1 in row["subject_degrees"]


def _library_rows(*, manifest: dict, manifest_path: Path) -> list[dict]:
    """Every committed row of *manifest* -- the library a draw and a pin both see: the
    `subjects:` span in its ranked order, then each `prizes:` row that span does not already
    list, in prize order.

    The library is the UNION of the two spans (#0497, operator ruling 2026-09-21). `prizes:`
    is the grail stratum emitted WHOLE so the `--manifest-limit` cap cannot drop it; `subjects:`
    is the ranked body CAPPED at that limit. A prize therefore appears in `subjects:` only when
    its RANK floats it inside the cap -- an invertible frame ranks grail-first so every prize
    does, but a LINE frame has no rung, its prizes scatter over the survivors, and the cap kept
    1 of the 13 on the invention's own frame. Reading `subjects:` alone left the other twelve
    reachable by a `--subject` pin and by no seed at all; it is the same defect
    `subject_dcp_layered` was ruled out of on 2026-09-01.

    Dedup is by `stem`, the row name this module already pins on -- a prize inside the cap is
    listed VERBATIM in both spans, so without it the invertible frame would draw its 33 prizes
    at double weight. Every committed row is named (operator ruling 2026-09-15), and an unnamed
    one is refused HERE rather than silently dropping the whole prize span behind a `None` key.
    """
    subjects: list[dict] = manifest.get("subjects") or []
    prizes: list[dict] = manifest.get("prizes") or []
    for row in subjects + prizes:
        assert isinstance(row.get("stem"), str) and row["stem"], (
            f"row (seed {row.get('seed')}, {row.get('home_mode')}) in {manifest_path} "
            f"carries no stem ({row.get('stem')!r}): the library is the union of the "
            f"prizes and subjects spans and names a row to dedup them. Name the frame's "
            f"rows with tools/dcp/dcp_finalize_manifest.py, then compose again."
        )
    listed: set[str] = {str(row["stem"]) for row in subjects}
    return subjects + [row for row in prizes if str(row["stem"]) not in listed]


def _frame_lines(frame: dict, manifest_path: Path) -> int:
    """The committed frame's own line count: its manifest header's `voice_count` (a `3v` frame's rows carry
    the CS2 triple), which the register-arch gate compares with `WEAVE_LINE_COUNT` (nvoice_parts.md S10.6
    item 124). External data: a header without it, or with a non-integer, is refused naming the fix."""
    assert "voice_count" in frame, (
        f"{manifest_path}: the frame header {frame} states no `voice_count`, the frame's own line count the "
        f"register-arch draw gate keys on; re-promote the frame (tools/dcp/dcp_promote_subjects.py) so its header "
        f"states it, then compose again.")
    lines: object = frame["voice_count"]
    assert isinstance(lines, int) and not isinstance(lines, bool), (
        f"{manifest_path}: the frame header's `voice_count` must be an integer line count, got {lines!r}; "
        f"re-promote the frame (tools/dcp/dcp_promote_subjects.py)")
    return lines


def _seat_check(*, brief: ResolvedBrief, frame: dict, manifest_path: Path) -> Callable[[dict], bool]:
    """Whether a row SEATS on the brief's consort: on an imitative two-line frame with two single-line players,
    every line on both players in the home key and the key its answer sounds in (`subject_source_answer.answer_key`,
    `subject_source_exposition_seats`; the span gate is
    octave-invariant and admitted subjects whose answer has no seat on a player -- the duetto recorder_duo G/1000's
    `range` errors); every row elsewhere. The seed walk SUBSTITUTES a row that does not seat, so a draw whose row
    seats is untouched (a filter would re-index every draw of the consort)."""
    stems: tuple[str, ...] | None = (None if brief.consort is None else
                                     load_consort_binding(brief.consort, voice_count=brief.voice_count, layout=brief.consort_layout).thematic_line_stems)
    if (stems is None or brief.composition_model != "imitative"
            or len(stems) != (lines := _frame_lines(frame, manifest_path)) or lines >= WEAVE_LINE_COUNT):
        return lambda row: True
    key: str = answer_key(brief)
    return lambda row: not exposition_seats(pair=played_pair(row, frame, brief=brief), instruments=stems,
                                            key=brief.home_key, answer_key=key)


def _consort_pool(*, pool: list[dict], brief: ResolvedBrief, frame: dict, frame_dir: str,
                  manifest_path: Path) -> list[dict]:
    """The draw pool the brief's consort can play. The consort gates run when the brief's consort binds a
    single-line player on a thematic part (`FormationBinding.thematic_line_stems`); a keyboard consort binds none, so the pool
    returns untouched and the draw stays byte-identical, as it does with no consort.

    Consort admissibility (#0345, Tier-1 NECESSARY gate): skip rows the consort physically cannot play
    (compass) BEFORE the seed index, so the seed never lands on an unplayable subject. Developability still
    owns the rest (the solve).

    Register-arch admissibility (operator ruling 2026-08-31): the apex-seating weave path (an imitative
    piece on a three-line complex) screeches a subject whose line perforates the register arch in EVERY
    voice -- its head seats under the apex nowhere, so it sounds above the register plan wherever the
    imitative scheme deploys it. Drop those rows BEFORE the seed index so a blind seed never lands on one; a
    PINNED subject bypasses (this filter narrows only the random draw). The gate keys on the FRAME's own
    line count (its manifest header, `_frame_lines`), the complex the weave realises, not the brief's voice
    count (nvoice_parts.md S10.6 item 124); the imitative clause keeps the canon's frames out. A two-line
    frame's block path neither seats to apex nor perforates, so it keeps the byte-identical draw. The arch
    scores the consort's own binding -- the same binding the driver scores (driver_resolve._resolve_scoring),
    a part's actuator included."""
    if brief.consort is None:
        return pool
    binding: FormationBinding = load_consort_binding(brief.consort, voice_count=brief.voice_count, layout=brief.consort_layout)
    stems: tuple[str, ...] | None = binding.thematic_line_stems
    if stems is None:
        return pool
    playable: list[dict] = [row for row in pool if not consort_admits(row=row, instruments=stems, mode=brief.mode)]
    assert playable, (
        f"committed frame {frame_dir!r}: no {brief.mode} subject at intricacy "
        f"{brief.intricacy!r} is playable by consort {list(stems)} "
        f"({len(pool)} exist ignoring the consort) -- re-sweep the frame within a "
        f"consort-playable compass, or bind a wider consort."
    )
    if brief.composition_model != "imitative" or _frame_lines(frame, manifest_path) < WEAVE_LINE_COUNT:
        return playable
    under_arch: list[dict] = [row for row in playable if not register_admits(
        row=row, binding=binding, key=brief.home_key, metre=brief.metre)]
    assert under_arch, (
        f"committed frame {frame_dir!r}: no {brief.mode} subject at intricacy "
        f"{brief.intricacy!r} seats under the register arch of consort "
        f"{list(stems)} ({len(playable)} are consort-playable) -- re-sweep "
        f"the frame within the arch, or widen the consort's register."
    )
    return under_arch


def _select_row(
    *, manifest: dict, brief: ResolvedBrief, frame_dir: str, manifest_path: Path, pinned: list[dict],
) -> dict:
    """The library row this brief draws, from the manifest's whole committed library
    (`_library_rows`: both spans). A pinned `subject_stem` names one row exactly (ignoring case,
    `stem_names`) of that library or of the frame's PIN-ONLY store *pinned* (subject_source_dcp_pinned:
    rows a re-sweep dropped that a published or approved piece pins), refused only when the exposition
    needs an answer-clean pair and that row is not one; otherwise a mode-filtered, seed-indexed draw
    (one row per frame/mode/seed) over the library alone -- no blind draw sees the pin-only store."""
    frame: dict = manifest["frame"]
    library: list[dict] = _library_rows(manifest=manifest, manifest_path=manifest_path)
    require_answer_clean: bool = _recipe_needs_answer_clean(brief.exordium)
    if brief.subject_stem is not None:
        # A stem in BOTH the library and the pin-only store would make the pin ambiguous: the store keeps a row
        # a re-sweep DROPPED, and the promote refuses a manifest that reuses one of its stems.
        clash: list[str] = [str(p["stem"]) for p in pinned
                            if any(stem_names(pin=str(p["stem"]), stem=str(r["stem"])) for r in library)]
        assert not clash, (
            f"committed frame {frame_dir!r} lists {clash} in its manifest AND in its pin-only store: a pin must "
            f"name one row. Rename the swept row(s) in {manifest_path} (a promote refuses this, "
            f"subject_dcp_promote) -- the store keeps the subject a published piece was composed on.")
        named: list[dict] = [
            r for r in library + pinned if stem_names(pin=brief.subject_stem, stem=str(r["stem"]))]
        assert named, (
            f"pinned subject_stem {brief.subject_stem!r} is not in committed frame "
            f"{frame_dir!r} ({manifest_path}) nor in its pin-only store, even ignoring case -- check "
            f"the stem; a subject a re-sweep dropped that a piece still pins goes back VERBATIM into "
            f"the frame's pinned_subjects.yaml (subject_source_dcp_pinned)."
        )
        assert len(named) == 1, (
            f"pinned subject_stem {brief.subject_stem!r} names {len(named)} rows of committed "
            f"frame {frame_dir!r} that differ only by case ({[r['stem'] for r in named]}): a pin "
            f"must name one row. Rename all but one of them in {manifest_path}."
        )
        # The one pool gate a pin still obeys (module docstring): answer-cleanliness is not a
        # narrowing of a blind draw but a property the exposition cannot sound without.
        assert not require_answer_clean or _row_answer_clean(named[0], frame, brief), (
            f"pinned subject_stem {brief.subject_stem!r} is not answer_clean: the "
            f"{brief.exordium!r} exposition sounds the countersubject against the ANSWER, and "
            f"the countersubject transported over this subject's answer carries a hard fault "
            f"(stage D, judged as it sounds: #0391). Pin another stem from {frame_dir!r}, or "
            f"re-sweep and re-promote the frame (the sweep refuses such pairs)."
        )
        return named[0]
    by_mode: list[dict] = [row for row in library if row["home_mode"] == brief.mode]
    assert by_mode, (
        f"committed frame {frame_dir!r} has no {brief.mode} subject: re-sweep the "
        f"frame with a mode covering {brief.mode} and re-promote it."
    )
    # The intricacy rung filters the mode pool to the chosen stratum of the invertibility
    # profile BEFORE the seed-index -- the prize is a query over the committed rows, not a
    # stored list (settled 2026-08-19). `ordinary` is the whole pool (byte-identical draw).
    pool: list[dict] = [row for row in by_mode if _meets_intricacy(row=row, level=brief.intricacy)]
    assert pool, (
        f"committed frame {frame_dir!r} has no {brief.mode} subject at intricacy "
        f"{brief.intricacy!r} ({len(by_mode)} exist at 'ordinary'): draw a lower rung "
        f"(ordinary < rich < tour_de_force), or re-sweep/re-promote a frame that reaches it."
    )
    # The consort gates (`_consort_pool`): playability, then the register arch on the apex-seating
    # weave path -- both BEFORE the seed index.
    # ... then, where the brief carries the work's opening cell, the pool RANKED by it and walked from its head
    # (`subject_head_rank`, toccata_implement.md S4c item 8); else the seed index, byte-identical.
    pool, start = ranked_walk(_consort_pool(pool=pool, brief=brief, frame=frame, frame_dir=frame_dir,
                                            manifest_path=manifest_path), brief=brief)
    # When the exposition sounds a countersubject against the ANSWER, the drawn pair must be
    # answer-clean or the recipe throws (exordium_recipe_material) -- a NECESSARY draw property, like
    # the consort/register gates. Walk forward from the seed index (substitute-on-refuse) to the
    # first answer-clean row; a recipe that does not need it takes the seed-indexed row directly
    # (byte-identical). The pinned-stem path above applies the same property to its one named row
    # (refuse, never substitute -- a pin names one exact row).
    seats: Callable[[dict], bool] = _seat_check(brief=brief, frame=frame, manifest_path=manifest_path)
    rows = (pool[(start + k) % len(pool)] for k in range(len(pool)))  # lawcheck: L028 deterministic circular walk over library ranks
    eligible = (row for row in rows if
                _states_its_tonic(row) and (not require_answer_clean or _row_answer_clean(row, frame, brief)) and seats(row))
    if (selected := next(islice(eligible, brief.draw_offset, None), None)) is not None:
        return selected
    if brief.draw_offset:
        exhausted(brief=brief, frame_dir=frame_dir)
    assert False, (
        f"committed frame {frame_dir!r}: no {brief.mode} subject at intricacy {brief.intricacy!r} "
        f"states its tonic and is answer_clean (needed when the {brief.exordium!r} exposition sounds the "
        f"countersubject against the answer) and seats on consort {brief.consort!r} in {brief.home_key} and its answer's key. Re-sweep the frame "
        f"(the sweep refuses non-answer-clean pairs; within the consort's compasses), choose another exposition, "
        f"or bind a wider consort (L030)."
    )
