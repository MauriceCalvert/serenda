# Tier3_Design — The Cantabile Arioso Prelude (`idiom: arioso` on the periodic Form)

Status: BUILT 2026-07-16 (`c37747b6`), now UNREACHABLE (corrected 2026-09-15). The planner half and the
facade — `composition_model/periodic_arioso.py` and `figuration/arioso_renderer.py` (`render_arioso`) —
were deleted with the D3 excision (`eef62753`, 2026-08-07); the periodic Form's idiom roster is
`[chordal, broken_chord, walking_bass, batterie]` (`data/taxonomy/legality.yaml`), and the name `arioso`
returned on 2026-10-08 on the sectional Form only (the capriccio's body, `toccata/toccata_implement.md` §4f), a
different realizer. The note-making modules survive as
`src/surface/arioso_{rhythm,fill,pulse_accompaniment,voicing}.py` (relocated at T12, `22b92e0b`) behind the
surface-algebra entries `cantabile`, `voice_led_cantabile`, `pulsing_triad` and `voice_led_veto`. The head
and the `AriosoPlan` that `voice_led_cantabile` sings from are still drawn by no production planner, so a
genre declaring that deployment is refused — but since #0372 the refusal comes from those two entries and
names them (`surface_deploy.py`, `surface_rhythm.py`); the dispatch itself now asserts neither, because
the other three families read neither.
`music_math`, cited for L005 below, was never built: L005 now names `theory.metre` and `common.constants_duration`.
Originally: DESIGN (E001 — full end-to-end design before code). Grounded in the `wtc_prelude`
banalyser dossier (opening archetype **A4**, cantabile aria/arioso) + a focused DB
characterisation of the exemplars + a 7-subsystem reuse map (all signatures/line-refs read, not
assumed). Owner engines stay: `PeriodicModel` circle-of-fifths continuous spine, `plan_harmonic_grid`,
the cadence engine, `subject_source`, the melody-core register frame, `spell_and_emit`,
`find_pair_parallels`.

Design lineage: the dossier's A4 pick maps to the periodic Form; the reuse map showed the periodic
**melody-core** pipeline is ~90% of a singing line, and that the two genuinely-new pieces are a
**cantabile rhythm/fill** and a **pulsing chordal accompaniment**. The 2-voice constraint was lifted
by the operator to **`harpsichord4`** (a full-triad keyboard consort), which makes the accompaniment
real inner voices `spell_lines` spells natively — not a struck chord crammed into one voice-line.

---

## 1. Problem and root cause

Serenda has two prelude Forms (`fortspinnung`, `prelude_arch`), both **perpetual-motion / figuration**
led. It has **no melody-led prelude**: a texture where a *singing, ornamented* top line is the
substance and the lower voices are subordinate accompaniment. The banalyser dossier mapped this as
WTC opening archetype **A4** (853, 855, 869, 873 — the four lowest running-note proportions in the
book), and a DB read pins the pure case to **BWV853's fabric**: a cantabile top line that alternates
**sustained values** (half:104) with **melismatic bursts** (16th:143, 32nd:34), over two lower voices
dominated by a **half-note chordal pulse** (half:165/246 in the bass), slow chromatic harmony, tempo 69.

**Root cause of the gap (one sentence):** the periodic model's charter surface is a *metric dance
gait* (`render_gait` / `render_melody_core`), whose rhythm plane **attacks every strong beat** (the
bass-consonance guarantee) and whose bass is a **thin single line** — so it can neither sustain a
cantabile value across a beat (the arioso's suspension/appoggiatura ache) nor strike a chordal pulse.
The arioso is not a new **Form** (its through-composed, continuously-modulating, one-final-PAC shape
IS the periodic circle-of-fifths spine); it is a new **surface idiom** on that spine.

---

## 2. Goal and non-goals

### 2.1 Goal
A deterministic **cantabile-arioso surface idiom** on the `PeriodicModel` circle-of-fifths continuous
spine, selected **brief-driven** by `idiom: arioso`. It renders, per span: a **singing top line**
(head cell from the subject generator, sequenced over an arioso rhythm of sustained values + sparse
melismatic bursts + strong-beat appoggiatura/sigh figures resolving down by step) and a **pulsing
triad accompaniment** (bass + two inner voices striking the bar's chord on a half-note pulse,
subordinate by register, each candidate vetoed against the melody via `find_pair_parallels`). One
final PAC, no interior cadences, continuous modulation `Am→Dm→Gm→Cm→Am`. Same `(genre, key, seed)`
→ byte-identical `.note` (A005). Consort **`harpsichord4`** (voice_count 4).

### 2.2 Non-goals
- **Not** a new `CompositionModel`. It fills no new seam: it reuses `PeriodicModel`'s
  `resolve_knobs`/`journey_labels`/`plan_spine`/`build_spans`/`reprise_bars` and adds one
  `render_body` branch + one `build_spans` surface draw.
- **Not** a rewrite of the correct layers. `build_frame`, `key_pos_midi`/`voice_base_pos`,
  `_circle_of_fifths_areas/_anchors`, `_plan_circle_of_fifths_spine`,
  `validate_periodic_continuous_invariants`, `plan_harmonic_grid`, `plan_figuration_progression`,
  `spell_and_emit`, `find_pair_parallels`, the cadence engine, `subject_source` +
  `cell_from_subject_pair` all stay **verbatim**. Only the note-MAKING (rhythm + fill + accompaniment)
  is new.
- **Not** a new global env flag. Selection is `brief.idiom == 'arioso'`; the circle spine is made
  reachable by that predicate (OR the legacy env flag, so the dance path stays byte-identical).

### 2.3 What the goal requires that this approach does NOT fully deliver (analysis, not deferral — D014)
Each parked item carries an escalation reference.

- **Half-note HARMONIC change is deferred; v1 changes chord once per bar.** The shared grid emits one
  whole-bar `_Proto` per body bar (`harmonic_planner_lines.py:151`); a chord change on the half-note
  needs a new half-bar proto builder + a two-degrees-per-bar progression. v1 keeps **one chord per
  bar** (already slow at 4/4 tempo 66) and the accompaniment **re-articulates** that chord on the
  half-note pulse — a genuine chordal pulse, but the harmony turns per bar, not per beat. Escalation:
  §7 roadmap R1; a new `harmonic_rhythm: half_bar` grid path.
- **The richest chromatic colours are deferred.** `triad_pcs`/`dominant_triad_pcs` build **triads
  only**; `raised_from_chord` asserts every chord pc is diatonic-or-`+1` semitone, so a **lowered** pc
  (Neapolitan bII, augmented sixth) has no legal spelling path, and there are no sevenths or dim7. v1
  takes the full **legal** palette: raised leading tones at every modulation seam
  (`tonicise_key_seams=True` — **deleted 2026-09-15** with no caller left; every mention of it in
  this document is the pre-deletion design, and a rebuild would take the clash-free `pivot_seams` /
  `_apply_seam_applied_dominant` route), interior `…2 5 1…` dominant upgrades (`_resolve`), the automatic final
  `V/V`, and — the cheapest genuine enrichment — a planner pass that stamps `_Proto.secondary_target`
  to place **applied dominants to non-V degrees** (V/iv, V/VI, V/ii; the chord + spelling path already
  works). Escalation: §7 R2; a `#NNNN arioso-chromatic-palette` finding for bII/aug6/dim7/7ths.
- **Fine agrément (trills, mordents, slides) is NOT grid substance.** Per the fantasia-1-16-grid
  ruling, ornaments are the **humanisation pass**; the grid carries only the *structural* sustained
  values, melismatic runs, and the accented appoggiatura/sigh. Escalation: humanisation (E003).
- **Inner accompaniment voices are struck on every pulse (no intermittent rests in v1).** With 3
  chord tones and 3 accompaniment voices a clean assignment almost always exists; a voice that cannot
  clear the parallel veto **re-voices** (takes a different chord tone) rather than resting, because
  intermittent voices are unverified downstream in mix/notation (map gotcha). Escalation: §7 R3.
- **Mode-split distributions are not mined.** The arioso head is a single subject-generator cell; the
  rhythm/appoggiatura schedule is a planner draw, not a per-mode mined distribution. The ear is the
  fidelity oracle (E003).

---

## 3. Architecture overview

```
  PLANNER  (PeriodicModel; the ONLY RNG — A005)
  ┌───────────────────────────────────────────────────────────────────────────────────────┐
  │ resolve: idiom == 'arioso'  → _is_arioso(brief) == True                                  │
  │ plan_spine:  _is_arioso OR env → _plan_circle_of_fifths_spine → key_journey (Am→Dm→Gm→   │
  │              Cm→Am, descending fifths) + ONE final PAC (CADENCE_SLOT_FINAL)              │
  │ generate_pair: subject_source.generate(brief) → GeneratedSubjectPair  (MANDATORY head)   │
  │ build_spans:                                                                          │
  │   spans = _figuration_spans(cadences, key_journey, total_bars)   (one local key each)    │
  │   cell  = cell_from_subject_pair(pair)          → head intervals/durations (LAW-compliant)│
  │   contour/register_targets = plan_register_trajectory(...)  (global singing arch)         │
  │   arioso = draw_arioso_plan(content_rng, spans) → AriosoPlan per span (rhythm classes +   │
  │            appoggiatura seats + accompaniment voicing rank)                                │
  │   stamp each FigurationSpec: gait_variant(head_*, register_targets, contour),             │
  │            arioso_plan=AriosoPlan, progression=lingering slow cycle                        │
  │   validate_periodic_continuous_invariants(...) ; plan_harmonic_grid(tonicise_key_seams=T) │
  └───────────────────────────────────────────────────────────────────────────────────────┘
        │ frozen plan (no seed downstream)
        ▼
  EXECUTOR  (figuration/arioso_*; pure; deterministic — A008/A005)
  ┌───────────────────────────────────────────────────────────────────────────────────────┐
  │ render_body:  if _is_arioso(brief):  notes = render_arioso(spec, scoring, ...)  ◄ NEW    │
  │ render_arioso(spec, ...):                                                                 │
  │   frame = build_frame(spec, scoring, ...)                        (REUSE; per-bar key/reg) │
  │   head  = GestureSeed(spec.gait_variant.head_*)                  (REUSE reconstruction)   │
  │   rhythm = arioso_rhythm(spec.arioso_plan, span, metre, bl)      ◄ NEW (sustain/melisma/  │
  │                                                                      sigh per bar)         │
  │   mel_raw = arioso_fill(head, frame, rhythm, grid, spec)         ◄ NEW (sequence + hold + │
  │                                                                      melisma + appoggiatura│
  │                                                                      resolving DOWN, L025) │
  │   acc_raw = pulse_accompaniment(mel_raw, frame, grid, spec, scoring) ◄ NEW (bass+2 inner  │
  │                                                                      triad on half-pulse;  │
  │                                                                      each tone vetoed vs   │
  │                                                                      melody by find_pair_  │
  │                                                                      parallels; re-voice)  │
  │   raw = {0: mel, 1: inner_hi, 2: inner_lo, 3: bass}   (register-descending, L004)          │
  │   notes = spell_and_emit(raw, grid)   ── ONE spell, all 4 voices coordinated (REUSE)      │
  │   assert_in_range(notes, scoring, where=...)          ── single-exit born-in-compass net  │
  └───────────────────────────────────────────────────────────────────────────────────────┘
```

The arioso makes **only** the note surface (which notes, which values, which register). Harmony,
spelling, register frame, parallel vetoing, subject drawing, the spine and the close are the existing
law-checked layers.

---

## 4. The two new renderers

### 4.1 `arioso_rhythm` (cantabile rhythm, replaces `rhythm_plane`)
Per bar the planner-drawn `AriosoPlan.bar_class[i] ∈ {SUSTAIN, MELISMA, SIGH}` expands
deterministically to a duration list (via `music_math`, L005):
- **SUSTAIN** — one held value (half or dotted-half) then a filling value; the singing substance.
- **MELISMA** — a sustained onset then a short 16th/32nd burst over ≤1 beat, then rest-to-sustain;
  the decorative flourish (spun from the head's step intervals).
- **SIGH** — a strong-beat onset carrying an accented **appoggiatura** + its step-down resolution.
Sustained-value duration MUST dominate the burst duration across the span (the cantabile-shape
invariant; a busy uniform stream is REJECTED — §6). Deliberately drops the strong-beat-attack rule;
consonance moves to the accompaniment.

### 4.2 `arioso_fill` (cantabile pitch, replaces `fill_line`)
Sequences the subject-generator head cell from each bar's frame anchor (`frame.mel_base[i]`), holding
a chord tone for a SUSTAIN bar and spraying the head's step intervals for a MELISMA. For a **SIGH**
bar it places a non-chord-tone a **step above** a chord tone on the strong onset and resolves **down
by step** (R015) — explicitly, never `_nearest_chord_tone` (which would snap it away). Every pitch is
explicit octave via `key_pos_midi(local_key)(pos)` (L025, no proximity). Re-runs `assert_asymmetric`
(D006). The appoggiatura sounds against the bar's chord (the accompaniment strikes that chord), the
standard WTC treatment.

### 4.3 `pulse_accompaniment` (pulsing triad, replaces `derive_bass`)
Runs AFTER the melody is fully realised (so a melody note sounds over each pulse). Per **half-note
pulse** (`[bar_start, bar_start+1/2]` in 4/4): read the chord via `slot_at`/`chord_degrees_in_frame`;
seat the **bass** root low (`voice_base_pos`, target `FIGURATION_LOWER_TARGET_MIDI`) and two **inner**
chord tones (third, fifth) in explicit octaves strictly **below** the melody sounding there
(subordinate, L025); each tone vetoed against the melody window via `find_pair_parallels` (the L017
authority — not the legacy `_walk_parallel`); a tone that cannot clear **re-voices** to another chord
tone/octave. The final pulse's bass is pinned imperfect against the closing melody note
(`_seam_bass_position`). Emitted as raw tuples in voices 1 (upper inner), 2 (lower inner), 3 (bass) —
register-descending under voice 0 (L004).

---

## 5. Determinism (A005)
All RNG is in `PeriodicModel.build_spans` (`content_rng`): the subject-pair draw, the register
contour/offset, and the `AriosoPlan` (per-bar rhythm class, appoggiatura seats, voicing rank), stamped
on ONE `GaitVariant`+`AriosoPlan` shared across spans (the arioso, like a minuet, keeps one identity).
The executor reconstructs everything from primitive fields and draws no RNG. Verified by composing
twice with the same seed and diffing `(onset,pitch,duration,voice)` (E008: same-run, never a golden).

---

## 6. Falsifiable acceptance (E004/E007) — each new renderer ships reject fixtures
- **arioso_rhythm:** POS-musical — the span MIXES sustained (≥ quarter) and burst (16th/32nd) values
  AND sustained duration dominates; SIGH resolves DOWN a step. NEG-musical REJECT — a hand-built
  **uniform 16th stream** fails the cantabile-shape predicate; an appoggiatura that leaps away / rises
  fails the sigh assertion (R015).
- **pulse_accompaniment:** POS-musical — struck tones land on the half-note pulse, each is a chord
  tone of the grid, the whole band sits BELOW the melody at every common offset. NEG-musical REJECT —
  a hand-built accompaniment in parallel 5ths/8ves with the melody is caught by
  `find_pair_parallels`; a busier-than-pulse / above-melody band fails subordination.
- Each renderer: a determinism test (compose twice, identical) + a hard-fault-clean test (errors == [])
  in A minor. NEG-technical — a bass-led / mis-keyed arioso spec asserts loud before the grid is touched.

---

## 7. Roadmap (deferred, each an escalation from §2.3)
- **R1** `harmonic_rhythm: half_bar` — a half-bar figuration proto builder (two contiguous half-bar
  `_Proto`s per bar) + a two-degrees-per-bar progression, gated so all existing genres stay byte-identical.
- **R2** chromatic palette — applied dominants to non-V degrees (small planner move, no new chord type),
  then bII/aug6/dim7/7ths (new `_Proto` quality field + chord builder + extended spelling warrant).
- **R3** intermittent inner voices (thinned texture) once mix/notation handling of voice-gaps is verified.

---

## 8. Reuse map (exact call points)

(corrected 2026-09-15: the 2026-07-16 build-time map. Deleted with D3, `eef62753`: `_plan_circle_of_fifths_spine`,
`_circle_of_fifths_areas`/`_anchors`, `validate_periodic_continuous_invariants`, `cell_from_subject_pair`;
`plan_register_trajectory` went at `d4b59a4b` (2026-08-22). Moved: `_figuration_spans` →
`planner/figuration_span_plan.py:40` (`figuration_spans`); `build_frame` → `register/melody_skeleton.py:90`;
`key_pos_midi`/`voice_base_pos` → `register/skeleton.py:163/203`; `spell_and_emit` → `emission/emit.py:57`
(line numbers as of 2026-12-07);
`_seam_bass_position` → `gait/gait_bass.py:117` (deleted there at the N-voice parts core's K11, 2026-09-29: its only
callers were the gait's dead development span); `plan_harmonic_grid` lost `tonicise_key_seams` (§2.3). Of the
new modules below, `arioso_rhythm`/`arioso_fill`/`arioso_pulse_accompaniment` live in `src/surface/`;
`arioso_renderer.py` and `periodic_arioso.py` were deleted with D3.)

| Need | Reuse | Where |
|---|---|---|
| Continuous spine, one final PAC | `_plan_circle_of_fifths_spine` | periodic.py:289 |
| Descending-fifths key journey | `_circle_of_fifths_areas`/`_anchors` | periodic.py:84/102 |
| Body span tiling | `_figuration_spans` | figuration.py:134 |
| Plan gate | `validate_periodic_continuous_invariants` | plan_invariants.py:159 |
| Harmonic grid (+seam tonicise) | `plan_harmonic_grid(tonicise_key_seams=True)` | harmonic_planner.py:130 |
| Slow lingering harmony | `plan_figuration_progression(cycle=…)` | progression_planner.py:26 |
| Per-bar register frame | `build_frame` | melody_skeleton.py:99 |
| Explicit-octave pitch | `key_pos_midi` / `voice_base_pos` | _skeleton.py:110/151 |
| Mandatory head cell | `subject_source.generate` + `cell_from_subject_pair` | subject_source.py:42 / head_from_subject.py:64 |
| Global contour targets | `plan_register_trajectory` | melody_skeleton_contour.py:34 |
| Parallel veto (L017) | `find_pair_parallels` | piece_checker_parallels.py:74 |
| Spell all voices once | `spell_and_emit` | _emit.py:27 |
| Range net | `assert_in_range` | range_guard.py:14 |
| Seam-imperfect close | `_seam_bass_position` | gait_renderer_bass.py:116 |

New modules (M008 ≤80 SLOC each, unique basenames): `figuration/arioso_renderer.py` (facade +
`render_arioso`), `arioso_rhythm.py`, `arioso_fill.py`, `arioso_pulse_accompaniment.py`;
`composition_model/periodic_arioso.py` (the planner-side `draw_arioso_plan` + head bridge). New frozen
`AriosoPlan` dataclass on `FigurationSpec` (default `None` → every existing span byte-identical).
