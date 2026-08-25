---
id: 0328
slug: chain-of-sevenths-dwelling-sequences
severity: medium
disposition: wontfix
scope: src/composition_model/device_schedule_model.py, src/composition_model/device_schedule_geometry.py, src/planner/phrase_plan.py, src/planner/harmonic_planner.py, src/device_schedule/device_isa.py, data/grammars/device_schedule/motion_preludes.yaml
rules: [E010, L028, L030]
blocked_by: []
---

# The descending-fifths sequences should be a chain of sevenths, but a fast per-bar chord
# cannot voice one — the sequence chords must DWELL

**⚠️ TRICKY — think before attacking. Do NOT hack this onto the tail of another session.**
The dwell itself is easy; making the rest of the piece re-plan around a longer body is the
real work, and getting the ordering wrong silently desynchronises the tiling. Design the
length-planning-with-dwell FIRST, on paper, before touching code. See § *Why it is tricky*.

## UPDATE 2026-08-24 — the 3/4 gate-MISS is fixed (MIN_SEVENTH_SPAN ½ → ¾); the dwell redesign STANDS OPEN

A sub-issue of this finding was closed on `s/prelude-seeds-clean`: the note-stream 7th gate was
calibrated to a half note (a 2/4 bar = ½ = the threshold → triad), but a single **3/4 or 6/8** bar
spans ¾ > ½, so it slipped the gate and drew a seventh the sparse per-bar figuration could not sound
— `chord_not_stated` on every 3/4 prelude (seeds 2/4/7/9). `MIN_SEVENTH_SPAN` was raised to **¾** so a
single per-bar chord draws a triad regardless of metre (operator ruling 2026-08-24, "a single per-bar
chord draws a triad"). Device-schedule-scoped in effect (only that path draws qualities), barring-
invariant in mechanism (a pure span threshold). The **durable** form the operator preferred — a
free-accompaniment-**onset-count** gate that kills the metre dependence entirely — lives at the
realization layer and belongs to THIS finding's dwell redesign (the onset count is a realization
property, not available at the draw layer). So the 3/4 preludes are now honestly triadic; the
**sequences-dwell-to-earn-their-sevenths** core below is untouched and remains the open work.

## What is wanted (operator, 2026-08-24)

A Baroque descending-fifths sequence is a **chain of sevenths**: each chord is a seventh whose
7th resolves down a step into the next chord's third (ii⁷→V⁷→I, Dm⁷→G⁷→C…). That is where 7ths
most belong, and it is the color a 2-voice motion prelude wants in its body.

The operator chose **option A**: give each sequence **more bars** so its full descending-fifths
chain dwells **2 bars per step**, keeping the sequence's harmonic *range* intact. (Option B —
same bars, half the steps — was rejected: it shortens the chain and shifts the seam.)

## Why it is needed now (the enabling change landed this session)

The **note-stream duration gate** landed on branch `s/prelude-audition-fixes`
(`quality_draw.draw_quality`, `common.constants_harmonic_grammar.MIN_SEVENTH_SPAN = 1/2` whole
note): a chord too brief to sound a fourth distinct tone draws a plain **triad**, because a fast
2/4 bar (a single held accompaniment onset) physically cannot voice the 7th — measured, bars 2/8
of prelude/F/42 had a lone bass note under the figure. The gate is on the chord's **span in the
note stream**, never the bar or the metre (the same notes barred 6/8 or 2/4 are the same notes).

Consequence: with the prelude's **per-bar** harmonic rhythm, *every* body chord is one half-note
slot → the gate makes the whole body **triadic**. To get 7ths back, a chord must **dwell** long
enough (span > `MIN_SEVENTH_SPAN`). The sequence is the place to spend those bars.

**Everything downstream of the dwell already works** — no new voicing code is needed:
- `quality_draw` will DRAW the 7th on a chord whose span exceeds the gate (automatic).
- The peer bias (`spun_peer._ranked_peer_positions` `want` term, `spun_vertical.quality_tone_pcs`)
  already **voices** an unstated mandatory quality tone when the accompaniment has a free onset —
  and a 2-bar chord gives it one. Verified this session: bar 11's vii° dim-5th voiced once the
  accompaniment had ≥2 onsets.
- Q3 (`quality_invariants._drawable_palette`) is already length-aware, so a length-forced triad
  repeat is exempt and a dwelling 7th is a genuine quality change (no false Q3 fire).

So the ONLY missing pieces are (1) making sequence chords dwell and (2) a slot-coalesce pass.

## The mechanism (sketch — verify against the code, do not trust verbatim)

1. **Grow the sequence blocks.** `data/grammars/device_schedule/motion_preludes.yaml` `span_bars`
   gives `D.sequence.down: 3, D.sequence.up: 3` (mined medians). Option A doubles a sequence's
   bars: N fifths-steps → 2N bars. This grows `total_bars`.
2. **Dwell the roots.** For a sequence span, the per-bar root plan must repeat each fifths-step:
   `[d0,d0,d1,d1,…,d_{N-1},d_{N-1}]` — the SAME N degrees, each ×2. **Continuity insight:** because
   the endpoint stays `d_{N-1}` (same as the un-dwelled N-bar sequence), the next block continues
   from `d_{N-1}`'s successor exactly as before — the fifths chain is unbroken *iff* `total_bars`
   and the root array grow coherently together.
3. **Coalesce pass.** A new opt-in pass in `harmonic_planner._apply_harmony_passes` (flag set by
   the device-schedule only, so no other genre's grid moves) merges adjacent figuration protos
   sharing `(root_degree, local_key, function)` and no dominant-prep/secondary override into ONE
   multi-bar proto (start = first bar, end = last bar). That merged slot is > `MIN_SEVENTH_SPAN`,
   so the gate lets it draw a 7th and the peer voices it. Mirror the merge in the certify sense of
   `certify_harmony_spans._check_root_runs_coalesced` (the corpus coalesces root runs; the planner
   currently does NOT — `_bar_protos` emits one proto per figuration bar, never a run).

## Why it is tricky — the length cascade (READ THIS FIRST)

The piece length is decided **upfront**: `scope → total_bars`, and then EVERYTHING tiles into that
fixed number — the key journey (`allocate_key_bars` / `spine_key_journey`, arrivals by proportion),
the cadence placement (`arrival_bar = total_bars`), the far-point climax + liquidation
(`plan_and_sustain_climax`, proportioned against total_bars), and the device tiling
(`tiled_blocks(total_bars=…)`). Growing the sequences is not additive — it **reshapes every one of
those**, because they are all proportioned against total_bars.

And `plan_phrased_body` (`src/planner/phrase_plan.py:215`) is **device-agnostic** — it walks a
bar-by-bar root plan and never sees "sequence", so the dwell CANNOT be injected there; it must be
injected **upstream of / together with** the length decision, where the device blocks are known
(`device_schedule_model.py`, around the `blocks` / `plan_and_sustain_climax` / body_roots region,
~lines 208–281). Order matters: dwell → grow total_bars → plan key journey / cadences / climax on
the grown length → tile. Get the order wrong and `assert len(progression) == bars`
(`device_isa.realise_device`) or the phrase-tile assert in `plan_phrased_body` fires, or worse, the
tiling desynchronises silently.

**The design question to settle on paper before coding:** where does "this block dwells 2×" get
decided, and how does total_bars / the root array / the block starts all grow from that ONE
decision so nothing downstream is proportioned against a stale length? A clean answer probably
makes the harmonic plan **step-based** (one entry per harmonic step, each step carrying how many
bars it spans) rather than the current strictly bar-based array — but weigh that refactor against a
narrower device-schedule-local transform on `(blocks, body_roots)` that grows both together.

## Repro / current state

`compose --genre prelude --seed 42` on `s/prelude-audition-fixes` is **0 errors** but its body is
**triadic** — the gate strips every per-bar 7th, so the descending-fifths sequences (bars 20-22,
25-27, 45-47 in that render) sound as triad arpeggios, not a chain of sevenths. The color is
absent, correctly and honestly, until the sequences are given room.

## Acceptance

`compose --genre prelude --seed 42` stays 0-error, the sequence spans render **audible dwelling
seventh chords** (the 7th sounds, verified in the `.note` and by the operator's ear), the fifths
chain is unbroken into the following section, and no other genre's grid moves (the coalesce pass
and the span growth are device-schedule-opt-in). Judge the color by ear — it is the whole point.

## Resolution

Triaged **wontfix** on 2026-08-25 in the findings-drain pass: deferred ear/design work the operator chose not to pursue now.
