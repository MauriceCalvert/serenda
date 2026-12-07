# Spec: weave realizer wiring — the woven N-voice sinfonia pipeline

**Status: W0–W2 BUILT and live; W3 not recorded as landed** (corrected 2026-09-15; this read "DESIGN — spec for review, nothing built"). W0 and the dormant splice landed @e3d004f9. W1 was built as `src/weave/weaver.py`, not the proposed `weave_schedule.py`, and landed armed @44d7c264. The §4.3 cadence row is superseded by the shared close (`unified_close.md`; `src/driver.py:126-138`, `_render_body_stages` stamping only the final past the body). **Scope as built (2026-12):** the switch is `composition_model.woven.is_woven` (an imitative piece whose drawn pair carries a three-line complex, `pair.line_count == WEAVE_LINE_COUNT`, with `WEAVE_SCHEDULER_READY` armed), read at `src/driver.py:124`; it keys on the pair, not on a genre flag, so the woven genres are sinfonia, trio, trio_sonata and fugue (`data/genres/fugue.yaml`, "the four woven genres"). §1, §3.1, §4.4's per-genre switch and §5's "sinfonia only" are the original W-stage design and read as history. Still in the tree from W3's list: the `_UNBOUNDED` full-MIDI-range placeholders (`weave_entry.py`; built from `FULL_MIDI_RANGE` since #0373, still unfed) and the 71/50 `stack_seat` centres, which no weave module reads since `place_stack` (`weave_place.py:150`, test-only caller) was deleted at the parts core's W (2026-09-30, `nvoice_parts.md` S10.6 item 143: its one calibration check re-pointed to `theory.stack_seat.seat_triple`, the certifier's own geometry, which stays with the frozen DCP library). Wires the LANDED weave realizer
(`src/weave/*`, master `c6c9ebaa`; reproduces the prototype Example A/B/C note-for-note and
gates E010-clean) into the real sinfonia compose pipeline, so `compose --genre sinfonia`
produces a **woven** surface instead of the raw block complex it plays today.

Companion to the design docs `docs/Tier3_Design/weave_solution_from_fable.md`,
`nvoice_weave_realizer.md`, `nvoice_weave_grammar.md`. Grounded in the coupling analysis of
2026-08-30 (workflow verdict): the weave is a **register-plan CONSUMER** — it decides TIME
(cell distribution, role rotation, dwell, breaths) on abstract voice indices and imports
neither `arc_planner` nor `RegisterFrame`; its only register input is the per-part dicts on
`WeaveComplex` (compass, bands, centres, apex). (Since the parts core's W, 2026-09-30,
`nvoice_parts.md` S10.6 items 141-142: the voice indices are PART indices, and which part sounds above
which is a further input, `WeaveComplex.parts`, the formation's vertical order with its first part and
foundation, never read from an index save the declared HOME ORDER (`nvoice_parts.md` S10.6 item 142;
T1 converts it): part i holds line i, S over CS1 over CS2 top to bottom, the orientation the level,
repair and displacement tables certify, identical to `parts.order` while that is part order. The
register input read "three per-voice dicts ... consumed by `seat_octave_for`" until W's §2
correction.) Every claim below carries a `file:line`.

---

## 0 · Why this, and what it is NOT

- **Why.** The sinfonia composes but plays the raw triple-invertible complex as three
  continuous co-equal parallel lines — a BLOCK — which the operator's ear rejected. Bach WEAVES
  (rest ~10%/voice, lead switches ~50%/bar, ≤2 voices attacking 80% of beats). The weave is the
  landed realizer that turns the aligned complex into that woven texture.
- **This is WIRING, not new material.** dep-a (the 183-triple cs2 library) landed (`290e4fef`);
  the weave engine landed (`c6c9ebaa`); `consort_admits` (the wind-playable subject filter)
  landed (`068f3e2d`). The material, the register-by-instrument, and the weave engine all
  exist. What is missing is the glue that drives the weave from the sinfonia's real formal plan.
- **NOT register authority.** Register separation for the sinfonia comes from the stepped-wind-
  trio instrument compasses (`data/consorts/wind_trio.yaml`), NOT from `register_authority`.
  The register seam here is built forward-compatible (§4.1) so a future `RegisterFrame` plugs in
  by editing one accessor, but that campaign is out of scope.
- **NOT a leap CLAMP.** Playability is enforced by the weave's own `weave_gate`
  (compass + counterpoint hard) and REFUSED on fault (L030), never clamped or post-hoc corrected
  (CLAUDE.md "any function that 'fixes' things is illegal"). "Avoid, else refuse" — never
  fallback.

---

## 1 · The current path this replaces (for the sinfonia only)

`compose` realised the sinfonia body (then at `driver.py:266-288`; as built, the block branch of
`driver._render_body_stages`, `src/driver.py:139-145`):

- `model.render_body(...)` (now `stamp_notes(plan, brief, pair, scoring, model, bar_length, tracer)`)
  -- the imitative model stamps exposition + development entries (the block texture).
- `_render_cadences`, then `_render_episodes` -- the shared cadences and the adaptive episodes.

For a woven piece these are replaced by the weave realizer (§4.4). **Invention (2-voice)
and every non-woven piece keep this path byte-for-byte**; as built the switch is `is_woven` on the
pair (see the status line), not a per-genre flag.

---

## 2 · The weave engine (the consumer, already built)

- `WeaveComplex` (`src/weave/weave_complex.py:34`) bundles the certified lines with a register
  plan: `compass: dict[int,(int,int)]` (hard MIDI band the gate reads), `bands` (soft seating
  window), `centres: dict[int,int]` (per-voice seating median), and since the parts core's W
  (2026-09-30, `nvoice_parts.md` S10.6 item 141) a REQUIRED `parts: WeaveParts` (`weave_parts.py`:
  the parts top to bottom, the first part, the foundation). A voice key is a PART index; a register
  position is that index, placed by `parts.order` (part order until T1), so position 0 is the top on
  every shipped formation (was: "Register position 0 = top").
- `from_pair(*, pair: GeneratedSubjectPair, compass, bands, centres, parts) -> WeaveComplex`
  (`weave_complex.py:223`) — the production adapter. Uses `triple_lines(pair)`. **Has no
  caller yet** — this spec is its first caller. (Corrected 2026-09-15: called since W0 by `weave_register.py`, now at `:85`.
  `parts` added at the parts core's W, 2026-09-30: `complex_from_scoring` passes `weave_parts(scoring)`.)
- Building blocks the itinerary calls (all consume `cx.bands[voice]`/`cx.centres[voice]`):
  `entry_notes(cx, order, level, onset, prov, breaths)`, `episode_notes(cx, model, weave_voices,
  dwell_voice, onset, copies, prov)`, `stretto_notes(...)` (`weave_entry.py:37`, `weave_march.py:117`, `weave_stretto.py:58`; `cadence_notes` was deleted when the unified close landed,
  `3fc25b3f8`: the close is appended by the shared close engine, `unified_close.md`), plus `_voice_line` (`weave_plan.py:26-35`).
- `seat_octave_for(line, key, level, band, centre)` (`weave_place.py:79-93`) — the register
  CONSUMPTION seam: a pure octave-snap into `band` nearest `centre`. (Corrected at the parts core's W,
  2026-09-30: it is NOT the only reader of the register plan. `weave_place.seat_to_apex` seats
  entries and the exposition inside the hard `compass` under the plan's apex, `can_seat` /
  `seatable` screen against `compass` or `band`, the dwell lane reads `band` and `apex`, and the gate
  reads `compass`.)
- `gate_faults(notes, metre, compass)` (`weave_gate.py`, via `weave_plan.compose_and_gate:91-96`)
  — the hard-fault gate (counterpoint + compass). Asserts clean today; §4.4
  turns the assert into a refuse. It reads `PAIR_GATE_HARD_KINDS` only, so a piece-level WARNING
  never refuses a woven surface — among them W4's `beat_octaves` (2026-09-23, octaves on
  consecutive beats with a voice moving), which `check_piece` reports on the woven sinfonia and
  which is W8's to price inside the weave, not this gate's to refuse.
- `compose_example_a(cx)` (`weave_plan.py:58-88`) — a **hand-written Example-A itinerary**
  (fixed bars/levels). §4.3 replaces it with a plan-driven itinerary.
- Voice-count-general: `example_b` is 4-voice (`weave_complex.py:179`) — the texture machinery
  is on abstract voice indices, so this wiring is voice-count-general except where it asserts three
  parts (below; §6 4-voice note). (Since the parts
  core's W, 2026-09-30: part indices placed by `WeaveComplex.parts`; the stretto's one dwell and the
  mined tessitura roles assert three parts, as the episode march already did, `nvoice_parts.md` S10.6
  item 142.)

---

## 3 · Scope

### 3.1 In scope
The four seams (§4.1–§4.4) and the four stages (§5). The sinfonia genre only; the wind-trio
consort (`wind_trio`) as the register source.

### 3.2 Out of scope, deliberately (each named per D014)
1. `register_authority` / the `RegisterFrame` for imitative genres (§6.8) — the register seam is
   built forward-compatible (§4.1) but the frame is not wired.
2. `voice→hand` assignment — keyboard-N-voice-only, register-coupled, rides ON TOP of the weave,
   never inside it. Vanishes for the wind trio (one voice per instrument).
3. avoid-by-SEARCH — W3 (§5). W0–W2 REFUSE on gate fault; the search that tries alternative
   distributions before refusing is a later stage.
4. 4-voice — the machinery is voice-count-general (§6) but 4-voice needs its own weave grammar
   and a 4-instrument consort; not built here.

---

## 4 · The four seams

### 4.1 The register adapter — `scoring -> per-voice (compass, band, centre)`, per-bar accessor

A new module (proposed `src/weave/weave_register.py`) that turns the resolved `Scoring` into the
three dicts `WeaveComplex` needs, wrapped as a **per-bar accessor** so the seam is
forward-compatible with a per-bar `RegisterFrame` window (register_authority.md §4.4 render
contract) without a rewrite:

```
def window(*, scoring: Scoring, voice: int, bar: int) -> tuple[Band, Band, int]:
    """(compass, band, centre) for a voice at a bar. Constant-per-bar today (the wind trio's
    register is a fixed instrument compass); a RegisterFrame later varies it by bar."""
```

(As built, `src/weave/weave_register.py:25`: `window(*, scoring, voice, bar, homes: PartHomes | None)`
-- the drawn part homes, his R16, also feed the centre.)

- `compass[voice]` = the voice's instrument sounding range (`scoring.assignments[voice]`
  `.sounding_low/.sounding_high`).
- `band[voice]` = the instrument planning band (`planning_low()/planning_high()`), the soft seat.
- `centre[voice]` = the instrument tessitura median (planning-band midpoint, or the `tessitura`
  target when declared).
- For W0–W2 the three top-level dicts `from_pair` takes are the bar-0 snapshot of `window`;
  §4.4 threads the accessor so a per-bar frame is a drop-in.
- **Never** the full MIDI range — the `_UNBOUNDED` placeholder (`weave_entry.py`, built from
  `common.constants.FULL_MIDI_RANGE` since #0373) is replaced by a real fed compass (W3 loose end).

### 4.2 `from_pair` wiring

Build the `WeaveComplex` from the sinfonia's `GeneratedSubjectPair` (already carries cs2, design
S8) plus the §4.1 dicts. `from_pair` exists (`weave_complex.py:223`) — this seam is a call, not
new weave code.

### 4.3 The schedule adapter — `formal_plan -> weave itinerary`  ← the hard seam

A new module (proposed `src/weave/weave_schedule.py`) that replaces the hand-written
`compose_example_a` with a plan-driven itinerary. Reads `formal_planner`'s plan and emits the
building-block calls:

| formal_plan element | weave call |
|---|---|
| exposition + development ENTRY (bar, voice, key-area) | `entry_notes` / `_voice_line` at that bar/voice, `level` = the entry's transposition in scale degrees (from the key journey) |
| EPISODE (bar span, sequence direction) | `episode_notes(model=_model(cx, copies, direction), weave_voices, dwell_voice, ...)` |
| STRETTO span | `stretto_notes(delta, lead_voice, follow_voice, dwell_voice, level, ...)` |
| final CADENCE (bar) | `cadence_notes(cx, onset, level=0)` (superseded: deleted at `3fc25b3f8`; the shared close engine appends the close) |

- `level` is the KEY-JOURNEY transposition expressed as a scale-degree offset (the weave's
  `level` param), NOT a MIDI octave (octave is `seat_octave_for`'s job).
- The itinerary is DETERMINISTIC per plan (no RNG through the surface, L025/humanisation
  exception aside).
- The result is `surface_sorted(out)` then gated (§4.4). (Since the parts core's WS, 2026-09-30,
  `nvoice_parts.md` S10.6 items 150-151: `weaver_search.weave_itinerary` and `weaver.weave` return a
  `WovenBody` (`weave/weave_deployed.py`), the sorted surface plus a `DeployedStretto(bar, lead,
  follower, delay)` for every planned stretto the search DEPLOYED, in bar order, or `None` on the
  honest refuse; a planned stretto the search substituted by a statement is not among them.)

### 4.4 The driver splice + gate/refuse + output adapter

- **Per-genre switch** at `driver.py:266`: when the genre is weave-realised (a genre flag, e.g.
  `realizer: weave`, or `form == imitative and voice_count >= 3`), route to the weave realizer
  instead of `model.render_body` + `_render_cadences` + `_render_episodes`. (As built: the switch is
  `composition_model.woven.is_woven(brief, pair)` at `src/driver.py:124` -- imitative and a
  three-line pair -- and the woven branch runs only the shared cadence stage, for the final.)
- **Gate → refuse.** After `weave_schedule` composes the surface, run `gate_faults`; on any hard
  fault, **raise** (reject the piece, L030 — like the seed-42 developability rejection), never
  clamp. This IS #0345's leap-avoidance for the weave path.
- **Output adapter.** Map the weave's `Placed` to the driver's `Note` (`weave_note.to_notes`
  already yields the note surface) into `all_notes`, so cadence finalisation, engraving,
  humanisation and render consume it unchanged. (Since the parts core's WS, 2026-09-30,
  `nvoice_parts.md` S10.6 items 150-151, as built now: `weave_realise.realise_notes` returns
  `(notes, strettos, record)`, the `WovenRecord` beside the notes and the deployed strettos, and
  refuses by raising; `driver_weave.weave_body` hands them to `driver_weave._traced`, which extends
  `all_notes` with the notes, traces one `L2w Stretto` line per deployed stretto (and each
  `L2w Variation` line) and returns `(strettos, record)`, and
  `driver._render_body_stages` writes them onto the plan with `driver_weave.sounded_strettos`, the
  planned stretto entry at each bar gaining `EntrySpec.sounding_parts = (lead, follower)`, which
  only the mix reads. The notes are unchanged.)

---

## 5 · Stages (land dark, then flip the reader — §-governance mirrors register_authority_specs §2)

| Stage | Builds | Exit gate |
|---|---|---|
| **W0** | §4.1 register adapter (per-bar accessor) + §4.2 `from_pair` wiring | targeted tests (trio dicts == instrument compasses; complex builds) + lawcheck; dark (no driver change) |
| **W1** | §4.3 schedule adapter (`formal_plan -> itinerary`) | the woven surface is `gate_faults`-CLEAN for the plans of seeds 1/3/7/1000; still off the driver |
| **W2** | §4.4 driver splice + gate/refuse + output adapter (per-genre, sinfonia only) | `compose --genre sinfonia` woven; **E010** (compass + counterpoint faults → 0 via the gate); invention byte-identical; then **Bob → Chaz → ear** (make-or-break, `nvoice_perceptual_target.md` §1/§2) |
| **W3** | avoid-by-SEARCH (weave tries alternative distributions/seatings before refusing); feed a real compass for the `_UNBOUNDED` full-MIDI-range placeholder; retire dead `place_stack` (deleted at the parts core's W, 2026-09-30, `nvoice_parts.md` S10.6 item 143), reconcile `stack_seat` 71/50 centres | fewer refusals across a seed sweep; error-clean audition |

**The one real risk (W1 vocabulary coverage).** The weave building blocks (`entry_notes`/
`episode_notes` + the `Model` sequence vocabulary) were written for Example A. Real sinfonia
plans have episode shapes / key seams / entry patterns the weave may not yet express, so W1 may
need to EXTEND the weave's episode/entry vocabulary. Scope W1 to "cover the plans seeds 1/3/7/
1000 actually produce"; anything beyond surfaces as its own finding rather than chasing
generality up front.

---

## 6 · 4-voice (forward note, not built)

The texture machinery is voice-count-general (`example_b` is 4-voice, `weave_complex.py:120`), and
a 4-voice fugue needs NO fourth certified line — the triple complex + rotation/presence covers it
(there are only ~3 thematic strands sounding at once; the extra voice weaves cells when on and
rests when off). What 4-voice additionally needs beyond this wiring: a 4-voice weave grammar
(re-mined from 4-voice fugues) and a 4-instrument consort (register from compasses, like the
trio). Keep every seam here voice-count-general so 4-voice rides on top, not a rewrite.

---

## 7 · Invariants (binding)

- **Avoid, not clamp; refuse, not fallback.** Gate faults REJECT the piece (L030); no post-hoc
  corrector (CLAUDE.md, register_authority.md "no repairs").
- **Weave stays a register CONSUMER.** `src/weave/*` imports neither `arc_planner` nor
  `RegisterFrame`; it reads the register only from `WeaveComplex` (compass, bands, centres, apex:
  `seat_octave_for`, `seat_to_apex`, `can_seat`/`seatable`, `dwell_lane` and the gate, §2), and which
  part sounds above which only from `WeaveComplex.parts` (the formation's vertical order, resolved
  once by `weave_parts`), never from a voice index save the declared home order (`nvoice_parts.md`
  S10.6 item 142; T1 converts it). (Since the parts core's W, 2026-09-30, `nvoice_parts.md` S10.6
  items 141-142; the invariant read "register is read only through `seat_octave_for`'s
  `band`/`centre`", which W's own §2 correction refutes.)
- **Determinism.** No RNG through the engraved surface (the humanisation pass is the one
  sanctioned exception, ruling 2026-06-22).
- **Byte-identity.** Invention and every non-woven piece keep the current realizer; the switch
  is `is_woven` (imitative Form, three-line pair).
- **Doc drift is a defect.** Any behaviour change updates every doc stating the old behaviour in
  the same commit.
