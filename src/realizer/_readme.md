# realizer

The **recipe-driven realizer** — the faithful executor for `transform(material)`. A mined
figure recipe plus a resolved plan go in; notes come out. Dispatch is a table, not an if-chain,
and every mined distribution is resolved to a concrete value by position rather than sampled
freely.

**Driver and context**

- `span_render_loop.py` — the spun-path Forms' shared body loop (`device_schedule` and
  `prelude_arch`): every figuration span in bar order through `realize_span`, threading two
  seam states -- the one seam carry and the companion state -- and asserting that no span renders a
  voice its planned texture seats T (a D.solo's non-runner, S1.0 C7): since S1.4 B1 a solo renders its
  runner alone (`realize_spun_delegate`, which calls `render_spun_span` with no second voice), never
  render-and-drop. Its per-span `SpanTally` feeds the trace tree's realise leaf.
- `companion_state.py` — the N-voice companion state (prelude_voices.md §10 S1.5a): each voice's close of
  a spun span (`companion_after`) and whether it seeds the principal's first position in the next
  (`companion_seed`: same seat class, the adjacent spun span, re-expressed exactly in the new key, inside
  the first window's lane), with the one trace label (`companion_label`). Until S1.5a's commit B the loop
  threads it only when asked (`thread_companions`, S1.5a's dark reporter); production starts every span
  unseeded.
- `realize_span.py` — the driver for one figuration span; `realize_table.py` — the figure
  primitive dispatch table; `realize_emit.py` — the per-span emit tail.
- `realize_context.py` — the resolution context and its position-parameterised selector.
- `realize_plan.py` — the resolved plan carried alongside, and the one statement of a span's phrase
  index and V001 Locus (`phrase_indices`, `span_locus`) that the texture planner and the render share.
- `realize_contract.py` — the pre-emit construction contract: what must hold before a note is
  written.
- `realize_pack.py` — the bar-budget run-packing loop.
- `seam_carry.py` — the ONE seam carry (prelude_voices.md §10 S1.5b R0): every span's close per voice
  index, handed to the next span (`span_close`); a spun span reads only a spun close (`spun_prior`) and
  threads its chord windows with `window_close`; a pedal span logs its seam against a pedal close
  (`seam_faults`). It replaced `realize_seam.py`'s role-keyed `SpanCarry` and `spun_carry.py`'s `SpunCarry`.

**Recipes and distributions**

- `realize_recipe.py`, `realize_recipe_load.py` — the enriched mined figure recipe and its
  loading/merging.
- `realize_dist.py`, `realize_resolve.py` — the mined-distribution kernel and its
  resolution to concrete values.

**Figure primitives**

- `realize_broken_chord.py` (arpeggio), `realize_scale.py`, `realize_osc_axis.py` (the diatonic
  oscillate family), `realize_hold.py` (the holder / frame line), `realize_ladder.py` (the
  chord-tone ladder with explicit diatonic positions, never proximity).
- The sub-bar chord window (the harmonic grain everything is seated against) is
  `register/chord_window.py` since S1.0 C10 -- the VM's pedal gather and the spun orchestrator
  (`spun_gesture`) both walk it, and the spun pair seat is `register/support_seat.py`. Where a
  window opens inside a statement of the spun figure, the statement's tail is re-fitted onto the new
  chord strand by strand (`spun_refit.py`), and the moving peer's first onset there is a line onset
  onto that chord (`spun_peer_change.py`) -- the prelude break plan's B3 refit. A bar's figure OPENS on the
  offset its caller names (`spun_bar.entry_opening`: the rotation's rule, or a planned figure entry's member,
  `praeludium_figure_entry.md`); `spun_bar.bar_raw_figure` is the bar's raw figure the entry plan compares.

**The companion / line-engine socket**

- `realize_roles.py` — the line-role model: which voice a line writes, its vertical sense, whom
  it vetoes against.
- `realize_companion.py`, `realize_companion_ctx.py`, `realize_companion_table.py` — the
  holder voice and its dispatch across drone / follower / walk / tacet.
- `realize_follower.py` — the echo follower (bound as the `follower` companion name);
  `realize_carrier.py` — the companion's threaded memory (`CarrierToken`), which `realize_span`
  seeds and advances bar to bar. The carrier-swap dialogue driver `realize_dialogue.py` was
  test-only and was deleted at the parts core's K3.
- `realize_walk.py` — the walking-bass companion; `realize_degree.py` — the shared degree
  helper.
- `realize_parallel_filter.py` — the companion's one hard candidate filter: widen or throw.

## Outputs

The realised notes of a span — the concrete surface a mined recipe describes.
