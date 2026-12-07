# Voice-Layout Unify — canonical `VoiceLayout` + one inner-fill core

> **SUPERSEDED at the N-voice parts core's K12 (`nvoice_parts.md` §10.6 items 154-158).**
> `src/common/voice_layout.py` is DELETED, with `Scoring.preferences` (the `dense` rank preferences it
> fed) and `FigurationSpec.lead_voice`. Every reader was converted to part reads first, identical on
> every shipped formation: the formation's `first_in_order()` / `foundation()` (the template close reads
> `CadenceSpec.octaves` in the planner's insertion order; the mix carrier and `melody_skeleton`, which was
> converted, not deleted, read the formation), or `scoring.assignments` in part order. No `VoiceLayout`
> API is left. `PairScope.names` KEEPS its rank WORDS (soprano / alto / tenor / bass) through
> `annotation.vocab.voice_full(voice, present)` over the present parts' ascending tuple. The notes below
> and the body are the record.

> **Anchors moved or deleted since (corrected 2026-09-15).** `src/common/voice_layout.py` was live at
> that date (deleted at K12, banner above).
> `SpanRoles`/`span_roles` moved with `figuration_span_frame.py` to `src/register/span_frame.py:35/54`
> (`54ef4c38`; retired at K5 of the parts core, below). The one fill loop is GONE: `src/figuration/inner_fill_core.py`, its test and
> `figuration_inner_fill.py` were deleted at T10 (`ea2e17f3`); its other adopter, `fortspinnung/fill.py`,
> went with D3 (`eef62753`); no inner-fill core exists in `src/`. Step 6's target was renamed, not deleted:
> `figuration_checker.py` is `src/emission/bass_rhythm.py` (`54ef4c38`), now a warning-only detector
> called from `realizer/realize_emit.py` that no longer derives the walk (`1 - figure_voice` is gone): its
> caller hands it the holder voice, the planned texture's principal. The vc3 held-inner config Step 6 would unblock is gone too:
> `FigurationSpec.held_inner` was deleted 2026-09-15 and `wtc_prelude.yaml` at `ca21c0b0`.
> **Step 14's parity line is RETIRED (2026-09-19).** `lead = layout.bass if gap_idx % 2 == 0 else
> layout.top` in `episode_planner_build.py` was a gap-index clock (L028); fingerprints W1
> (`d757106fb`) replaced it with the hand-off `episode_planner_material.lead_for_gap` — the episode
> is led by the outer voice that did NOT lead the entry before it. The layout seats are unchanged.
> (`lead_for_gap` itself went at K10, `607da47de`: the hand-off is `common/imitative_parts.episode_lead`.)
> **`driver_scoring.keyboard_scoring` is GONE (K1 of the parts core).** The keyboard SEAT is now data:
> the keyboard formation's parts (`data/formations/keyboard_*.yaml`, the foundation last, on the left
> hand), scored by `driver_scoring.scoring_from_formation` with the preferences of `voice_layout.dense`.
> Idx 0 = highest, idx n-1 = lowest is unchanged; the table below keeps the old name as its evidence.
> **LAYER 3 is GONE (K3 of the parts core).** `SpinFrame`, `VoiceLayout.spin_frame()` and their
> `_SPIN_TOP`/`_SPIN_BASS` constants had no caller once fortspinnung went with D3 (`eef62753`), and
> were deleted at the parts core's K3, address-or-delete (nvoice_parts.md S9.2 row A32). The LAYER 3
> text, step 1's `spin_frame` and step 19's option A below are the record.
> **LAYER 2 is GONE (K5 of the parts core).** `SpanRoles`, `span_roles` and `texture_roles` are retired
> (nvoice_parts.md S10.6 items 54-57). A spun span's ROLES are its planned texture
> (`common.domain_span_texture.SpanTexture`: `runner`, `principal`, and the side between them,
> `runner_above`, stamped by `planner.texture_plan` from `Formation.partner_side`), read through
> `register.span_frame.texture_of`; the steps before the texture plan read `FigurationSpec.lead_part`, and the
> owner-less figuration readers (the mix's carrier timeline, the chromatic probe) take the layout's `top`. `fig_is_upper` survives only as the
> spun families' `SecondVoiceRequest` bool, set from `runner_above`; the old `figure_is_bass` is split into
> the opening's `runner_is_foundation` and the weave's `figure_below`. LAYER 1 (the SEAT) is unchanged. The
> LAYER 2 text, steps 3-6 and the as-built notes below are the record.
> **The closes and the root pin read the FORMATION (K6 of the parts core).** The template close
> (`cadence_planner_octaves._octaves_for`, step 11) sounds its soprano on `Formation.first_in_order()` and its
> bass on `Formation.foundation()`; the root pin and the retrieved close's body floor read the foundation, not
> `layout.bass`; `voice_layout.body_compasses` is deleted, and the retrieved close maps its lines onto the parts
> in the close order of `common/close_order.py` (the foundation last). Step 12's `from_present(spec.octaves)`
> stays: its min and max ARE the first part and the foundation while the loader keeps the foundation last
> (nvoice_parts.md S10.6 items 61-65). Step 11 is the record.
> **The episode's pair is PLANNED (K10 of the parts core).** `VoiceLayout.other_outer` is deleted with its
> last reader. The episode's lead and follower are the imitative Form's part rules
> (`common/imitative_parts.py`: `episode_lead`, `companion`), planned once as `EpisodeSpec.lead_voice` /
> `follower_voice`; steps 13-16's readers (the render context's `is_above` / `bottom_voice` / `pair_other` --
> its `top_voice`, which no production code read, was deleted -- the octaves, the emit path) read that pair, `EpisodeSpec.pair_other` and the formation (`partner_side`,
> `foundation()`), not the layout (nvoice_parts.md S10.6 items 122, 127, 129). Identical while the loader
> keeps the foundation last. Steps 13-16 are the record.
> **The periodic gait reads the FORMATION (K11 of the parts core).** `gait.gait_parts` resolves the gait's two
> parts once per piece -- the melody `Formation.first_in_order()` (the periodic Form plans no owner), the bass
> `Formation.foundation()`, each seated at its target in `data/seat_targets/gait_2v.yaml` -- and `render_model_body`
> hands them to `render_gait`; the drone (`_drone_pitch`) reads the bass part through the same pure call, so step 9's `periodic.py` and step 10's `gait_span` read neither `spec.lead_voice`
> nor `layout.bass`. Step 10's `dev_span` had had no caller since D3 and was deleted; `melody_skeleton` keeps its
> `spec.lead_voice` and `layout.bass` reads until K12 deletes it with the dormant surface package (nvoice_parts.md S10.6 items 132-137). Steps 9-10
> are the record.

**Status (2026-08-01, historical; superseded at K12, banner above):** BUILT, byte-neutral. Steps 1-5 and 8-18 landed as designed;
`src/common/voice_layout.py` is the canonical REGISTER source, `SpanRoles` the ROLE
layer over it, and `src/figuration/inner_fill_core.py` the one fill loop. Acceptance
was a note-for-note compose sweep over every genre preset at two seeds in ONE
checkout: no note moved. **Steps 6, 7 and 19 did NOT land** — see "What did not land"
below; they are behavioural or moot, not forgotten.

Originally a design for sign-off (2026-07-11), parked (operator: "hold, file as todo").
Product of a 7-agent mapping/design pass over the whole codebase (finding #0156). The
smell: "which voice INDEX plays which ROLE" (figure/soprano/top, bass/bottom, inner/fill,
lead, follower) is re-derived **inconsistently** across figuration, periodic, episode,
cadence, fortspinnung and scoring — the *same* expression means different things, which is
why the 3-voice held-inner arpeggio hit a false bass-rhythm stall (finding #0156 repro).

## The smell (evidence)

| Module | "bass voice" derived as | truly means |
|---|---|---|
| `driver_scoring.keyboard_scoring` | `voice_count - 1` | register-bass (the SEAT truth: idx 0 = highest, idx n-1 = lowest) |
| `figuration_checker` (`bass_voice`) | `1 - figure_voice` | the **walk** (mislabelled) → the flagship stall |
| `figuration_span_frame._line_roles` (walk) | `1 - lead_voice` | register-bass |
| `periodic` / gait / melody-core | `1 - lead_voice` / `1 - mel_voice` | register-bass (safe only at vc2/lead-0) |
| `cadence_render_pipeline` | `min/max(spec.octaves)` | register outer pair |
| `episode_planner_build` (lead) | `(vc-1) if even else 0` | lead (may be the LOW voice) |
| `episode_planner_octaves` (follower) | `(vc-1) - lead_voice` | the non-lead outer voice |
| fortspinnung `fill` | `1` (bass), `(2,3)` (fills) | an **EMIT** convention (emit-idx ≠ register) |
| my arpeggio fill | `1` (fill), `2` (bass) | register-inner / register-bass |

Two `*_fill` functions (`vordersatz_fill`, `arpeggio_inner_fill`) also hand-roll the
identical seat-in-tenor / voice-lead / `find_pair_parallels`-veto / try-third-fifth-root.

## Canonical API — three orthogonal layers (conflating them IS the bug)

**LAYER 1 — REGISTER: `src/common/voice_layout.py`** (frozen, pure, no figuration import).
Index == register rank, honouring the scoring seat (idx 0 highest, idx n-1 lowest). It is
a **SEAT**, not the sounding truth — the OUTPUT (`staff_assign`, `stem_assign`) stays the
register authority by *actual median pitch* (`score_source._register_stable_inner`, the inner-voice
relabelling by pitch, was deleted at the parts core's K9a, nvoice_parts.md S10.6 item 91). The one
planned exception (prelude_voices.md §4.10, S1.0 C20): a texture preset's HOME staff is a plan
fact -- the register frame's home centre -- read by `output.staff_home_planned` and handed to
`staff_assign`, whose excursions stay by pitch. (The layout's rank seated a frameless texture genre,
RQ3, until S1.1a put prelude_arch on the register plan; a texture preset without a frame is refused.)
A median or planned centre exactly ON the split, and a voice that only rests, is no longer homed by
the layout's `preferences()`: since K9a the part's BODY seats it (`output.part_staff`: the body's
first part upper, every other part lower; S10.6 item 90).
- ctors: `dense(voice_count)` (present = range(n)); `from_present(indices)` (top=min,
  bass=max, inner=middle — used where the renderer holds no voice_count: cadence keys of
  `spec.octaves`, episode keys of `scoring.assignments`); `from_scoring(scoring)`.
- props: `top` (min present), `bass` (max present), `inner` (middle, ascending),
  `voice_count`, `preferences()` → `{top:"high", bass:"low", inner:"mid"}` (single-sources
  driver_scoring's pref dict), `other_outer(v)` → `top+bass-v` (asserts v ∈ {top,bass}) —
  this IS episode's `pair_other` AND the imitation follower-of-a-lead; it never collapses
  to bass.

**LAYER 2 — ROLE: `SpanRoles`** (in `figuration_span_frame.py` so it may read the
`FIGURATION_*_TARGET_MIDI`; built FROM a VoiceLayout). Replaces `_LineRoles`, **keeps the
field names** `fig_voice/walk_voice/fig_is_upper/fig_target/walk_target` so the untouched
families (chromatic/scalar/bariolage/chordal/walk) need no change. *(Since the parts core's K4 `SpanRoles`
is `fig_voice/walk_voice/fig_is_upper` only: the targets and the `FIGURATION_*_TARGET_MIDI` read left it,
and a part's seat target is the Form's data, `register.span_frame.seat_target` -- nvoice_parts.md §3.3.)*
`for_figuration(spec, layout)`:
- `soprano` (since K3: a `lead_part` on the layout's top seat, or none): fig=`top`, walk=`bass`,
  fig_is_upper=True. **If `spec.held_inner`** the held
  fill occupies `inner[0]` and the walk STAYS `bass` — so at vc3 fig=0/fill=1/walk=2, and
  the current `replace(roles, walk_voice=_BASS_VOICE)` hack in `figuration_arpeggio.py`
  **dissolves** (the frame over vc3 already returns walk=bass=2).
- `bass` (bass-leads; since K3: a `lead_part` on the bass seat): fig=`bass`, walk=`top`, targets
  swapped (until K4, above). Invariant: role is keyed to `lead_part` (the span's owner part, a part index; `lead_role`
  until the parts core's K3, nvoice_parts.md S4.1), **never** hardwired to register; a part on an
  inner seat names no rank and is refused.

**LAYER 3 — EMIT: `VoiceLayout.spin_frame()`** (fortspinnung only). The tower emits a
2-voice spin (emit 0=soprano, emit 1=bass) then appends fills at emit (2,3) that sit in
register *between* top and bass — emit-index ≠ register, and the piece renders only because
the output re-registers by pitch. `spin_frame()` names this (top=0, bass=1, fill_slots=…)
so fortspinnung is expressible without pretending emit-1 is register-bass. `keyboard_scoring`
(since K1 the keyboard formation, `scoring_from_formation`) stays a SEAT (idx n-1 seated 'low'); the layout must NOT globally assert "idx n-1 = musical
bass" (at fortspinnung vc4 the sounding bass is emit-1 while idx 3 is a tenor fill).

## One inner-fill core — `src/figuration/inner_fill_core.py`

`realise_inner_fill(*, units, fill_voices, degrees_for, pc_of, seat, veto_against)` — the
shared skeleton (unit × fill-voice loop; try degrees; seat pc in tenor; veto each candidate
with `find_pair_parallels` across rests; `used` unison-guard; omit on veto). The three real
differences are injected strategies, not the core:
- **seat**: arpeggio = windowed prev-tracking (`_seat_between` over `[max(walk)+1, min(fig)-1]`,
  empty-bar skip by pre-filtering units); vordersatz = fixed-anchor `_seat_near` (ignores prev).
- **degrees_for**: arpeggio = const (third,fifth,root); vordersatz = `_fill_degrees` per
  (voice, ordinal) from `_FILL_LEVELS`.
- **fill_voices + veto set**: arpeggio = `[inner[0]]`, veto vs [fig, walk]; vordersatz =
  `(2,3)`, veto vs [fixed0, fixed1] + sibling emitted.

Key: `find_pair_parallels`'s `va/vb` are only fault **labels** (detection is pitch/onset;
callers consume only truthiness), so a shared core calling the 2-arg form is byte-identical
for both. `fill_voices` are caller-supplied INDICES → the fill-core is orthogonal to the
layout (arpeggio passes `layout.inner[0]`; fortspinnung passes its emit slots (2,3)). So the
fill unification lands **independently of and before** any fortspinnung re-index, byte-identical.

## Migration plan (19 steps; byte-identical unless noted)

1. **NEW** `common/voice_layout.py` (LAYER 1 + `spin_frame`). *test:* new `voice_layout_test.py`.
2. **NEW** `figuration/inner_fill_core.py`. *test:* new `inner_fill_core_test.py`.
3. `figuration_span_frame.py`: `_LineRoles`→`SpanRoles` over VoiceLayout (thread voice_count;
   honour held_inner). Keep field names. **Coupled with 4-6.**
4. `figuration_arpeggio.py`: build layout+roles; **drop** the `replace(roles, walk_voice=_BASS_VOICE)` override; pass indices + voice_count to the fill + the bass-rhythm guard.
5. `figuration_inner_fill.py`: delete hardcoded `INNER_FILL_VOICE=1/_BASS_VOICE=2`; take indices as params; delegate to `inner_fill_core`.
6. **`figuration_checker.py` — THE BUG FIX (not byte-identical).** Thread voice_count; compute the walk via `SpanRoles…walk_voice` not `1-figure_voice`. At vc3 held_inner the guard inspects voice 2 (varied bass) not voice 1 (held fill). Flips wtc_prelude from stall-crash → render. **Ship falsifiable fixtures BOTH ways** (uniform fill + varied bass PASSES; genuinely uniform bass still REJECTED).
7. `data/genres/wtc_prelude.yaml`: fix the doc comment (figure 0 / inner 1 / bass 2). Comment only.
8. `fortspinnung/fill.py`: adopt `inner_fill_core` (keep FILL_VOICES=(2,3) as injected emit slots). *test:* fortspinnung vordersatz/seat-veto tests.
9. `periodic.py`: read lead once (`layout.lead`); bass = `layout.bass`; drop `1-lead_voice` (144/397).
10. BATCH gait/melody-core (`gait_span:236`, `dev_span:218`, `melody_core:57`, `melody_skeleton:116`): `1-mel_voice`→`layout.bass`.
11. `cadence_planner_octaves.py`: `layout.top/bass` for soprano/bass.
12. `cadence_render_pipeline.py`: `VoiceLayout.from_present(spec.octaves keys)` (works with scoring=None).
13. `episode_renderer.py`: build ctx top/bottom from layout; `pair_other`→`layout.other_outer`.
14. `episode_planner_build.py`: `lead = layout.bass if even else layout.top` (do NOT collapse lead→top). [2026-09-22: retired by W1 `d757106fb` — `lead_for_gap`, see the header box.]
15. `episode_planner_octaves.py`: `follower = layout.other_outer(lead)` (fixes latent vc≥3 divergence).
16. `render_finalise.py`: `follower = layout.other_outer(leader)` via `from_present(opening_octave keys)`.
17. BATCH episode top-hardcodes (`render_free_tail_voices:342/402`, `render_repetition_solve:141/152/207`, `render_repetition_lines:292/344`): `== 0`→`== layout.top`.
18. `driver_scoring.py`: single-source `preferences()` via `VoiceLayout.dense(vc).preferences()`. Keep `bass_voice=voice_count-1` as the SEAT.
19. **OPTIONAL, AUDITION-GATED, LAST** `fortspinnung/tower.py` (+ bass/engines/ornament/prelude/period_cadence/dialogue/answer/fill) — option B re-index to register-canonical (bass emit1→n-1; fills→inner) AND move `harpsichord4.yaml`'s −3 dB LH seat idx1→3 in lockstep. Engraving byte-identical (output re-derives by pitch); audio byte-identical only if the mix seat moves in lockstep. **Ear-gate.** Default = keep the LAYER-3 SpinFrame (option A) and only fix the doc/mix comment.

## Reconciliations (the tricky cases)

- **Flagship stall** (`figuration_checker:41`): renderer and checker seated the bass by two
  divergent formulas; both must consume ONE `SpanRoles`. A naive `bass=voice_count-1` would
  ALSO break bass-leads vc2 (walk sits high at idx 0) — the fix must be **role-keyed**, not
  register-hardwired.
- **Bass-leads**: separate REGISTER (`top/bass/inner` = index arithmetic) from ROLE. "The
  non-lead outer voice" is always `other_outer(lead)`, never `bass`. "The register bass"
  (drone, dominant pedal) is always `bass`, whoever leads.
- **Periodic/gait `1-lead_voice`**: means register-bass but computed as the non-lead complement
  — register-WRONG if a span ever led from the bass. Read `layout.lead` once; take `layout.bass`
  directly.
- **Cadence `min/max(octaves)`**: genuinely register, no lead concept; route through
  `from_present(spec.octaves)` (works with scoring=None).
- **Fortspinnung EMIT vs SEAT** (smoking gun: `harpsichord4.yaml` declares vc4 → scorer seats
  idx3='low' (a tenor fill) and idx1='mid' (the real bass); the mix hand-authors LH −3 dB onto
  idx1, agreeing with the tower, disagreeing with the scorer; renders only because output
  re-registers by pitch). Option A (default, byte-safe): explicit LAYER-3 SpinFrame, fix only
  the doc/mix comment. Option B (audition-gated): re-index + move the mix seat in lockstep.
- **Fortspinnung polyphonic emit-1**: `render_bass`/cadence stack 2-3 simultaneous tones on
  one emit index (incl. the 846 dyad); the ta-da-DAAH final writes only emit 0/1 in a vc4
  piece. A monophonic layout can't represent a chord-on-one-index — leave to the output's
  pitch-split, do NOT force onto `layout.bass`.

## As-built deviations from the plan

- **Step 3 needed no `held_inner` branch.** `span_roles` seats the walk on `layout.bass`
  unconditionally, so at vc3 the walk is already voice 2 and the inner seat is free; the
  arpeggio simply asks `layout.inner[0]` for its fill (asserting a free inner seat
  exists). The `replace(roles, walk_voice=_BASS_VOICE)` hack dissolved as designed, and
  `figuration_inner_fill`'s hardcoded `INNER_FILL_VOICE = 1` / `_BASS_VOICE = 2` are gone
  — the three indices are parameters now.
- **`_LineRoles` -> `SpanRoles` and `_line_roles` -> `span_roles` are public**, and the
  15 span renderers pass `layout=voice_layout.from_scoring(scoring=scoring)`. Where the
  layout is read once the call is inlined rather than bound to a throwaway local (M008).
- **`_EpisodeContext` carries the layout itself**, with `top_voice`/`bottom_voice` as
  properties and `pair_other` delegating to `other_outer`, so the eight reader sites are
  untouched and the episode's `== 0` top-voice tests became `== ctx.top_voice`.
- **`other_outer` asserts an outer-pair argument.** That is what makes it a real
  unification rather than a renamed subtraction — and it is why `entry_planner_build`
  stays out (below).

## What did not land, and why

- **Step 6 (the `figuration_checker` walk fix) — DELIBERATELY OUT OF SCOPE.** It is the
  one non-byte-identical change in the plan, and the config it unblocks (the vc3
  held-inner `wtc_prelude`) is not a composition target under the standing 2-voice rule
  (2026-07-17). `figuration_checker.py` therefore still derives the walk as
  `1 - figure_voice`; at the shipping vc2 that agrees with `SpanRoles.walk_voice`, and at
  vc3 held-inner it still stalls. The canonical source it needs now exists, so the fix is
  a two-line change plus its both-ways fixtures whenever the operator wants vc3.
- **Step 7 (the `wtc_prelude.yaml` doc comment) — MOOT.** The preset now declares
  `voice_count: 2` and its comment says "2 voices (figure + bass)", which is accurate.
  There is no 3-voice comment left to fix.
- **Step 19 (the fortspinnung re-index) — DELIBERATELY OUT OF SCOPE**, as the design
  already marks it: optional, audition-gated, and only byte-safe in audio if
  `harpsichord4.yaml`'s LH mix seat moves in lockstep. Option A shipped instead: the EMIT
  convention is now NAMED (`VoiceLayout.spin_frame()` / `SpinFrame`), and
  `fortspinnung/fill.py` derives `FILL_VOICES` from it rather than hardcoding `(2, 3)`.
- **`entry_planner_build.py` — NOT migrated, on purpose.** Its `_opposite` looks like
  `other_outer`, but its lead may be an INTERIOR voice (a development entry can lead from
  the middle) and it falls back to the top voice in that case. `other_outer` asserts an
  outer-pair lead by design, so routing this site through it would turn a supported case
  into a crash. The duplication there is apparent, not real.
- **`surface/surface_continuo.py`'s own `_BASS_VOICE = 2`** is a 3-voice continuo surface-algebra
  constant (corrected 2026-09-15: was "4-voice"; `surface_continuo.py:1`) outside this finding's scope
  list; untouched.

## Risks

- Rests on `voice_count = len(scoring.assignments)` being available at each call site, and on
  `lead_voice` pinned to 0 EXCEPT at genuine bass-leads sites. Do NOT bake lead=0.
- Step 6 is the one non-byte-identical figuration change and the only unblock for the 3-voice
  held-inner; MUST ship falsifiable fixtures both ways.
- Steps 3-6 are a coupled bundle; render stays byte-identical only because dropping the walk
  override (4) and the frame returning walk=bass (3) net the same seat. Landed out of order it
  still renders but the checker keeps stalling until 6.
- Do NOT route the OUTPUT register oracle (`staff_assign`, `stem_assign`; `_register_stable_inner`
  was deleted at the parts core's K9a) through an index layout — they are median-pitch authorities;
  the layout is a SEAT.
  (A texture preset's planned HOME staff is the one exception, a plan fact handed in: see LAYER 1.)
- Episode `== 0` / `(vc-1)-lead` byte-identical at vc2 but diverge at vc≥3; routing through the
  layout FIXES latent vc3 bugs but changes untested paths — validate by layout fixtures + vc2 tests.
