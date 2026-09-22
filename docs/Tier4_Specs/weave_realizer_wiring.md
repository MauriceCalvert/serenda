# Spec: weave realizer wiring — the woven N-voice sinfonia pipeline

**Status: W0–W2 BUILT and live; W3 not recorded as landed** (corrected 2026-09-15; this read "DESIGN — spec for review, nothing built"). W0 and the dormant splice landed @e3d004f9. W1 was built as `src/weave/weaver.py`, not the proposed `weave_schedule.py`, and landed armed @44d7c264. The §4.3 cadence row is superseded by the shared close (`unified_close.md`; `src/driver.py:143-148`). Still in the tree from W3's list: the `_UNBOUNDED` full-MIDI-range placeholders (`weave_entry.py`; built from `FULL_MIDI_RANGE` since #0373, still unfed), `place_stack` (`weave_place.py:150`, test-only caller) and the 71/50 `stack_seat` centres. Wires the LANDED weave realizer
(`src/weave/*`, master `c6c9ebaa`; reproduces the prototype Example A/B/C note-for-note and
gates E010-clean) into the real sinfonia compose pipeline, so `compose --genre sinfonia`
produces a **woven** surface instead of the raw block complex it plays today.

Companion to the design docs `docs/Tier3_Design/weave_solution_from_fable.md`,
`nvoice_weave_realizer.md`, `nvoice_weave_grammar.md`. Grounded in the coupling analysis of
2026-08-30 (workflow verdict): the weave is a **register-plan CONSUMER** — it decides TIME
(cell distribution, role rotation, dwell, breaths) on abstract voice indices and imports
neither `arc_planner` nor `RegisterFrame`; its only register input is three per-voice dicts on
`WeaveComplex` (`compass`/`bands`/`centres`) consumed by `seat_octave_for`. Every claim below
carries a `file:line`.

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
  trio instrument compasses (`data/consorts/sinfonia_trio.yaml`), NOT from `register_authority`.
  The register seam here is built forward-compatible (§4.1) so a future `RegisterFrame` plugs in
  by editing one accessor, but that campaign is out of scope.
- **NOT a leap CLAMP.** Playability is enforced by the weave's own `weave_gate`
  (compass + counterpoint hard) and REFUSED on fault (L030), never clamped or post-hoc corrected
  (CLAUDE.md "any function that 'fixes' things is illegal"). "Avoid, else refuse" — never
  fallback.

---

## 1 · The current path this replaces (for the sinfonia only)

`compose` realises the sinfonia body at `driver.py:266-288`:

- `model.render_body(brief, plan, pair, scoring, bar_length, tracer)` (`driver.py:266`) — the
  imitative model stamps exposition + development entries (the block texture).
- `_render_cadences` (`driver.py:271`), then `_render_episodes` (`driver.py:285`) — the shared
  cadences and the adaptive episodes.

For the sinfonia these three are replaced by the weave realizer (§4.4). **Invention (2-voice)
and every non-woven genre keep this path byte-for-byte** — the switch is per-genre (§4.4).

---

## 2 · The weave engine (the consumer, already built)

- `WeaveComplex` (`src/weave/weave_complex.py:22-40`) bundles the certified lines with a register
  plan: `compass: dict[int,(int,int)]` (hard MIDI band the gate reads), `bands` (soft seating
  window), `centres: dict[int,int]` (per-voice seating median). Register position 0 = top.
- `from_pair(*, pair: GeneratedSubjectPair, compass, bands, centres) -> WeaveComplex`
  (`weave_complex.py:109-119`) — the production adapter. Uses `triple_lines(pair)`. **Has no
  caller yet** — this spec is its first caller. (Corrected 2026-09-15: called since W0 by `weave_register.py:60`.)
- Building blocks the itinerary calls (all consume `cx.bands[voice]`/`cx.centres[voice]`):
  `entry_notes(cx, order, level, onset, prov, breaths)`, `episode_notes(cx, model, weave_voices,
  dwell_voice, onset, copies, prov)`, `stretto_notes(...)`, `cadence_notes(cx, onset, level)`
  (`weave_plan.py:58-79`), plus `_voice_line` (`weave_plan.py:25-34`).
- `seat_octave_for(line, key, level, band, centre)` (`weave_place.py:69-83`) — the register
  CONSUMPTION seam: a pure octave-snap into `band` nearest `centre`. **This is the only place
  the register plan is read.**
- `gate_faults(notes, metre, compass)` (`weave_gate.py`, via `weave_plan.compose_and_gate:83-88`)
  — the hard-fault gate (counterpoint + compass). Asserts clean today; §4.4
  turns the assert into a refuse. It reads `PAIR_GATE_HARD_KINDS` only, so a piece-level WARNING
  never refuses a woven surface — among them W4's `beat_octaves` (2026-09-23, octaves on
  consecutive beats with a voice moving), which `check_piece` reports on the woven sinfonia and
  which is W8's to price inside the weave, not this gate's to refuse.
- `compose_example_a(cx)` (`weave_plan.py:49-80`) — a **hand-written Example-A itinerary**
  (fixed bars/levels). §4.3 replaces it with a plan-driven itinerary.
- Voice-count-general: `example_b` is 4-voice (`weave_complex.py:76-89`) — the texture machinery
  is on abstract voice indices, so this wiring is not 3-locked (§6 4-voice note).

---

## 3 · Scope

### 3.1 In scope
The four seams (§4.1–§4.4) and the four stages (§5). The sinfonia genre only; the wind-trio
consort (`sinfonia_trio`) as the register source.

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
S8) plus the §4.1 dicts. `from_pair` exists (`weave_complex.py:109`) — this seam is a call, not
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
| final CADENCE (bar) | `cadence_notes(cx, onset, level=0)` |

- `level` is the KEY-JOURNEY transposition expressed as a scale-degree offset (the weave's
  `level` param), NOT a MIDI octave (octave is `seat_octave_for`'s job).
- The itinerary is DETERMINISTIC per plan (no RNG through the surface, L025/humanisation
  exception aside).
- The result is `surface_sorted(out)` then gated (§4.4).

### 4.4 The driver splice + gate/refuse + output adapter

- **Per-genre switch** at `driver.py:266`: when the genre is weave-realised (a genre flag, e.g.
  `realizer: weave`, or `form == imitative and voice_count >= 3`), route to the weave realizer
  instead of `model.render_body` + `_render_cadences` + `_render_episodes`.
- **Gate → refuse.** After `weave_schedule` composes the surface, run `gate_faults`; on any hard
  fault, **raise** (reject the piece, L030 — like the seed-42 developability rejection), never
  clamp. This IS #0345's leap-avoidance for the weave path.
- **Output adapter.** Map the weave's `Placed` to the driver's `Note` (`weave_note.to_notes`
  already yields the note surface) into `all_notes`, so cadence finalisation, engraving,
  humanisation and render consume it unchanged.

---

## 5 · Stages (land dark, then flip the reader — §-governance mirrors register_authority_specs §2)

| Stage | Builds | Exit gate |
|---|---|---|
| **W0** | §4.1 register adapter (per-bar accessor) + §4.2 `from_pair` wiring | targeted tests (trio dicts == instrument compasses; complex builds) + lawcheck; dark (no driver change) |
| **W1** | §4.3 schedule adapter (`formal_plan -> itinerary`) | the woven surface is `gate_faults`-CLEAN for the plans of seeds 1/3/7/1000; still off the driver |
| **W2** | §4.4 driver splice + gate/refuse + output adapter (per-genre, sinfonia only) | `compose --genre sinfonia` woven; **E010** (compass + counterpoint faults → 0 via the gate); invention byte-identical; then **Bob → Chaz → ear** (make-or-break, `nvoice_perceptual_target.md` §1/§2) |
| **W3** | avoid-by-SEARCH (weave tries alternative distributions/seatings before refusing); feed a real compass for the `_UNBOUNDED` full-MIDI-range placeholder; retire dead `place_stack`, reconcile `stack_seat` 71/50 centres | fewer refusals across a seed sweep; error-clean audition |

**The one real risk (W1 vocabulary coverage).** The weave building blocks (`entry_notes`/
`episode_notes` + the `Model` sequence vocabulary) were written for Example A. Real sinfonia
plans have episode shapes / key seams / entry patterns the weave may not yet express, so W1 may
need to EXTEND the weave's episode/entry vocabulary. Scope W1 to "cover the plans seeds 1/3/7/
1000 actually produce"; anything beyond surfaces as its own finding rather than chasing
generality up front.

---

## 6 · 4-voice (forward note, not built)

The texture machinery is voice-count-general (`example_b` is 4-voice, `weave_complex.py:76`), and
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
  `RegisterFrame`; register is read only through `seat_octave_for`'s `band`/`centre`.
- **Determinism.** No RNG through the engraved surface (the humanisation pass is the one
  sanctioned exception, ruling 2026-06-22).
- **Byte-identity.** Invention and every non-woven genre keep the current realizer; the switch
  is per-genre.
- **Doc drift is a defect.** Any behaviour change updates every doc stating the old behaviour in
  the same commit.
