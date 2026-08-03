## 2026-08-03 (13:00) — span_bars re-grounded from the inventions slice; the second-voice contract is an object

## 1. The `max_leap` break on master — root-caused, not patched

`invention_schedule` (and any piece routed to the spun-suspension second voice) died at render
with `_suspension_support() got an unexpected keyword argument 'max_leap'`.

**Root cause.** The span orchestrator's second-voice contract was
`SecondVoice = Callable[..., tuple[list[RawNote], int]]`. An ellipsis erases the parameter list,
so the four implementations respelled the same thirteen keywords by hand and nothing in the tree
could compare them against the one call site. 47446dec widened the call site with `max_leap` and
updated three of the four.

**Fix.** The contract is now one frozen `SecondVoiceRequest`
(`src/figuration/figuration_spun_request.py`): the orchestrator builds it once per bar, every
implementation reads the fields it needs, and widening it means adding a field — which no
implementation can fail to accept. Every field is required. `tests/spun_second_voice_contract_test.py`
calls all four with the orchestrator's own request, at import-cheap speed.

**A second half-landing, found by checking every implementation as asked.** `spin_bar_suspension`
took `max_leap` and forwarded it to `_ranked_support_positions` — but not `prev_midi`, which
`_playable_leaps` needs as its reference pitch. With `prev_midi=None` the filter returns every
candidate unchanged, so the leap ceiling was **inert on the whole suspension family**. It now
passes the same seam-surviving reference `spin_bar_support` uses (the within-span predecessor,
else the SpunCarry's closing note). The TypeError was the visible half of 47446dec's miss; this
was the substantive half.

Also fixed, pre-existing on master: `tests/device_schedule_recipes_test.py` could not be
COLLECTED — it imports `next_progression`, which 47446dec deleted. Its four `realise_device` calls
now pass a `progression` slice, and the `next_progression` fixture is replaced by one that holds
the slice-length contract that took its place.

## 2. The two tests reported RED are GREEN

`tests/archetype_steer_test.py` — all 13 pass on master at 01f2e3b8 (1201s), including
`check_pinned_triadic_head_is_thirds` and `check_pinned_sequence_head_repeats_a_cell`.

Provenance, established statically before running: nothing changed since 1d47a385 (2026-08-01,
63 commits) is reachable from `subject_generator.generate`. Computed as the AST import closure of
that module (138 modules) intersected with every `src/**.py` touched since — the intersection is
empty, and no data file it reads was touched either. The invention branch could not have caused
them, and neither could 47446dec.

Still broken on master, unrelated and not touched: `tests/compose_test.py` cannot be collected
(`tools/compose.py` does `from compose_render_args import ...`, which is not importable when
`tools.compose` is imported as a package module — packaging drift from 8de42a03).

## 3. `span_bars` re-grounded from the slice

All eight `span_bars` in `base_recipes.yaml` were hand-authored and shared by every
device-schedule genre. The ear falsified the first: `D.solo: 6` plus the model-authored opening
head gave **seven unaccompanied opening bars** on Am/1000.

**What the corpus says.** Measured on the same fifteen movements the schedule was mined from
(`data/mined/inventions/detected_raw.json`), two facts separate the devices without anyone
asserting anything:

    device            detected-bar cover (median of its members)
    D.trade                       0.955
    D.sequence.down               0.160
    D.sequence.up                 0.111
    D.pedal                       0.067
    D.modulate                    0.059
    D.solo                        0.038
    D.imitate                     0.034
    D.close                       0.031

An invention is ONE ground texture with EPISODES cut into it. The executor tiles a PARTITION, so
the two need different questions — and the min–max envelope answers neither: `D.sequence.down` in
1367 is detected from bar 3 to bar 47 and every one of its runs is 3 to 5 bars.

    device            authored   mined   basis
    D.solo                   6       1   median of 9 runs (1..2 bars)
    D.sequence.down          6       3   median of 21 runs (3..5)
    D.sequence.up            6       3   median of 12 runs (3..4)
    D.modulate               4       2   median of 3 runs (2..4)   [n=3, thin]
    D.pedal                  3       4   median of 1 run (4..4)    [n=1, thin]
    D.trade                  4      19   GROUND: median residual over 15/15 member paths (11..53)
    D.imitate                4       4   NOT MINED — kept
    D.close                  2       2   NOT MINED — kept

`D.imitate` and `D.close` are **declined, not mined**: their detectors report a point, not a
duration (`imitate_bars` flags each bar in which a lower voice restates the head contour, so all
10 runs are 1 bar by construction; `_close` returns the final bar plus its dominant, so all 15 are
1 or 2). Emitting those medians would publish a detector's shape as a measurement. The emitted
grammar says so in its own comments.

The ground's number is not a run length — under a partition model the ground is definitionally
what the episodes leave. It is solved so that Σ span reproduces each member's own bar count on its
own device path, and the residual spread (11..53) is reported rather than smoothed.

**Where it lives.** NOT in `base_recipes.yaml`: a length mined from fifteen inventions must not
re-size five prelude genres, which is the classifier's collision moved into a different column.
The slice's own grammar carries a `span_bars:` block that overrides the base recipe **per device**;
a slice that has not been span-mined composes byte-unchanged. One resolver
(`device_schedule_geometry.span_bars_of`) serves the walk's length target, the emergent total and
the tiling weights, so a piece's bar count and its blocks cannot read different numbers.

New: `src/analysis/device/extract_span_bars.py` (the mine, with `device_bars.run_lengths` and
`maximal_runs` beside `consecutive_runs`), `tests/analysis/span_bars_mine_test.py`,
`tests/device_schedule_span_bars_test.py`. The committed `inventions.yaml` reproduces exactly from
the CLI.

## 4. Result — measured, 12-piece sweep (Am + C, seeds 1000-1005)

                          authored spans        mined spans      corpus (15 inventions)
    solo opening bars     7 (Am/1000)           2                 1-2 strict / 0.5-3 textural
    piece length          9..33, median 23      22..44, median 34   21..62, median 32
    inside the band       8 of 12               12 of 12
    gate errors           0 of 12               2 of 12

Am/1000: 28 bars, D.solo b2 only, 0 errors 0 warnings. C/1003: 32 bars.

## 5. The two new faults — diagnosed, NOT patched (a hard stop, way_of_working)

`C/1003 physical_leap` at b22 (53→79, 26 semitones, voice 0) and `Am/1005 parallel_perfect` at
b20. Both sit at or immediately after the end of the 19-bar `D.trade` block.

**It is not the mined spans, and it is not the length.** Measuring the widest voice-0 leap in
every piece of both sweeps:

    authored spans:  21, 21, 21, 20, 19, 19, ...   over the 24-semitone ceiling: 0 of 12
    mined spans:     26, 21, 21, 21, 19, 19, ...   over the ceiling:             1 of 12

Median per-bar voice-0 register move on C/1003 is 3.8 (authored) against 4.0 (mined) — unchanged.
**The figure voice has no physical-leap bound at all.** 47446dec gave one to the held support
(`_playable_leaps`) and not to the figure, whose register is seated per bar from
`planner.figure_register_trajectory`. The authored spans were already producing 21-semitone leaps,
three semitones inside the ceiling; one sample crossed. This is a latent defect the old lengths
happened to hide, in the register area the harmonic-grammar campaign already has open (47446dec's
own step-4 falsification split on exactly it). Bounding it at render time would be a clamp on a
generation knob, which is the hard stop — the fix belongs in the trajectory and needs the ear.

## 6. Perceptual read of Am/1000 — NOT a blind Bob pass

Stated as such: I hold the context Bob must be denied, so this is observation, not a verdict.
Bars 1-2 unaccompanied, bass enters b3. Through b3-21 the two voices alternate the running
carrier (16/6, 16/4, 8/16, 4/8 notes per bar) — the complementary-rhythm contract, co-equal.
b25-27 the density collapses 12→4→1 over v1 8→2→2 — the corpus's 1-3 bar brake.

One thing the new length exposes: that 4-bar density cycle **repeats about five times across the
19-bar trade block**. Pitch content varies (the checker finds no literal repeat), but the textural
period does not — `D.trade` swaps on a fixed `swap_period_bars: 2` and never changes it. The
opening dossier is explicit that the swap period is the escalation lever ("halving that period is
the standard, and often the only, structural escalation"). At the authored 4-bar trade block this
could not be heard; at 19 bars it can. Next candidate, ear-gated.

## Checks

lawcheck clean on every changed file. `workflow/tools/validate.py`: OK, 265 findings valid.
Targeted pytest: 295 passed / 42 skipped (analysis, device_schedule loader+recipes+walk, spun
contract, fortspinnung) plus 50 passed (device_schedule model/roundtrip/length/plan_tree, spun
textures, span_bars) plus 13 passed (archetype_steer). Full suite not run, per house rule.
