# The weave realizer (dep-b) — settled design

> **STATUS: BUILT (2026-08-30) — READ `nvoice_weave_realizer_handoff.md` § STATUS FIRST.** The
> operator ruled (mid-session) that the port must **reproduce the prototype's Example A/B/C
> note-for-note** via a general **frame-driven** planner — *"General planner, but it must match A"*
> (and B and C), *"if they are not byte-identical it sounds like a problem"*, **must not
> whack-a-mole**. The **automatic planner** this document designs (§5) is therefore NOT the
> deliverable; the certification-transport **machinery** (§2–§4) stays correct and reusable. The
> frame-driven planner (`weave_frame.py`) + the captured A/B/C frames (`weave_example_{a,b,c}.py`)
> now reproduce all three note-for-note and E010 audition-fit. Two recipe corrections vs the earlier
> draft: the frame stores a **serenda-native `seat_octave`** (found by matching the prototype's
> pitches — `seat_d7//7-1` is wrong for a re-based slice), and it carries the **rest-pass clips**
> explicitly (A/B's `out_woven` are POST-`grammar_rest_pass`). Tone pitch is
> `12*(oct+1)+NATURAL_SEMIS[letter]+alt` as before. Full detail: the handoff § STATUS.

Status: **BUILT (frame-driven planner + A/B/C frames; machinery §2–§4 retained).** This is R5's
dep-b "third-line producer where exactly two exist today"; it consumes the certified triple that
dep-a (the cs2 source, design S8) produces.

Authorities it is held to: `nvoice_perceptual_target.md` §1/§2 (make-or-break), the method spec
`weave_solution_from_fable.md` (the problem it answers is `weave_problem_for_fable.md`), the
mined targets in `nvoice_weave_grammar.md` (on master since @16964247, beside this document), and the R5
contract in `nvoice_readiness.md`.

## 1 · The governing principle (from the solution doc)

> **Certification is transported, never stretched — and life lives in the transport
> coordinates.** Every sonority the piece emits is an image of the certified complex (or of a
> gate-certified derived object) under a small algebra of transport operators; direction,
> rotation, register drama, call-and-response and fragmentation are expressed by *choosing the
> coordinates of those images* — coordinates the certificate does not constrain, so varying them
> cannot break cleanliness — and the finitely many points where a map can leak (quality flips,
> seams, de-alignments) are closed by **one full-surface run of the same gate that certified the
> complex**, with a bounded, deterministic, certified-candidates-only repair.

The block is the degenerate constant-coordinate plan; the loop is the degenerate cyclic-coordinate
plan; both are outside the plan space by construction (the itinerary is acyclic; a novelty rule
forbids coordinate-identical station revisits). §1/§2 of the perceptual target map one-to-one onto
the method: register plan ↔ §1.1, bar-aligned entries + continuations ↔ §1.2, orbit permutation
per entry + dwell rotation ↔ §1.3 (dynamic prominence), staggered entries + cell-trading ↔ §1.4,
itinerary + register-plan apexes + cadences ↔ §2.

## 2 · What is reused vs. built (the landing)

The prototype `weave_prototype/` **proves** the method (model + gate + operators + certified tables
+ grammar-rest pass; reproduced locally at 0 faults as the trusted oracle) but its Example plans
are **hand-authored literals** — there is no planner to copy. The port is a new, additive
`src/weave/` subsystem that:

- **Reuses Sérenda infrastructure**, not the prototype's:
  - placement primitive `theory.harmony_realise.realise_statement_voices(voices=[(degrees, durs,
    pitch_levels, anchor_octave)], key, metre)` (pitch is `diatonic_pos_to_midi`, natural minor;
    ficta is a post-hoc ±1 semitone alteration, exactly the `*_alteration` pattern);
  - per-clef seating `theory.stack_seat.seat_triple` (the geometry the certifier judges and the
    demo renders — the certified arrangement IS the rendered one);
  - the **one full-surface gate** `checker.piece_checker.check_piece`, filtered to
    `PAIR_GATE_HARD_KINDS` (the recipe `counterpoint.certify` itself uses). This is stricter than
    the piece-level error tier, so a surface clean under it passes the E010 audition gate
    `checker.audition_gate.assert_audition_clean`. The prototype gate is **not** ported and
    `check_piece` is **not** modified (it is shared with the CP-SAT solver and held work).
    Every weave relaxes it off a cadence (fugue4 step 5, 2026-10-03, `docs/Tier3_Design/rows/design_n4_admission.md`, for the four-voice fugue; the three-part weaves since 2026-10-06, `docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md` S20, on Bach's three-part sinfonias at 1.92 / 1.46 / 0.61 per 100 notes): its block and final gates admit the cadence-scoped kinds (masked resolution, unprepared dissonance, the exposed 2nd over a sustain -- silent or a warning on a piece off an authentic cadence; Bach's four-voice WTC fugues write them at 2.48 / 1.87 / 0.41 per 100 notes) OUTSIDE its interior cadences (`weave_gate.relaxed_kinds`), and its whole-surface edits (breath clips, demud lifts) stay strict on what they add (`weave_gate.standing_faults`).;
  - the certified-triple type `common.domain.GeneratedSubjectPair`, its certifier
    `counterpoint.certify.certify_triple` / `triple_lines`, and `mido` for the `.mid`.
- **Builds new** (the method's own logic, Sérenda-law-clean, deterministic, must-reject fixtures):
  the transport operators, the 6 remaining certified tables + the Step-0 admission contract, the
  perceptual measurement, the **automatic planner**, the grammar-rest pass, and a surface→`.mid`
  writer.

## 3 · The operator ↔ Sérenda mapping (transport coordinates)

| Prototype coordinate | Sérenda realisation |
|---|---|
| abstract `Line(degrees, durs, pls)` | `(degrees, durations, pitch_levels)` triple — same model |
| `Line.transposed(k)` | rotate every degree `((d-1+k)%7)+1`; register held by choosing `anchor_octave` |
| `realize(line, seat, …)` | `realise_statement_voices([(deg,dur,pl,anchor)])`, then shift onset, pick voice |
| `seat_line(line, band, center)` | deterministic `anchor_octave` whose realised median is nearest a target centre in-band |
| `drop_head/drop_tail` (breath) | drop first/last N realised notes, keep the rest at their onsets (silence, not compaction) |
| `slice_line(i0,i1)` (cell) | sub-triple of `(degrees, durs, pls)` |
| ficta | post-hoc `pitch += alt` on the named note |
| voice-permutation | assign line ids to register positions (an ordering from `clean_orders`) |
| voice-exchange | swap which position carries each episode cell per copy |
| dwell | a held tone of the sounding copy (the copy's third/fifth, never the doubled root — the dwell law), between the weaving pair and under the voice's apex, within an octave of the previous dwell; a copy with none refuses its device (#0410, `weaver_design/weaver_algorithm.md` §2.4) |
| the gate | `check_piece(…, voice_ranges=compass)` filtered to `PAIR_GATE_HARD_KINDS` |

## 4 · Certified tables (Step 1) + admission (Step 0)

Computed once per complex, each by seating a transport family and keeping only members the gate
passes (the `certify._order_clean` recipe generalised): **orbit** (= `certify_triple.clean_orders`,
free from dep-a), **transposition** levels, **tonal-answer** minimal one-note ficta repair,
**displacement** (single-voice dovetail shifts), **stretto** (S-vs-S overlaps), **sequence-models**
(2-voice cell pairs clean over k stepped copies), **cadence** (clausula grammar). Step-0 admission
refuses a complex upstream unless the tables are non-empty (≥2 non-zero transposition levels, ≥1
sequence model, answer repairable with ≤1 note); this is a certifier criterion on the source, not a
realizer patch. Two discovered laws govern portability — **metre-anchoring** (a certified object may
only be re-placed at metric positions of equal strength: full complex bar-to-bar, sub-beat cells
beat-to-beat) and **dwell** (a support hold is a chord tone of the sounding copy, never the doubled
root/leading-tone).

## 5 · The automatic planner (Steps 2–5) — the new work

Given a certified complex + grammar + a formal frame (station itinerary + target length), the
deterministic planner lays an **acyclic itinerary** (Example A: i → III → iv → V → i) as: staggered
bar-aligned **entry** blocks at stations (coordinates: an ordering from the orbit, transposition
from the table, seats from the register plan, breaths from the rest grammar); modulating
**episodes** between stations (a certified sequence model marched by step, cells voice-exchanged per
copy, the free voice on a dwell); **strettos** from the table at dramatic stations; **cadences**
from the cadence table, elided into the next block. Coordinates are chosen by **fixed-order
first-fit**; the whole surface is gated; on a fault the offending block advances to its next
certified candidate (never edits a note, never rests a note because a fault named it). Then the
**grammar-rest pass** clips 1/8 then 1/16 off long tails, bass first, keeping only gate-clean clips,
toward the register-graded cell-length targets. Full subject statements and interior cadence stamps retain their planned durations. Acceptance = zero gate faults,
then the measured weave statistics compared to the mined bands. No RNG anywhere.

## 6 · Mined targets (Step-4/5), from `nvoice_weave_grammar.md`

Cells register-graded, bass shortest — treble 6.75 / inner 5.75 / bass 2.75 beats (pooled ~4.75);
rest median ~0.5 beat (an eighth); currency co-equal (~50% 16ths / ~25% 8ths — **no thinning**);
dovetail ~10–14% all-3-attack among all-3-sounding 16th slots (a block reads ~54% at the
quarter-beat); support rotates, inner holds most (~47.5%); lead switches ~0.5/bar tied to entries;
register pairing top ~7 st (a fifth) / bottom ~12 st (an octave), close pair is the top pair ~67%,
crossings rare (~3.3%); each line a distinct late apex; ≥1 real modulation and a cadence that
arrives.

## 7 · Module map (`src/weave/`, each ≤80 stmts M008, technique-named, unique basenames)

(Corrected 2026-12-07: this is the pre-build plan. As built, three of its names were never created or are gone:
`weave_grammar` (the mined targets live as constants in their readers, e.g. `weave_rest_pass._TARGET_BEATS`);
`weave_tables_*` (the tables sit in `weaver_tables` (orbit), `weave_entry` (transposition levels), `weave_displace`,
`weave_stretto` and `weave_episode` (sequence models)); and `weave_cadence`, excised @3fc25b3f. The frame-driven
planner adds `weave_frame` and `weave_example_{a,b,c}`; the live scheduler is `weaver`.)

`weave_line` (abstract line + transposed/sliced/inverted) · `weave_place` (placement primitive +
seat) · `weave_gate` (check_piece @ pair-gate + surface assembly) · `weave_complex` (WeaveComplex +
example_a() + from_pair adapter) · `weave_grammar` (mined targets as constants) · `weave_tables_*`
(orbit/transposition/admission; displacement/stretto/sequence) · `weave_cadence` (clausula) ·
`weave_measure*` (perceptual correlates) · `weave_plan` (itinerary + drive + repair) · `weave_entry`
· `weave_episode` · `weave_rest_pass` · `weave_render_midi` (surface→.mid via mido) · a driver under
`tools/`. Deterministic; ASCII source (L026 glyphs via unicode escape); frozen dataclasses; every
new checker ships a must-reject fixture; tests run only at the gate.

## 8 · Acceptance this session

Off master, on the Example-A certified complex: the planner produces a ≥16-bar surface that is
`PAIR_GATE_HARD_KINDS`-clean over its whole length, with measured statistics in/adjacent to the
mined bands and the block/loop signatures gone, written to a `.mid` for the operator's ear. Then
E010 → Bob → Chaz → ear per the R5 gate order.
