# Tier3_Design — Continuo Realization as a Texture (single-companion form)

Status: BUILT 2026-07-17, UNWIRED (corrected 2026-09-15). §3 items 1-2 exist (`60fecbe6`):
`ACCOMPANY["continuo_realize"]` (`src/surface/surface_continuo.py`, registered at `surface_accompany.py:68`),
the §4 companion (`surface_companion.py`) and `register_layout["continuo"]` (`surface_frame.py:94`), with
`tests/surface_continuo_test.py`. Item 3 never landed: no genre selects `accompaniment: continuo_realize`
(the one genre `surface:` block, `data/genres/essercizio.yaml`, selects `beat_bass`), so no genre reaches the
texture. `continuo_realize` reads neither a head nor an `AriosoPlan`, and since #0372 the dispatch no longer
demands them on its behalf — what a continuo recipe still needs is a LEAD. `voice_led_cantabile` reads an
`AriosoPlan` that no planner draws; the head deployments in `surface_deploy.DEPLOY` (`sequence_head` and its
variants, live in the essercizio since 2026-10-09) take a head the periodic planner draws (2026-12-07 note).
File:line anchors
below are the 2026-07-17 pin (`figuration/_emit.py` is now `src/emission/emit.py`; `_skeleton.py` is
`src/register/skeleton.py`). Originally: DESIGN, BUILD-READY (E001 — full end-to-end design before code;
E002 — interfaces frozen here). No code in this document. This is the "separate document" deferred by
`line_engine_socket.md` §11.

Forward design (E008 — no byte-identity, no golden diff). Acceptance is the falsifiable checkers
of §10.

**Revision history.** Draft 1 (superseded): "continuo is an `ACCOMPANY` primitive." Draft 2
(superseded): "continuo is a post-pass over finished Notes." An adversarial pre-mortem killed both
(no "untracked fill" exists; a post-pass cannot co-spell). This draft is grounded in an
**API-discovery pass** (workflow `we92hotsz`) that pinned all nine §2 invariants to source (0
refuted) and found the **cleanest home is, in fact, an `ACCOMPANY` producer after all** — §1
explains why that reverses draft 1's rejection rather than repeating its error.

---

## 0. Verdict — a 3-voice surface texture: soprano lead + one companion + a narrow bass, co-emitted

Continuo is a **three-voice `render_surface` texture**. The engine has no "untracked" category —
every note is a scored, monophonic, co-spelled, all-pairs-checked voice (§2) — so the design makes
the third voice **pass every gate** rather than hide from it.

- **soprano** — voice **0** (top), the `render_surface` lead (a subject-generator cantabile).
- **continuo companion (RH)** — voice **1** (middle), ONE monophonic inner line, subordinate:
  bass-gated to rest (§7), hard-vetoed against **both** outer lines (§4). Not a chord.
- **continuo bass** — voice **2** (low), a narrow root bass mirroring `bass_line`
  (`surface_accompany.py:31`).

Both lower voices are produced by **one new `ACCOMPANY` producer** returning `{1: companion,
2: bass}`; `render_surface` deploys the lead and **co-spells all three in one `spell_and_emit`**
(`surface_render.py:74`) — the co-emit requirement is met by existing machinery. Voice indices are
**register-ordered** (0>1>2) because the crossing check is index-based (§2.5). Deterministic
(A005); engraved before the humanisation boundary. The chordal N-voice RH is deferred (§11).

---

## 1. Why the home is an `ACCOMPANY` producer (and why that is not draft 1's error)

Draft 1 was rejected because `pulse_accompaniment` is **melody-first and generates its own bass**,
so it cannot host a bass produced **independently** by a separate line engine — fatal for the
then-goal "RH over any bass idiom." That goal is **abandoned** (the pre-mortem showed there is no
enumerable bass-idiom registry, and `arpeggio` names the *upper* figure, not the bass, §2.9). Once
abandoned, the picture inverts:

- The continuo producer **owns both lower voices** — it makes a narrow bass *and* a companion above
  it. "Melody-first, makes its own bass" is now exactly right.
- `render_surface` **already co-spells** the lead + all lower voices in one `spell_and_emit`
  (`surface_render.py:69-77`) — the hard requirement of §2.6, for free.
- `ACCOMPANY` **is** the first-class, planner-selectable lower-voice registry (`ACCOMPANY: dict`,
  `surface_accompany.py:84`); `bass_line` (`:31`) already proves a narrow root-bass producer, and
  `two_voice` (`surface_frame.py:44`) proves the register-layout shape.

So continuo is **not a new render path and not a new composition-model branch** — it is one new
`ACCOMPANY` producer + one new `register_layout` entry + a genre YAML `surface:` block, routed
through the existing `render_surface` (reached by `brief.surface is not None`, `periodic.py:563`).
This is the surface algebra delivering its "sub-genre in minutes" promise (A007/A001/A003).

---

## 2. The engine invariants this design obeys (pinned by `we92hotsz`, 0 refuted)

**2.1 Every emitted voice must be SCORED.** `assert_in_range(*, notes, scoring, where)`
(`range_guard.py:14`, keyword-only) throws "is in unscored voice" for any note whose voice is not
in `scoring.assignments` (`:22`); the crossing selector asserts `voice_bodies` covers every voice
(`piece_checker_crossing.py:100`). → All three voices are registered via `keyboard_scoring(...,
voice_count=3)` (`driver_scoring.py:49`; `voice_count` 2/3/4 is allowed, `brief_resolver_genre.py:146`).
*(K1: `keyboard_scoring` is gone; the three voices are the three parts of a 3-part keyboard formation
binding -- the `harpsichord3` consort, formation `keyboard_3_rh` -- scored by
`driver_scoring.scoring_from_formation`. The consort-less default binding is two parts only.)*
*(K9a: the crossing selector is the checker's pair input, `checker.pair_scope`; the final gate's
formation scope asserts every sounding voice rides one of the formation's bodies.)*

**2.2 A voice must be MONOPHONIC.** `_split_by_voice` asserts non-overlap within a voice
(`theory/voice_line.py`, which it delegates to; the one tolerated simultaneity is an equal-duration
double-stop, read as its lowest member). → A chord cannot be one voice; the single companion is one note
at a time. (This is why the thin form sidesteps the whole problem.)

**2.3 The whole-piece vertical battery runs over all voice pairs — but severity varies, and there
is no hard reject.** Parallels use the default all-pairs selector (`piece_checker_parallels.py:100`
via `_all_voice_pairs`, `applicator.py:16`); strong-beat dissonance
(`piece_checker_dissonance.py:38`) and exposed-seconds (`piece_checker_exposed_seconds.py:73`) roll
their own all-pairs loops; crossing uses the shared-body selector (`crossing.py:96`), which on one
harpsichord (all voices one body) visits every pair anyway. **Severities:** `parallel_perfect` =
WARNING (an ERROR at the 2026-07-17 pin; demoted 2026-08-28, ruled 2026-09-15, #0396); `voice_crossing` and `exposed_second` = WARNING (never gate); `unprepared_dissonance` =
ERROR **only inside a cadence-named section**, else WARNING. `_gate_and_score`
(`driver_pipeline.py:209`) merely COUNTS errors into a dashboard scorer; `compose()` returns the
piece regardless. **Acceptance = zero errors is enforced AT SOURCE** (the producer calls
`find_pair_parallels` before emitting) and by the entry-planner ranking
(`entry_planner_build.py:227`), not a reject branch. → The companion must be clean at source; the
checker is the backstop.

**2.4 Consonance is defined; strong-beat 4th/2nd/7th gates.** `PIECE_CONSONANT_SEMITONE_CLASSES =
{0,3,4,7,8,9}` (`constants_piece.py:18`) excludes the 4th (5), all 2nds/7ths, the tritone. A
strong beat is `is_strong_beat_onset` (`theory/metre.py:47`); a dissonance is excused only if
`resolves_down_by_step` (a real suspension, `piece_checker_dissonance.py:168`). Parallels and
dissonance are **independent** checks. → The companion is consonant with **both** outer lines on
strong beats, or a step-resolved suspension.

**2.5 Voice-crossing is INDEX-based.** For pair `(va<vb)`, crossed ⇔ `na.pitch < nb.pitch`
(`piece_checker_crossing.py:67`), for ≥ half a bar; the driver passes `voice_bodies`
(`driver_pipeline.py:215`) so shared-body pairs are all visited. → Indices **must** descend by
register: soprano 0 > companion 1 > bass 2. `render_surface` already seats accompaniment below the
lead (voice 0), so 0-is-top holds natively; the register layout (§6) orders 1 above 2. (Crossing is
only a WARNING per 2.3, but it is a real fault the hard veto and register bands prevent.)
*(K9a: the final gate orients each same-body pair by the body's order, `BodySpec.order`, and passes
the formation's pair scope in place of `voice_bodies` (`checker.pair_scope.formation_scope`,
`nvoice_parts.md` S10.6 items 85-86); at every keyboard formation the body's order is the part
index order, so the rule above reads the same. The ≥ half a bar threshold has been 0 since
2026-08-22.)*

**2.6 Spelling is CROSS-VOICE, on RAW lines.** `spell_lines` (`grid_harmony_spelling.py:115`)
suppresses a raised leading tone in one line when another emits the natural pc in the same slot
(false-relation avoidance, `:140-160`). `spell_and_emit` (`figuration/_emit.py:27`) takes
`RawVoices = dict[int, list[RawNote]]` (`:24`) and returns `list[Note]`. → Because `render_surface`
hands all three raw lines to one `spell_and_emit` (`surface_render.py:74`), co-spelling is
satisfied; the companion is produced as **raw natural-midi**, never post-spelled.

**2.7 `candidate_voicings` cannot be reused verbatim.** It synthesizes its own bass at
`_ARIOSO_BASS_TARGET_MIDI = 43` (`arioso_voicing.py:21,107`), floors inner voices on static ranges
(`:112,117`), returns a fixed 3-tuple (`:121`), and does **no** parallel filtering — its caller
keeps a `cands[0]` residual fallback (`arioso_pulse_accompaniment.py:99`). → The companion needs its own
voicer (§4). Reusable helpers: `chord_tone_degrees` (`:24`), `_seat_degree` (`:43`),
`key_pos_midi`/`PosMidi` (`_skeleton.py`).

**2.8 Notation caps 2 native voices per staff.** `_numbering` asserts ≤2 native voice-indices per
staff (`staff_assign.py:63`); home is by the **median** of a voice's midis vs split=`MIDDLE_C=60` (a texture
preset's is planned from S1.0 C20, prelude_voices.md §4.10)
(`staff_excursion.py:46`, `constants_notation.py:23`); a keyboard body forces the grand staff
(`staff_layout.py:31`). → 3 voices split 2+1 across the staves and **never** trip the ≤2 cap; the
cap counts distinct voice-indices, so keeping the companion to one index is the guarantee. (A
chordal RH would trip it — deferred, §11.)

**2.9 No bass-idiom registry; the bass is an `ACCOMPANY` producer.** The `bass_idiom` brief string
was a dead-end (hardcoded `in ('none','pedal_leap')`, fortspinnung-only; retired 2026-09-15). The real selectable
lower-voice registry is `ACCOMPANY`. → The continuo bass is produced inside the continuo `ACCOMPANY`
producer (mirroring `bass_line`), selected by the genre YAML `accompaniment` key. No new brief
field.

---

## 3. The build surface — three additive table entries + a YAML

1. **`register_layout["continuo"]`** (`surface_frame.py`) — `acc_voices=(1,2)`, mirroring
   `two_voice` (`:44`) for the bass seat (voice 2 in its planning/tessitura band, low), plus a
   **middle companion band** for voice 1 bounded below by the bass band and above by the lead's
   singing band. The band narrowness of the bass is a `ranges` (soft seating) property here, not a
   `Scoring` field (§2.9/scoring: `Scoring` has no band; hard compass is the Instrument's
   `sounding_low/high`, `domain_instrument.py:22`).
2. **`ACCOMPANY["continuo_realize"]`** (`surface_accompany.py`) — signature per the `Accompany`
   type `(*, lead, span, frame, grid, ranges, voicer)`; returns `{2: bass_raw, 1: companion_raw}`.
   The bass mirrors `bass_line` (the bar chord's root, seated in the low band). The companion is
   the §4 voicer, **hard-vetoing at source** with `find_pair_parallels` against BOTH the `lead` and
   the just-made bass — because `render_surface` only WARNS on residual parallels
   (`surface_render.py:80`), it never rejects; prevention is the producer's job (as
   `figuration_walk_line._first_legal_bass` already does) [2026-09-29: the walking line's `_first_legal_bass`
   did so until the N-voice parts core's K11 deleted it; it had no production caller].
3. **A genre YAML `surface:` block** naming `register: continuo`, `accompaniment: continuo_realize`,
   `deployment: voice_led_cantabile` (the singing soprano), plus `rhythm`/`voicing`. Selecting the
   texture is a data edit (A003); no new brief field, no `bass_idiom` edit, no `periodic.py` branch.

`keyboard_scoring(voice_count=3)` (K1: `scoring_from_formation` over a 3-part keyboard binding, §2.1)
registers voices 0/1/2 in the formation's part order, the foundation last (the rank `preferences` it
carried were deleted at the parts core's K12). `render_surface` does the rest: deploy lead → producer makes companion+bass →
`assert_lead_in_band` + `assert_accompaniment_chord_tones` → one `spell_and_emit` →
`assert_in_range`.

---

## 4. The companion voicer — one monophonic line, hard-vetoed both sides, no fallback

Inside `continuo_realize`, per onset:

- **Floor** = the just-made bass at that onset + `clear_below`. **Ceiling** = the `lead` at that
  onset − `clear_above` (both dynamic, per-onset — the fix to §2.7's static floors).
- **Candidates** = slot chord tones (`slot_at` → `chord_tone_degrees`, `grid_harmony.py:71` /
  `arioso_voicing.py:24`) inside `[floor, ceiling]`, in raw natural-midi.
- **Hard gate, no fallback** — admissible iff it clears `find_pair_parallels` against lead (0,1)
  AND bass (1,2) AND is consonant with both on strong beats (`is_strong_beat_onset`) or is a
  step-resolved suspension (§2.4). Choose the smoothest admissible (nearest the previous companion
  note). If **none** is admissible, the companion **rests** — never `cands[0]` (§2.7). Rest is
  idiomatic (§7), so "no clean candidate" degrades to silence, not a fault.

One voice ⇒ no fill-internal pair to police (the chordal form's hazard is absent, §2.3). The veto
runs as a whole-line pass across rests (re-entry seams covered), not per-gesture.

---

## 5. The continuo bass — a narrow root producer (mirrors `bass_line`)

The bass voice (2) is the bar chord's root, seated low in the register layout's bass band —
`bass_line` (`surface_accompany.py:31`) is the template. It is produced first inside
`continuo_realize` so the companion (§4) can floor on it. "RH over any bass idiom" is **abandoned**:
the producer owns the bass. The generality kept is that the companion voicer reads the bass's raw
notes, so a future richer narrow bass drops in without touching the voicer.

---

## 6. Register bands + "tight" refuse (single-line footprint)

Bands come from the `continuo` register layout's `ranges` (soft seating) atop the Instrument
compass (hard gate, via `Scoring.voice_compass()`, `domain_scoring.py:38`). Available middle =
`lead_low − bass_high`. Single-line footprint (no chord span):

```
min_footprint = clear_below + line_room + clear_above     # three named constants at voicer scope
REFUSE continuo iff  available_middle < min_footprint(setup)
```

`min_footprint(setup)` is actuator-parameterized: a **distinct-timbre soloist** on top makes
`clear_above → ~0` (rarely tight); a **single keyboard** keeps it real. The refuse is a **static**
plan-time check (distinct from §7's dynamic rest — a momentary bass rise is a rest, not a refuse).
Density grading (full/thin) returns only with the chordal form (§11); here it is sound-or-rest.

---

## 7. Bass-gated rest — gesture-level, hysteresis

The companion **rests** when the bass rises to/near the companion floor, sounding only when the
bass is comfortably below. It reads the raw bass (deterministic, A005). The gate resolves over a
**slot/gesture window with re-entry hysteresis**, never per-note (per-note flickers). This lets the
bass stay *prevailingly* low rather than hard-capped: the bass keeps its line; the companion yields.

---

## 8. Determinism & spelling

`render_surface` co-spells all three raw lines in one `spell_and_emit` (`surface_render.py:74`;
§2.6), so cross-voice false-relation coordination and same-representation vetoing both hold. The
companion voicer is pure (no RNG, A005). The texture sits before the humanisation boundary.

---

## 9. Scope boundaries

- **Thematic-object generation** (`subject_generator.generate`) — upstream; feeds the soprano lead.
- **The soprano lead** is `render_surface`'s deployment (`voice_led_cantabile`); continuo adds only
  the two lower voices.

---

## 10. Tests & acceptance (E003/E004)

Falsifiable checkers, specced before code; each ships a fixture it must reject; run at the gate
(E009).

1. **Scored & monophonic** — the piece registers voices 0/1/2; negative: an unscored companion note
   **raises** `assert_in_range`; a 2-note companion **raises** `_split_by_voice` (2.1/2.2).
2. **At-source parallel clean** — `find_pair_parallels(companion, lead)` and `(companion, bass)`
   are empty after the producer runs; the whole piece has **zero** `parallel_perfect` (a WARNING
   kind since 2026-08-28, #0396: E010 does not enforce this zero, this checker does, 2.3); negatives: a companion paralleling the lead, and one paralleling the bass, each
   **raise** in the producer's own veto.
3. **Strong-beat consonance** — no `unprepared_dissonance` in a cadence section; negative: a
   companion sitting a strong-beat 4th above the bass in a cadence span is rejected/rested (2.4).
4. **Register-ordered, no crossing** — soprano 0 > companion 1 > bass 2 in pitch at every onset;
   negative: a companion seated below the bass produces a `voice_crossing` the fixture asserts (2.5).
5. **Co-spelled** — a raised-degree bar spells the companion coherently via the single
   `spell_and_emit`; negative: a hand-spelled companion produces a false relation the co-spell does
   not (2.6).
6. **Bass-gate rest, no flicker** — rising-bass fixture: the companion rests through the climb and
   re-enters at a stable low point; a wobbling-bass fixture does not stutter per beat (§7).
7. **Static refuse** — a tight-layout fixture (`available_middle < min_footprint`): the planner
   refuses continuo, no squeezed line (§6).
8. **Notation 2+1** — the 3-voice piece assigns 2 voices to one staff, 1 to the other, passing the
   ≤2 cap (`_numbering`); negative fixture proves a 3rd treble voice-index would raise (2.8).
9. **Determinism** — two engravings identical (A005).

Negative-musical fixtures reject a static (non-moving) companion and one that never rests under a
rising bass (E004).

---

## 11. Deferred — the chordal (N-voice) form, eyes open

A 2–3 note RH is N monophonic inner voices (2.2), arming **fill-internal** parallels (2.3),
needing genuine internal voice-leading, and bounded by the ≤2-voices-per-staff cap (2.8, so at most
one added treble voice-index beside the soprano). Density grading returns here (§6). It re-enters
the deleted four-voice arioso territory — build only if the ear demands the fuller sound, atop the
single-companion machinery proven first.

## 12. Also deferred

- **Per-slot adaptive middle seating** beyond §4's per-onset floor/ceiling.
- **Figured-bass literals** — harmony read from the `HarmonicGrid`, not written figures.
- **A richer narrow bass** — the voicer reads raw bass notes, so it drops in unchanged (§5).
