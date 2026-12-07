# Fortspinnung operator — design spec (draft, 2026-07-01)

> **SUPERSEDED / EXCISED 2026-08-14 (VM migration, #0280).** This draft designs the fortspinnung
> prelude/period generator that became the tower. That engine — the `src/figuration/fortspinnung/`
> package (including `fill.py`) and both `FortspinnungModel` classes — was deleted in the VM migration
> (commit 2bf281de); the prelude now composes on `device_schedule` + the VM. File references below into
> `figuration/fortspinnung/` are to deleted code. Kept as design record; `fortspinnung` survives only as
> a corpus texture/subject-zone term (it left the idiom vocabulary, `VALID_IDIOMS`, on 2026-09-15, #0375).

Status: SCOPE RATIFIED 2026-07-01 — operator ruled **(a)**: this is a
**period / prelude generator**, not a subject generator. Engine set + the
≥3-duration gate still to confirm; no code until the S1 go.

## Scope (ratified — it is a piece generator)

One process, three harvest points:

| Harvest | Take | For |
|---|---|---|
| **prefix** | head + a turn, no cadence | a fugue subject (dovetails to the answer) |
| **one period** | head → spin → cadence + its harmony | a short prelude / one section |
| **chained periods** | over a key journey | a full prelude |

The operator OWNS the harmonic-melodic spine (the engine *generates* the
progression); the **figuration model becomes its RENDERER** — it dresses the
generated skeleton as figure + bass instead of inventing its own harmony. The

> **2.5 voices (operator ruling 2026-07-08).** The two lines (figure + bass) are
> no longer a hard cap. Under the **Vordersatz** fore-statement, sparse INNER
> *fill* voices give the statement harmonic body a bare two-voice sonority cannot
> (a struck triad is ≥3 voices; a voice is monophonic, D008). How much is the
> **`vordersatz_fill` form knob** — it "changes the feel quite a lot" (operator):
> `none` (bare two lines), `third` (one colour voice), `triad` (voices 2 & 3
> completing the third + a voice-led fifth; the `concert` default). They are real, if simple, voices:
> monophonic, one sustained note per statement chord, SILENT through the spin — so
> the piece is "mostly two, a fuller chord when it states". The genre's
> `voice_count` is 4; the per-voice rule (D008) is untouched — only the 2-voice
> ceiling relaxed (brief_resolver_genre allows 2–4). The two inner voices move in
> CONTRARY motion (one descends 3-1-7-5, one ascends 5-6-2-3) so they never
> parallel each other or the 1-4-5-1 bass, and each is VETOED against the soprano
> (is_parallel_perfect_pair) — a note that would parallel it is dropped, the
> textbook incomplete chord. Full triads where the counterpoint allows, an honest
> gap where it does not. See `figuration/fortspinnung/fill.py`.

"enumerable of subjects + downstream fugal filters" framing applies ONLY to the
prefix harvest; a non-imitative prelude has no filter — the period(s) + figuration
ARE the piece. **S1 renders one generated period as a minimal mini-prelude**
(arpeggiate its own harmony + a bass) so the whole idea auditions end-to-end;
wiring the full figuration model as the renderer is S2.

## Goal (one line)

Turn a mined head gesture into a complete, singable subject by **spinning its
cell on a harmonic sequence engine** — reproducing the Bach two-part-invention
Fortspinnung the operator named (BWV 784/775/779) as the target aesthetic.

## Why this shape (grounded in the corpus)

Three real invention openings, dissected from `corpus/bach.db`
(Offset/Duration in whole notes), establish the mechanism:

- **BWV 784 (A minor) — the model.** A near-constant broken-chord *figure* rides
  a *cycling harmony*. The spin is harmonic, not melodic: same shape, re-lit by
  changing chords. Yields 3 durations, no minim, **by construction**.
- **BWV 775 (D minor).** A scale head restated transposed (+ canon in the 2nd
  voice) — the *imitation/restatement* engine.
- **BWV 779 (F major).** A wide broken-chord figure *sequenced down by step* —
  the *descending* engine.

The load-bearing lesson: **Bach never fits a melody to a fixed harmony — he picks
a harmonic sequence and rides a figure on it.** So strong-beat consonance is
automatic, and rhythmic variety falls out of head + cell + cadence each carrying
its own rhythm. This resolves the reconciliation risk (wcgw#1): there is no
solve; the engine generates melody-and-harmony together.

Heads are a *vocabulary* (mined — finite characteristic shapes). Fortspinnung is
a *process* (modelled — not a lookup). This is why head-mining works and
"tail mining is intractable": you don't mine a process.

## Where it sits (A006/A009)

Replaces the abstract, seed-invariant fort/kad **CP-SAT continuation** on the
FREE-subject path only. It is a pure planner-side generator (A005): deterministic
realisation, RNG only in the seeded choices. Output shape stays compatible with
the existing realisation (`degrees_to_midi_with_octave`) and the enumerable-of-
subjects the free path already returns. The imitative/CP-SAT path and the
byte-identical corpus are untouched (out of scope; parked).

## Inputs / outputs

Input:
- `head`: a mined gesture — `(degrees|interval-shape, rhythm, archetype, mode-habitat)` from `src/corpus/vocab/*.yaml`.
- `harmonic_context`: home key + mode + span length (bars). NOT a fixed chord
  progression — the engine *generates* the progression (see below).
- `rng`: seeded (A005).

Output — a `Subject`:
- `degrees: list[int]` (1–7, diatonic; chromatic deferred), `pitch_levels`,
  `durations` — realised via the existing `degrees_to_midi_with_octave`.
- `harmonic_skeleton: list[str]` — the chord the engine put under each position
  (this becomes `harmonic_slots` for the downstream figuration/bass).
- `zones`: statement / spin / close boundaries (roles kept; proportions free).
- `provenance`: head_id, engine_id, #turns, cadence_id (D003 trace).

Returned lazily as an **enumerable** over (head × engine × params); downstream
needs (or the prelude) consume one at a time.

## The engine library (A003 — rules as data)

An **engine** is a harmonic-sequence rule in YAML:

```yaml
descending_fifths:            # the BWV 784 model, the workhorse
  root_motion:  [-4]          # each step: root up a 4th / down a 5th (diatonic)
  chord_quality: from_scale   # diatonic triads on the sequence roots
  cell_transpose: -1          # melodic cell drops a diatonic step per two chords
  max_turns: 6                # before it must liquidate (circle exhausts at 7)
descending_step:              # the BWV 779 flavour; 7-6 suspensions allowed
  root_motion:  [-1]
  chord_quality: first_inversion_chain
  cell_transpose: -1
  suspension: "7-6"           # the one sanctioned held note (tied INTO motion)
  max_turns: 5
imitation_restate:            # the BWV 775 flavour
  root_motion:  [0]           # harmony static; the cell restates transposed
  cell_transpose: +7|-7       # octave (or +4 fifth) restatement
  max_turns: 2                # seeds real imitation when a 2nd voice is added
```

Three engines to start (ratified set). Each declares its per-step root motion,
chord qualities, the melodic transposition it induces, its turn ceiling, and any
sanctioned suspension. The *specific* progression is COMPUTED from the span
budget and the ceiling (D005 — compute from budget, don't predefine variants).

## Algorithm

1. **State (Vordersatz).** Emit the head as-is (its degrees + rhythm), anchored so
   its final strong beat is a tonic-chord tone. This is the memorable opening.
2. **Extract the cell.** Take the head's characteristic tail (last K notes: its
   interval shape + rhythm). K is budget-derived, not a knob.
3. **Choose an engine** (seeded) and compute its progression across the remaining
   span: apply `root_motion` per turn until the span is ~filled minus the cadence
   reserve, capped by `max_turns`.
4. **Ride the cell (Fortspinnung).** For each turn/chord: place the cell so its
   **strong-beat note is a chord tone of that turn's chord** (consonance
   automatic — the reconciliation), interior notes follow the cell's contour on
   the connecting scale (weak-beat passing/neighbour allowed), and the cell's
   **rhythm is preserved**. Transpose per `cell_transpose`. This is deterministic
   placement given (cell, chord, register) with at most a small seeded choice of
   *which* chord tone to anchor.
5. **Liquidate + close (Epilog).** After the turns, shed the cell to a neutral
   fragment and apply a **cadence formula** (small authored library: ii–V–I /
   V–i shapes with their rhythm, ending on the closing degree). This is the only
   other new hand-authored asset besides the engines.

## Why the operator's "nice rhythm" emerges (not filtered)

Head rhythm ⊕ cell rhythm (sequenced) ⊕ cadence rhythm ⇒ ≥3 distinct durations
naturally; no minim because the engine keeps the cell moving — a held note
appears ONLY as the 7–6 suspension, tied into motion. We learned hard-filtering
for this collapses variety; here it is a *consequence*, checked (falsifiably) but
not enforced by rejection.

## Variety

head (155 mined) × engine (3) × cell-extraction (K) × #turns × register ×
cadence formula × anchor-tone choice. Enumerable + seeded sampling (not
take-rank-0, per the earlier finding). Rhythm is no longer seed-invariant because
the cell rhythm rides a variable number of turns.

## Kept vs removed (operator's table, resolved)

- **Kept:** strong-beat chord tones (now *automatic* via the engine); a **hard
  compass clamp** (physical, R014/D010); the cadence close (gated closing degree
  for genres that mandate it, else the formula's natural close); rhythm
  grid-aligned + non-uniform head + ≥¼ cadence note.
- **Removed:** rigid 3-zone proportions (roles kept, proportions free = #turns);
  running-rhythm surface; leap/span *soft* caps (self-bounded by cell+engine +
  compass clamp); adjacent-repeat / k+2 bans; tonic cap; weak-beat budget; all
  objective biases; the CP-SAT continuation itself.
- **Deferred, NOT removed:** diatonic-only. Chromaticism needs a representation
  change (degrees are 1–7); Stage 3.

## What the goal requires that this does NOT address (state up front)

1. **Chromatic heads** — the vocab's most Bachian figures (the `(10,1)` family)
   stay unusable until chromatic representation exists. Deferred.
2. **Cell extraction is a heuristic** — *which* fragment to spin is itself a
   musical judgement; a poor pick → a dull spin. Audition-tuned, not proven.
3. **Engine coverage is deliberately small** — 3 engines miss pedal-point spins,
   invertible/chromatic sequences, and non-sequential Fortspinnung. Coverage vs
   simplicity is a conscious trade.
4. **Cadence-formula library must be authored** — small but real; mode/genre
   specific.
5. **Re-harmonisation friction** — a head mined in one context, re-lit by a new
   engine, may fight its original character; the state→spin seam needs an ear.
6. **"Sounds good" is ear-gated** — the spec cannot prove musicality (no oracle);
   only the audition protocol can.
7. **Imitative path integration** (downstream CS/answer/stretto as stream
   filters) is out of scope; this specs the FREE subject only.

## Determinism & falsifiable checks (E007 — a validator ships with rejects)

- same seed ⇒ byte-identical subject.
- every strong beat is a chord tone of its engine chord (fixture with a
  non-chord strong beat must be REJECTED).
- no raw duration ≥ minim except a tied 7–6 suspension (raw minim REJECTED).
- ≥3 distinct durations across the subject (uniform subject REJECTED — soft-gate
  candidate; confirm with operator).
- subject within compass (out-of-range REJECTED).
- the spin genuinely develops the head (a "spin" whose cell never recurs
  transposed is REJECTED).

## Staging (each ear-gated, per the OD protocol)

- **S1:** `descending_fifths` engine only + one head archetype → generate 3 →
  operator auditions. (The BWV 784 model — the biggest, most self-contained win.)
- **S2:** add `descending_step` (+7–6) and `imitation_restate`; add the cadence
  formula library.
- **S3:** chromatic heads / inflection.

Defaults stay zero-risk: the operator lives on the FREE path; the corpus stays
byte-identical throughout.
