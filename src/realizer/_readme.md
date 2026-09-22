# realizer

The **recipe-driven realizer** — the faithful executor for `transform(material)`. A mined
figure recipe plus a resolved plan go in; notes come out. Dispatch is a table, not an if-chain,
and every mined distribution is resolved to a concrete value by position rather than sampled
freely.

**Driver and context**

- `realize_span.py` — the driver for one figuration span; `realize_table.py` — the figure
  primitive dispatch table; `realize_emit.py` — the per-span emit tail.
- `realize_context.py` — the resolution context and its position-parameterised selector.
- `realize_plan.py` — the resolved plan carried alongside.
- `realize_contract.py` — the pre-emit construction contract: what must hold before a note is
  written.
- `realize_pack.py` — the bar-budget run-packing loop.
- `realize_seam.py` — cross-span seam continuity.

**Recipes and distributions**

- `realize_recipe.py`, `realize_recipe_load.py` — the enriched mined figure recipe and its
  loading/merging.
- `realize_dist.py`, `realize_resolve.py` — the mined-distribution kernel and its
  resolution to concrete values.

**Figure primitives**

- `realize_broken_chord.py` (arpeggio), `realize_scale.py`, `realize_osc_axis.py` (the diatonic
  oscillate family), `realize_hold.py` (the holder / frame line), `realize_ladder.py` (the
  chord-tone ladder with explicit diatonic positions, never proximity).
- `realize_window.py` — the sub-bar chord window: the harmonic grain everything is seated
  against -- the VM's pedal gather and the spun orchestrator (`spun_gesture`) both walk it. Where a
  window opens inside a statement of the spun figure, the statement's tail is re-fitted onto the new
  chord strand by strand (`spun_refit.py`), and the moving peer's first onset there is a line onset
  onto that chord (`spun_peer_change.py`) -- the prelude break plan's B3 refit.
- `spun_long_note.py` -- the note that sounds LONG takes the consonance (#0508, operator ruling
  2026-09-21). On the elaborate path, one pass over each chord window's assembled figure: a note
  longer than its statement's shortest value snaps to the nearest chord tone consonant with the
  bass sounding under it (the root when the figure runs above), declining any target that would
  mint a checker `literal_repeat`; the quality-tone weave (`spun_weave`) leaves those notes alone.

**The companion / line-engine socket**

- `realize_roles.py` — the line-role model; capabilities are data.
- `realize_companion.py`, `realize_companion_ctx.py`, `realize_companion_table.py` — the
  holder voice and its dispatch across drone / follower / walk / tacet.
- `realize_follower.py`, `realize_carrier.py`, `realize_dialogue.py` — the carrier-swap
  dialogue: the running figure migrating between voices, with the follower's threaded memory.
- `realize_walk.py` — the walking-bass companion; `realize_degree.py` — the shared degree
  helper.
- `realize_parallel_filter.py` — the companion's one hard candidate filter: widen or throw.

## Outputs

The realised notes of a span — the concrete surface a mined recipe describes.
