# Fortspinnung — a Planner-Scheduled Circle-of-Fifths Form (Design)

> **SUPERSEDED / EXCISED 2026-08-14 (VM migration, #0280).** The Form this doc designs never reached
> ear-approval and is gone. The VM migration (commit 2bf281de) deleted the fortspinnung engines
> outright — `FortspinnungModel` (both the registry Form `fortspinnung.py` and the self-sizing tower
> `fortspinnung_model.py`), the `src/figuration/fortspinnung/` package, `data/genres/fortspinnung.yaml`,
> and the figuration-model idiom delegation — and #0280's residual sweep removed the `length_authority`
> scaffolding. §8's "teardown post-approval" was overtaken: the teardown happened via the migration, not
> behind an approved Form. The prelude and invention now run on `device_schedule` + the VM. What survives
> is `fortspinnung` as an idiom vocabulary value and as the corpus texture/subject-zone term (the
> "landmine" survivor sense §8 warns about); the model/tower described below does not. Kept as design record.
> **Note (2026-12-07):** `fortspinnung` also left `VALID_IDIOMS` on 2026-09-15 (#0375), so it survives as the
> corpus texture/subject-zone term only; the invention's default Form is `imitative` again (since 2026-08-16), with
> `device_schedule` a legal alternative (`data/taxonomy/legality.yaml`, `data/genres/invention.yaml`).

**Status (2026-07-13, threaded spin BUILT — awaiting operator audition):** the §4 threaded
spin is implemented on `s/fortspinnung-circle` and composes fault-clean. Build order §7 steps
1–8 all landed: the theory re-home (step 1, closes finding 0162), the fort-zone adapter
`spin_model_from_subject_pair` (2), the register controller + its seat-safety PROOF (3, passes
before any render), the `spun_thread` renderer (4), the active descending-fifths bass with a
constructive D013 veto (5), the Form wiring HEAD=`spun_gesture` / WHEEL=`spun_thread` (6), and
the de-correlation + literal-repeat gate (7). A 60-seed minor-key sweep: **54 clean, 0 faulted,
0 crashes, 6 HEAD-cap rejects** (finding 0164 — a pre-existing spun_gesture-HEAD limit, not the
new surface). Am/1000 rendered to `.flac` for the ear gate (step 8). Acceptance is the ear (§10)
— the operator's audition, not yet given; no commit before it.

*Historical:* the first surface (a `spun_gesture` clone) was judged *very poor* and its proposed
patch (a per-bar register ramp) was rejected as *patching a faulty surface*. §4 is the design
that replaced it, settled from first principles with a pre-mortem and operator decisions.

**Provenance:** the Bach corpus study grounding this design was done once when the spec was
first written; it is **not** re-run. This rewrite reasons from that study, the live code, and
musical first principles.

---

## 1. What fortspinnung is (first principles)

Fortspinnung is the three-part motoric sentence **Vordersatz → Fortspinnung → Epilog**: a head
is *stated* (Vordersatz), then *spun forth* — a short model sequenced continuously down a
harmonic sequence, characteristically the descending fifths — and finally *closed* (Epilog).
The defining surface properties, which the target must reproduce:

- **Continuity.** The spinning line threads *unbroken across the barline* — each iteration's
  tail leads into the next iteration's head. It does not restart per bar.
- **A sequenced model.** One short fragment is repeated at successive pitch levels, stepping
  with the harmony (down the circle of fifths).
- **An active bass.** The descending-fifths bass is the structural engine, a moving line — not
  a held pedal under a figure.
- **Continuous currency.** A perpetual running surface (semiquavers).
- **Emergent register motion.** The line's register drifts as an artefact of the sequence and
  its octave folds; the *heard* descent is the harmonic wheel plus the continuity, not the
  soprano literally plunging.

---

## 2. The Form (built)

Fortspinnung is its own registered `CompositionModel` (`form: fortspinnung`), a planner-scheduled
N-bar Form and a sibling of `prelude_arch` — **not** the retired self-sizing "tower", and **not**
an idiom on the figuration path (that path owns no seam to draw and attach a cell). It uses the
base `resolve_total_bars` (honours N) and base `plan_spine` (a real shared terminal cadence).

Body: **HEAD (Vordersatz) → WHEEL (carrier-swapped) → one terminal cadence.**

- **HEAD** — states the invariant material over a short tonic prolongation, degrees `(1,4,5,1)`
  (tonic–subdominant–dominant–tonic), founding the home key.
- **WHEEL** — the descending-fifths body, degrees `(1,4,7,3,6,2,5)`, tiled and phase-aligned so
  the **tonic is withheld as the terminal body bar** and the wheel **delivers the dominant** to
  the cadence (no premature resolution / double cadence). Split into two spans that carrier-swap
  the figure between the hands.
- **cadence** — the one load-bearing terminal close (D017), owned by the shared cadence stamp.

Single home key (one-key wheel): the travel is the wheel's harmonic-function journey, not key
modulation. Determinism (A005): the material is drawn once in the planner off `brief.seed`;
the executor draws no RNG.

**Cell source (LAW).** An imitative piece's SUBJECT material MUST come from the subject generator
(`subject_source.generate`), never a raw mined head — the law as **rescoped 2026-08-04**, binding
subject material only; a figuration FIGURE cell is drawn from its slice's mined cell vocabulary
(`composition_model.device_schedule_cells`). This Form's cell is a subject, so it stays bound here
and nothing below changes. `FortspinnungModel.generate_pair` draws a
`GeneratedSubjectPair` deterministically on the seed; `resolve_knobs` is subject-shaped (a real
subject length, not the inert length-1 of the figuration Forms).

**Wiring (done).** `FortspinnungModel` is registered in `MODELS`; `form: fortspinnung` carries
its length band in `formal_planner`; the legality matrix admits it under the `prelude` occasion;
a scratch genre `fortspinnung_form.yaml` composes it. `--genre fortspinnung` still routes to the
tower during migration (the Form and the tower-idiom share the name on different axes).

**Built so far:** the `head_from_subject` adapter (kopfmotiv → `GestureCell`), `FortspinnungModel`,
the wiring, and their falsifiable tests. It composes fault-clean — but renders the *wrong surface*
(§3).

---

## 3. Why the first surface is poor (the diagnosis)

The Form currently fills one KM-derived cell onto every spun span and renders it with the shared
`spun_gesture` family. That is poor for three compounding reasons:

1. **Wrong material.** The cell is the **kopfmotiv** — a 2–3-interval *head* fragment carrying
   head-character rhythm (a held/dotted incipit). A statement gesture tiled through every wheel
   chord is the opposite of spinning. (The operator's "always ~3 intervals is a mistake" is
   right in substance: the KM is pinned tiny by the rhythm templates.)
2. **No threading.** `spun_gesture` re-anchors the figure to a fresh chord tone at a fixed
   register *every bar* — only the slow support carries cross-bar memory, so the figure hovers
   in place instead of spinning forward.
3. **No active bass.** The support is a held oblique chord tone, not the descending-fifths engine.

Crucially, the **harmony is already right**: `_wheel_progression` is a clean home-key
descending-fifths wheel with the tonic withheld. The old tower's "coince après m.7" defect was
*harmonic* (a tour of tonicised stations); this Form fixed that. So the remaining work is
**surface-only**, and the rejected v2 register-ramp was a patch on a faulty surface rather than
a fix for the absent spin.

---

## 4. The surface — the threaded spin (the plan)

Five moves replace the `spun_gesture` re-tile on the WHEEL spans. The HEAD span is unchanged (a
statement gesture is correct for the Vordersatz).

### 4.1 Two cells — material drawn from the right zone

The subject generator already produces the spinning material and the Form throws it away. The
`GeneratedSubjectPair` carries a **Fortspinnung zone** (`degrees[kopfmotiv_end:fortspinnung_end]`):
the largest, variable-length zone, whose CP-SAT objective *explicitly sequences the head figure —
direct and inverted — over the harmony*. It is spun-forth material by construction.

- **HEAD** keeps the KM cell (`cell_from_subject_pair`, the type-filtered statement gesture).
- **WHEEL** draws a new **spin model** — `spin_model_from_subject_pair`, a sibling adapter reading
  `subject_pitch_levels[kopfmotiv_end-1 : fortspinnung_end]` (the joining interval out of the head
  plus the whole fort zone, so the first wheel note threads out of the head). Its length **varies
  with the subject**, so the wheel is no longer reduced to a near-fixed tiny incipit — the
  fixed-length-cell defect is fixed *at source*.
- A **degenerate** (0–1-note) fort zone falls back to concatenating KM+fort as the spin source
  (deterministic, still subject-generator material) rather than crashing the seed. The reach cap
  and its fix-naming reject message are kept on the spin model too.

### 4.2 Threaded continuity

The figure carries a `prev_fig_pos` across the **whole** wheel (mirroring the existing support
carry). Each chord-unit's first note opens **one diatonic step out of the previous unit's last
note** (`step_below`), snapped to the current chord's tone ladder — the tower's proven
`follow_from`/`seat_on_pc` mechanic (verified on a real descending-fifths rosalia). Unit 1 seats
to the register target; every barline after is a single step, never a jump-cut. The per-bar
figure re-anchor is removed.

### 4.3 Banded register (the seat-safety crux)

The spin is *heard* through continuity + the harmonic wheel + the active bass — **not** a register
plunge. The threaded line therefore stays inside a **bounded band**: register is octave-normalised,
and a **computed multi-refold controller** renews the octave whenever `step_below` would breach a
reserved floor (ladder-bottom + rolling reach + cushion), biased to land on a carrier-swap seam so
it reads as a hand-trade. This is what turns the pre-mortem's fatal — a descending line walking off
the bottom of a ~2-octave compass into the no-fallback `assert_in_range` throw — from a musical
gamble into a **seat-safety obligation proven before any render** (§6, §7).

### 4.4 Active bass, parallel-safe by construction

The bass sounds the wheel **roots on strong beats** (the audible circle of fifths) with stepwise
passing between, threaded via `prev_bass`, **contrary-motion biased** against the descending figure,
octave-zigzag to stay centred. Replacing the held-oblique support forfeits its free D013 safety, so
the bass is made parallel-safe **constructively** (a narrowed parallel-perfect veto on the downbeat
skeleton + seam vetoes), with a falsifiable D013 fixture — **never** a detect-only validator, since
a deterministic renderer has no backtrack and a *detected* parallel would be a crash, not a fix.

### 4.5 Currency — uniform running semiquavers

The body runs **uniform semiquavers** at a fixed subdivision; the fort zone supplies pitch
**contour only**, and `fort_rhythm` is retained as an **accent/phrasing grid**. This decouples the
running line from the zone's own note-values (which may be crotchets/quavers — the zone is longest
by total duration, not by note-speed), so there is always a genuine running surface.

### 4.6 Deferred

The **7-6 / 2-3 suspension chain** is *not* in this build. It is a real contrapuntal generator
(prepare/tie/resolve against a moving bass) with its own dissonance-treatment proof obligation — a
multi-week engine, and the "7-6 for free" claim is false. Ship the plain threaded-line-over-active-
bass first, ear-gate it, then decide whether the suspension friction is wanted.

---

## 5. Operator decisions (2026-07-13)

1. **Fort-zone material satisfies the subject-generator LAW.** The fort zone is the generator's own
   spinning output; drawing the wheel model from it is compliant. Keep the type-filtered KM for the
   head.
2. **Defer the suspension chain.** Ship the plain threaded spin first, ear-gate, then decide.
3. **Uniform running semiquavers** for the body (fort rhythm becomes an accent grid).
4. **No byte-identity or comparison-with-past** as an acceptance criterion — each render is judged
   fresh, in isolation, by ear (what was great yesterday can be poor today). Now **law E008**.
5. **Test only before an audition or a commit**, not incrementally as the code is written. Now
   **law E009**.

---

## 6. What could go wrong (pre-mortem)

| Risk | Severity | Mitigation |
|---|---|---|
| **Compass hard-crash** — the threaded line runs off the bottom of the compass into `assert_in_range` (single-exit throw, no fallback) on legal seeds | **fatal** | §4.3 banded / octave-normalised register + computed multi-refold; **prove worst-case seatability with a fixture** (widest legal model at the reach cap, longest carrier span, narrowest instrument) *before any render*. If the invariant cannot be proven, it does not ship. |
| **Currency** — the fort zone may be crotchets/quavers, so "running semiquavers" would be false | high (handled) | §4.5 fixed uniform semiquavers; the zone gives contour only. |
| **D013 parallels** once the oblique held support becomes an active root bass | high | §4.4 parallel-safe-by-construction bass + narrowed veto + red D013 fixture. |
| **Monotony** — a 20+ bar single-model rosalia reads mechanical (surface variety is not real variety) | high | De-correlate at the carrier-swap seam (invert / re-articulate the contour) + break the wheel into contrasting sub-blocks; run the literal-repeat gate (7-station cycle + periodic octave renewal can emit byte-identical bars a HARD fault); the ear gate is the oracle. |
| **Scope** — this is *not* a knob flip | medium | A several-day engine build (theory re-home + adapter + register controller + threaded renderer + active bass + wiring), gated per step; the multi-week suspension engine is explicitly deferred. |
| **Degenerate / short fort zone** on some seeds | medium | §4.1 KM+fort concatenation fallback; the ≥2-note assert is only the last-resort guard. |
| **Chromatic seam** — `step_below` over a diminished-seventh degree, or the harmonic-minor augmented-second step, can throw or mis-spell | medium | Snap the elision source to the nearest scale degree before `step_below`; handle the diminished degree's spelling; **ear-gate on a MINOR key** so this path is exercised (a major-key seed dodges it). |

**Biggest risk:** the register/compass contradiction (row 1). The whole design lives or dies on the
banded-descent controller and its proven seatability fixture.

---

## 7. Build order

1. **Re-home the threading primitives to `theory`.** Move `step_below`, `degree_pc`, `scale_pcs`,
   `chord_pcs`, the chord-tone ladder and `seat_on_pc`/`follow_from` out of the doomed tower package
   into a shared `theory` home, with tests reproducing the verified rosalia "one true diatonic step
   below" behaviour. **Subsumes finding 0162** and unblocks both this build and the eventual tower
   deletion (so new code never imports a doomed module). Lands first, in isolation.
2. **The fort-zone adapter** `spin_model_from_subject_pair` — a sibling of `cell_from_subject_pair`.
   Fixtures: a normal pair (variable-length model), a 1-note fort zone (concatenation path), an
   over-reach zone (rejected with the fix-naming message).
3. **The register controller** — a *pure deterministic function* of (model, grid, target, ladder
   floor, compass). Refold-when-floor-would-breach, seam-biased. Unit-proven standalone for the
   worst case **before any render runs**.
4. **The `spun_thread` renderer** — the threaded seat loop (`prev_fig_pos` across the whole wheel,
   open each unit via `step_below`+ladder seat, uniform-semiquaver currency cycling the fort contour,
   register renewal via step 3). Reuse the chord-tone snap, spell-and-emit, range guard (as a net
   only), and the carrier-swap frame. Register `spun_thread` in the family dispatch.
5. **The active bass** — adapt the gait bass generator (strong-beat root, stepwise passing, threaded,
   contrary-motion biased, seam-veto) with a narrowed parallel-perfect veto and a red D013 fixture.
6. **Form wiring** — `build_spans`/`_phase_spans`: the HEAD keeps the KM cell (spun_gesture,
   unchanged); the two WHEEL spans switch to `figure_family="spun_thread"` carrying the fort model on
   a new `FigurationSpec.spin_model` field (distinct from `spun_cell`). The wheel progression and the
   single terminal cadence are untouched.
7. **De-correlation + the literal-repeat gate** — the monotony levers (§6).
8. **Ear gate** — compose one full-length piece, fresh seed ≥1000, on a **MINOR key**; render the
   HUMANISED `.mid` under the standing listening condition (Werckmeister III, A4=415) and deliver
   `.mid` + `.flac` to `D:/Downloads`. Then Bob (perceptual only: does it spin, or hover/plod?), then
   Chaz (architectural only). No operator audition, no commit, before this is clean.

Tests are written alongside each step but **run only at the ear gate / before a commit** (operator
ruling), except the step-3 seatability proof, which must pass before the first render.

---

## 8. Teardown (post-approval only)

Once the new Form is **ear-approved**: repoint `fortspinnung.yaml` and `rameau_moto.yaml` to
`form: fortspinnung`; then delete the tower — the whole `src/figuration/fortspinnung/` package, the
`fortspinnung_*` wrappers, the tower tests, and the figuration-model idiom delegation. The theory
re-home (step 1) has already removed the one live import edge into the doomed package. **Landmines:**
~15 survivor tests use "fortspinnung" in the *fugue-subject-zone* / *periodic-treatment* /
*annotation-label* sense — do not touch; `prelude_arch_form_test` (the new-form test) survives,
`prelude_arch_test` (a tower test) dies. Deleting first would strand both the audition target and the
re-home edge, so the tower comes out **last**.

---

## 9. Findings

- **0162 — `degree_pc` re-home to `theory`.** Now on the **critical path** (build step 1), not just
  a teardown prerequisite: the threaded renderer needs the same primitives.
- *0163 (per-unit register ramp) withdrawn* — the approach it described is the rejected patch,
  superseded by §4.

---

## 10. What this design does NOT guarantee

The seat proof and the type/legality checks guarantee the piece composes, stays in compass, and is
free of the hard faults — **not** that it sounds good. A genuine threaded spin can still read
mechanical over a long wheel. Acceptance is the **ear** (the operator audition, after Bob is clean);
the de-correlation levers (§6) and the ear gate (§7.8) are where quality is judged. That oracle sits
entirely outside this document.
