# Fortspinnung Form rework — modulation, texture variety, active follower

> **SUPERSEDED / EXCISED 2026-08-14 (VM migration, #0280).** This rework is history. Rather
> than the reworked N-bar Form landing and the tower being excised behind it (§6), the VM
> migration (commit 2bf281de) deleted the fortspinnung engines outright — both the
> self-sizing tower and the registry Form, `fortspinnung_model.py`/`fortspinnung.py`,
> `data/genres/fortspinnung.yaml`, and the `length_authority` scaffolding that kept them
> apart (#0280 residual sweep). No `form: fortspinnung` model remains; the prelude
> runs on `device_schedule` + the VM, and the invention on `imitative` (its default since
> 2026-08-16; `device_schedule` legal). `fortspinnung` survives only as the corpus
> texture/subject-zone term: it left `VALID_IDIOMS` on 2026-09-15 (#0375). The build
> order below never completed and will not; kept as the design record of the abandoned rework.

**Status:** design (predict-before-run), 2026-07-19. Supersedes design decision 3
(one-key wheel) of `fortspinnung_circle_of_fifths.md`.

**Why:** the operator auditioned rameau_moto on the new `form: fortspinnung` (Am, seed
1000) and ruled: *"not wrong but the follower is boring, same idiom whole piece. no
modulation/key change."* Three defects, one a **regression** vs the tower the new Form
replaces:

1. **No modulation** — the new Form is one key throughout (decision 3). The tower
   modulates (grand_journey: A/Am/B/C/Dm/E/Em/G at seed 1000). Deleting the tower would
   bake in the loss.
2. **Same idiom whole piece** — the body is two ~14-bar spun_thread spans, no contrast.
3. **Boring follower** — the accompaniment is too sparse (pedal 1 root/bar; the leap
   span's upper line ~2 notes/bar).

Operator ruling (2026-07-19): **rework the Form, all three; fresh design from the corpus
(do not port tower code); demote pedal_leap to a short relief.**

---

## 1. Corpus grounding (authored from a Rameau clavecin corpus scan, 21 pieces; source dossier retired in the canonical.db rebuild (#0269))

The moto-perpetuo binary (rameau_moto's own A1 archetype) is built on the three things
the new Form lacks (form_dossier §3-4, opening_dossier §1,3):

- **Modulation:** a binary arch — tonic → **DOMINANT** (strain-1 goal) → spun home to a
  single tonic close. Modulation is **timid** (sharp side C–G–D, or the subdominant);
  never far. The anti-stall principle: *"modulate, don't transform"* — the figure is
  invariant, the KEY travels, so the unchanging surface seems to go somewhere.
- **Travel engine:** *"directed sequential spin — one cell stepped down a goal-aimed
  BASS LADDER."* The descending-fifths wheel IS a modulation engine (each step tonicises
  the next).
- **Texture variety:** relief panels (a sparse "eye of the storm" or a homorhythmic
  lock), density/homorhythm ramps, register terracing, currency re-gearing
  (16th↔32nd↔8th), carrier swaps — combined per piece.
- **Active follower:** the bass is the *primary* travel engine — a directed, goal-aimed
  functional/leaping line, NOT a static pedal (the pedal is an opening/relief gesture in
  the A1 exemplars, not the whole piece).

---

## 2. Plumbing (verified)

The modulation lever is the **key_journey**, not the renderer:
`plan_harmonic_grid` assigns each figuration bar the key from `key_at_bar(key_journey,
bar)` (harmonic_planner.py:190); the spun_thread figure reads `slot.local_key`
(figuration_spun_thread `_emit`) and seats on `slot.chord_pcs`. **So a modulating
key_journey automatically makes the figure and its harmony modulate** — the fix lives in
the Form's `journey_labels`/`plan_spine`/span keys, not in the spun_thread executor.

The Form's seams: `journey_labels` (the travelled keys), `plan_spine` (base: distributes
them into a per-bar `key_journey` + the cadence plan), `build_spans` (`_phase_spans`
→ FigurationSpecs + `plan_harmonic_grid`), `render_body` (per-span figure family).

---

## 3. Fix 1 — Modulating journey (reverses decision 3)

The body travels a **timid binary key arch** grounded in the corpus:

- **HEAD** (tonic): founds the home key (unchanged, spun_gesture Vordersatz).
- **WHEEL strain 1**: travels tonic → **dominant** via a directed key ladder. Minor Am:
  Am → (Dm/C) → **E** (V). The descending-fifths wheel becomes a **key** ladder (falling
  fifths through keys), one tonicisation per step, aimed at the dominant.
- **WHEEL strain 2**: spun home from the dominant back to the tonic.
- **Final PAC** in the tonic.

Mechanism: `journey_labels` returns the travelled key sequence (not `[tonic]`);
`plan_spine` distributes it per bar; the wheel spans carry their local key; the grid
modulates; the figure follows. **continuous_flow (D017) is respected** — the journey
travels to the dominant but stamps NO interior cadence; one final PAC (operator's
no-interior-cadences ruling). Timid travel only (sharp side / subdominant), per corpus.

**PROVEN + coupling found (2026-07-19).** `journey_labels = [tonic, dominant_label, tonic]`
alone makes the grid modulate (Am seed 1000 → 21 bars Am + 16 bars Em, figure follows, 0
errors, `--no-annotate`). BUT it trips the annotation validator:
*"Mod Am@19 coincides with no tonal event: the grid sounds Em there."* Root cause: the
wheel spans hard-code `from_key = home_key` (`_span`/`_phase_spans`), so the section-level
key (Am everywhere) conflicts with the per-bar modulating grid (Em mid-piece). **Fix 1 is
therefore inseparable from Fix 2:** the wheel must be SECTIONED into key-aligned spans, each
`from_key` matching its region of the travelled `key_journey` (available in `build_spans`,
which receives `key_journey`). The carrier-swap and the wheel progression re-tile within the
key-aligned sections.

## 4. Fix 2 — Texture variety (sectioning)

Break the two 14-bar monoliths into a sequence of **shorter, contrasting sections** using
the corpus figures:

- A **relief panel** between busy spans — a sparse "eye of the storm" (currency drop /
  homorhythmic lock), the corpus's primary contrast device.
- **Contrast** across sections on the corpus axes: density (16th ↔ sparser), register
  (terracing — reset high then cascade), carrier swap (hand-to-hand).
- The **pedal_leap becomes ONE short relief panel** (operator's demotion), not a span.

## 5. Fix 3 — Active follower

Default bass = a **directed goal-aimed ladder** (the corpus travel engine): a moving,
functional line stepping toward each key goal, parallel-safe by construction (the
existing spun_thread active-bass veto). The follower is active everywhere except the one
brief pedal relief.

---

## 6. Build order

1. **Modulating journey — DONE (`journey_labels` travels; grid + figure modulate, proven
   Am→Em→Am).** Left coupled to step 2 (the annotation mismatch above).
2. **Key-aligned sectioning / variety (NEXT)** — rewrite `_phase_spans` to read the
   `key_journey` and emit spans aligned to its key regions (each `from_key` = its region's
   key, resolving the annotation coupling), with a relief panel and density/register
   contrast across sections.
3. **Active bass default + pedal_leap as relief** — the directed ladder as default;
   pedal_leap gated to one short panel.
4. **Ear gate** — one full-length piece, Am, seed ≥1000, humanised FLAC → d:\downloads;
   Bob then Chaz; operator audition. No excise before approval.

Tests written alongside each step; run once at the ear gate (operator ruling). Then the
excise (tower deletion) proceeds on the approved, tower-parity Form.

---

## 7. What this design does NOT yet address

- The exact **key-ladder length/rate** (how many bars per tonicisation) is a tuning knob
  the ear gate sets; the design fixes the SHAPE (tonic→dominant→home), not the rate.
- Whether the **relief panel** reads as relief or as a stall is an ear question (§6.4).
- The **leap-arch width** caveat (ladder-window bounded) from the pedal_leap port still
  stands where the leap relief sits.
