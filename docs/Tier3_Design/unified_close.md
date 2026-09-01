# Unified close engine — the appended N-voice final for every genre

**Status: Stages 1–2 BUILT + operator-approved (worktree `s/unified-close`); Stage 3 open.**
Operator rulings this session:
the engine composes the body, then a *separate close engine* appends the final cadence;
this is **one mechanism for all genres** (not a weave special-case), the weave-native
`weave_cadence.cadence_notes` is **excised**, the shared close is **voice-count-general**
(2/3/4), and its material is a **real mined Bach final** at every voice count.

This supersedes the weaver design `weaver_design/weaver_algorithm.md` §4.6 (which foresaw a
bespoke weave clausula) and completes the dormant **S5.10** append seam already anticipated
in `formal_planner.py`, `plan_invariants.assert_declared_total_matches_spans`, and
`common/domain_form.py`.

## The two things that were wrong

1. **Two cadence systems.** Prelude/invention render the final through the shared
   `driver._render_cadences → cadence.render_cadence`; the weave carried its own 3-voice
   clausula (`weave_cadence.cadence_notes`), used only by the reference `weave_plan` and
   never by the live pipeline. `_is_woven` made `_render_body_stages` `return ()` before the
   cadence stage, so the woven sinfonia **stopped mid-figure** — its `plan.cadences` already
   held a final PAC at the last bar, never rendered.

2. **The shared close was 2-voice.** `render_retrieved` emitted `hi→top`, `lo→bass` only;
   on a 3-voice piece the inner voice was silent. The vocabulary
   (`data/cadences/bach_finals.json`) reduced every final — 3-voice sinfonias included — to
   its outer pair via `outer_lines`.

3. **Placement disagreed with itself.** The live block path is *carve-out*
   (`total_bars == body_bars`, the body reserves the final bars). The weaver fills its whole
   `body_bars`. The design docs describe *append* (extend `total_bars`), and S5.10 was built
   but dormant (no caller of `assert_declared_total_matches_spans`).

## The canonical target

> The model composes bars `1..body_bars`. The **close engine appends** the final cadence at
> `body_bars+1 .. body_bars+final.bars`, sets `total_bars = body_bars + final.bars`, and the
> S5.10 gate asserts `total_bars == body_bars + len(appended_bars)`. The final is an
> **N-voice retrieved Bach gesture**, N = the piece's `voice_count`.

`ClosePlan.span_bars` (the S5.3 corpus close-*shape* budget) stays the separate thing it is —
it governs `--bars` accounting and the bar-context multipliers, not the appended count. S5.10
measures the range the close engine **actually appended** (the final cadence's bars), per the
existing `assert_declared_total_matches_spans` contract.

## Stage 1 — the N-voice retrieved final (foundation) — **BUILT**

**Data.** `extract_bach_finals` stores the closing window two ways (rebuilt from `canonical.db`,
main checkout): the sounding **`verticals`** (per attack `[onset, span, [midi…]]`, top→bottom) for
the two-voice frame, and the true per-actuator **`voices`** (each note `[onset, dur, midi]`,
register-sorted) for the N-voice close. Scalar descriptors unchanged.

*Why voices, not strata:* a strata reduction of a real three-part texture jumps between voices
wherever they cross or one rests (a 32-semitone "inner voice"). Per-actuator lines are Bach's actual
voices — coherent, each within a singable ambit — and are what fit a consort.

**Reduction.** `strata_lines(verticals, 2)` is byte-identical to the retired `outer_lines`, so
**2-voice inventions are unchanged** (verified: invention C/1000 byte-for-byte vs master).
`_reduce_to_n_voices(voices, n)` keeps the essential `n` **monophonic** voices by register —
soprano, bass, and the inner voice(s) nearest the evenly-spaced middle — so Bach's four- and
five-part closes reduce to three cleanly (keyboard/organ actuators, being polyphonic, are dropped
by `_strictly_monophonic`).

**Draw.** `draw_retrieved_final(*, …, voice_count)` splits: `voice_count == 2` is the unchanged outer
frame; `>= 3` takes finals with **≥ n monophonic voices**, reduces to `n`, and requires a **FULL,
rooted close** — the bass resolves to the tonic and **every** voice is still sounding at that
resolution, together a tonic triad (`_closes_rooted_triad`, anchored on the bass's own last note so
a bass-dropout junk close is rejected, and requiring all voices present so no upper voice vanishes).
Plus STAMPABILITY, FIT (leap / parallel-unison run), LANDING. No fallback (L030).

**Domain.** `RetrievedFinal.lines: tuple[line, …]` top→bottom; `hi = lines[0]`, `lo = lines[-1]`
as properties (back-compat).

**Render.** `render_retrieved` maps `lines[k]` onto the scoring voices top→bottom (`voice_layout`).
The two-voice frame keeps Bach's exact spacing (one whole-gesture octave shift, unchanged). An
N-voice close **seats each voice into its own instrument's compass** (`_seat_to_compass`, key- and
register-independent — the "relative pitches, any key" requirement) and stamps Bach's own durations
and **rests** (a voice that resolved early stays silent; the two-voice frame's last note is still
held to the barline).

**Two coupling fixes the append surfaced (both scoped to the retrieved-cadence span, additive):**
the checker's `exposed_second_over_sustain` now takes `retrieved_spans` (a transplanted Bach
suspension is correct counterpoint, not a fault — every sibling check already exempts it); and the
wind-breath pass (`playability.breath`) leaves the retrieved span untouched (breathing a 2-bar real
gesture both mangles the resolution and can halve a stamped 32nd to an off-grid 1/64).

## Stage 2 — the weave through the shared engine — **BUILT**

`close.close_append.append_final_close(plan)` (run in `driver.compose` for the woven path) moves the
plan's final cadence to resolve at `body_bars + final.bars`, extends `total_bars`, pads the arc's
tension curve, and **extends the harmonic grid** over the appended bars (a home-key V→i, so the
annotation's key/chord bands tile the whole piece). `_render_body_stages`' woven branch lays the
body then calls `_render_cadences` (which stamps the appended final); `_is_woven` no longer
short-circuits the cadence stage. `weave_cadence.cadence_notes` is excised (and its reference use in
`weave_plan.compose_example_a`). The three-voice sinfonia gets a real three-voice Bach close, 0
errors, operator-approved (Am/1000). The S5.10 post-close GATE
(`plan_invariants.assert_declared_total_matches_spans`) is not yet wired for the woven plan (its
reach computation counts episodes/figurations, not imitative entries) — deferred to Stage 3.

## Stage 3 — retrofit the block genres to append

Prelude/invention stop reserving the final bars: the body fills `body_bars`, the close appends,
`total_bars` extends. **This changes every prelude/invention** (they grow by the final's bars) —
the accepted byte-break that makes the placement truly unified.

## 4-voice

Nothing voice-count-specific is hard-coded: the draw takes `voice_count`, the reducer takes `n`,
the renderer iterates `lines`. Adding 4-voice support is: mine 4-voice finals (already present in
the vocabulary as `voice_count >= 4` sources) and compose a 4-voice genre — no close-engine code
change.

## Docs to update as behaviour lands

`weaver_design/weaver_algorithm.md` §4.6, `cadence_renderer.md`, `cadence_retrieval` docstrings,
`data/cadences/_readme.md`, and any spec stating the close is 2-voice or the weave has no cadence.
