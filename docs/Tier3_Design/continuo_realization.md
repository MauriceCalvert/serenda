# Tier3_Design — Continuo Realization as a Texture (single-companion form)

Status: DESIGN (E001 — full end-to-end design before code; E002 — interfaces frozen here).
No code in this document. This is the "separate document" deferred by
`line_engine_socket.md` §11 (basso continuo as a texture that consumes the socket).

This is a forward design (E008 — no byte-identity, no golden diff, no "sounds like the old
one" gate). Acceptance is the falsifiable checkers of §10.

**This revision supersedes the first draft** (commit 10a5661). An adversarial pre-mortem across
the real checker / scoring / spelling / notation code refuted the first draft's two framings —
"continuo is an `ACCOMPANY` primitive" and "continuo is a post-pass over finished Notes." Both
assumed an "untracked fill" the engine does not support. §2 records the invariants that forced
this rewrite; the musical decisions (register partition, bass-gated rest, footprint refuse,
legality) survive, re-homed onto a shape the engine can actually carry.

Owner subsystems unchanged: `HarmonicGrid`, `spell_and_emit` / `spell_lines`, `find_pair_parallels`
(the single L017 authority), `check_piece`, and the scoring layer. This document adds **one
co-emitting render path**, **one companion voicer**, **one narrow continuo-bass producer**, and
**one register/refuse rule** — all additive.

---

## 0. Verdict — continuo is a THREE-voice co-emitted texture; the RH is one subordinate voice

The standing 2-voice rule governs the two independent **lines** (soprano, bass). Continuo adds
**one subordinate companion voice** between them. Crucially: **the engine has no "untracked"
category.** Every emitted note is a scored, monophonic, co-spelled, all-pairs-checked voice
(§2). So this design does not pretend the RH is outside the voice system — it makes the third
voice **pass every gate** rather than hide from them.

- **soprano** — voice **0** (top register), a real line from the existing machinery.
- **continuo companion (RH)** — voice **1** (middle register), ONE monophonic inner line,
  subordinate: bass-gated to rest (§7), voice-led against **both** outer lines (§4). Not a
  chord, not "untracked."
- **continuo bass** — voice **2** (low register), from a **dedicated narrow-band producer** (§5),
  not "any bass idiom."

Voice indices are **register-ordered** (0 highest → 2 lowest) because the crossing check is
index-based (§2.5). All three lines are produced as **raw natural-midi** and handed to **one**
`spell_and_emit` together (§8), so chromatic spelling coordinates across them. The texture is
deterministic (A005) and engraved before the humanisation boundary.

**A chordal RH (2–3 note stacks) is deferred (§11).** The pre-mortem showed it is a genuine
N-voice texture that re-enters the deleted four-voice arioso territory and arms fill-internal
parallels plus the notation staff cap. The single companion is the safe, ear-first cut; it is
also exactly the follower/companion `line_engine_socket.md` originally named for continuo.

---

## 1. Root cause — the first draft mis-modelled the engine

The first draft treated the RH as fill that lived outside the voice system: an `ACCOMPANY`
primitive (which is melody-first and generates its own bass, so it cannot host an independent
placed bass) or a post-pass over finished Notes (which cannot join cross-voice spelling). Both
framings assumed the engine would let a "fill" escape the checker and scoring. It does not.

**Root cause (one sentence):** in this engine a "note" IS a scored voice, subject to the full
whole-piece vertical battery and cross-voice spelling — so continuo cannot be modelled as
anything less than a real, co-emitted, gate-passing voice, and the design must be built around
that, not around an "untracked" escape hatch.

---

## 2. The engine invariants this design obeys (the pre-mortem's confirmed constraints)

These are the hard facts the design is built on. Each was confirmed by independent re-reading of
the cited code.

**2.1 Every emitted voice must be SCORED.** The born-in-compass exit `assert_in_range` throws
"note is in unscored voice" for any note whose voice is absent from `scoring.assignments`
(`range_guard.py:~22`); the crossing pair-selector asserts `voice_bodies` has a body for every
voice present (`piece_checker_crossing.py:~100`). → The companion voice **must** be registered in
`Scoring` (assignments, body, compass, capabilities). There is no "untracked" voice.

**2.2 A voice must be MONOPHONIC.** `_split_by_voice` asserts each voice is monophonic
(`piece_checker_timeline.py:~21`). → An RH **chord cannot be one voice**; a chord is N voices.
The single companion has exactly one note at a time — this is why the thin form sidesteps the
entire problem.

**2.3 The WHOLE-PIECE vertical battery runs over ALL voice pairs.** `check_piece` runs
parallel-perfects, strong-beat dissonance (R015), exposed-seconds, and voice-crossing over
`_all_voice_pairs` (`piece_checker_applicator.py:~16,64`), and errors GATE the piece
(`driver_pipeline.py:~209`). → A "two-sided veto" is not enough on its own; the companion must be
clean against the same all-pairs walk the checker runs. With **one** companion voice the new
pairs are exactly (0,1) and (1,2) — there is no fill-internal pair (the chordal form's hazard).

**2.4 Consonance is defined; a strong-beat 4th/2nd/7th gates.** The consonant set excludes the
perfect fourth and all seconds/sevenths (`PIECE_CONSONANT_SEMITONE_CLASSES = {0,3,4,7,8,9}`,
`constants_piece.py:~18`). → The companion must be consonant with **both** outer lines on strong
beats, or model a genuine suspension that resolves down by step. Parallels and dissonance are
**independent** checks; clearing one does not clear the other.

**2.5 Voice-crossing is INDEX-based.** For a pair `(va < vb)`, crossed ⇔ `na.pitch < nb.pitch`
(`piece_checker_crossing.py:~67`) — it assumes the lower index is the higher-pitched line, and on
a single harpsichord all voices share one body so every pair is visited. → Indices **must**
descend by register: soprano 0, companion 1, bass 2. The continuo render path owns this indexing
(it re-labels the bass from its usual voice 1 to voice 2).

**2.6 Spelling is CROSS-VOICE and works on RAW lines.** `spell_lines` suppresses a raised leading
tone in one line when another line emits the natural pc in the same slot window (false-relation
avoidance, `grid_harmony_spelling.py:~140`), operating on raw natural-midi before concert
pitch. → The companion must be produced as **raw natural-midi** and spelled in the **same**
`spell_and_emit` call as soprano+bass; a pass over already-spelled Notes engraves false relations
and vetoes in the wrong representation.

**2.7 `candidate_voicings` synthesizes its own bass.** It computes and seats a bass at a fixed
target (`_ARIOSO_BASS_TARGET_MIDI = 43`), floors inner voices on static ranges, takes only a
melody *ceiling* as dynamic input, and does **no** parallel filtering — its caller keeps a
known-residual `cands[0]` fallback (`arioso_voicing.py:~21,100`). → It **cannot** be reused
verbatim to voice against a placed bass; the companion needs its own voicer (§4).

**2.8 Notation caps 2 native voices per staff.** `staff_assign` homes voices by median register
and asserts ≤2 native per staff (`staff_assign.py:~57`), grand-staff split at MIDDLE_C=60. → With
**one** companion (soprano+companion on the treble = 2, bass on the bass staff = 1) the cap holds.
A chordal RH would break it — another reason the chordal form is deferred.

**2.9 There is no first-class "bass idiom" registry.** The planner-selectable axis names the
UPPER-voice figure; the genuinely-wide low line lives in producers the idiom axis cannot see
(`constants_taxonomy.py` VALID_IDIOMS; the wide runner in `dialogue_model`). → "Each bass idiom
declares `min_band_width`, planner refuses" is unrealisable as stated; continuo ships its **own**
narrow bass producer instead (§5).

---

## 3. The texture — three raw lines, one spelling call

Continuo is a **co-emitting render path** (parity with `render_arioso` / `dialogue_notes`), NOT a
post-pass and NOT an `ACCOMPANY` entry. In one place it produces three raw natural-midi lines and
spells them together:

```
soprano_raw  (voice 0)  ── existing line machinery
bass_raw     (voice 2)  ── the narrow continuo-bass producer (§5)
companion_raw(voice 1)  ── the companion voicer (§4), reading bass_raw + soprano_raw
        │
        └── spell_and_emit(raw={0:soprano_raw, 1:companion_raw, 2:bass_raw}, grid)  # ONE call (2.6)
        └── assert_in_range (all three voices scored, 2.1)
        └── check_piece all-pairs battery must pass (2.3/2.4/2.5)
```

The soprano and bass are produced first (raw); the companion reads them (raw) and fills between.
Because everything is raw at this point, cross-voice spelling (2.6) and same-representation
vetoing (2.6) are both satisfied. The render path returns the span's/piece's spelled `Note` list
— the same `list[Note]` contract a composition model already consumes.

**Scoring.** The render path registers all three voices in `Scoring` (assignments/body/compass)
before emit (2.1), with the register-ordered indices of 2.5.

---

## 4. The companion voicer — one monophonic inner line, hard-vetoed both sides

A new voicer (NOT `candidate_voicings`, per 2.7) produces the companion as one line, per onset:

- **Floor** — the placed **bass** at that onset plus `clear_below` (2.7 fix: a per-onset bass
  floor, not a static range floor).
- **Ceiling** — the placed **soprano** at that onset minus `clear_above`.
- **Candidate set** — chord tones of the slot (from the `HarmonicGrid`) inside `[floor, ceiling]`.
- **Hard veto, no fallback** — a candidate is admissible only if it clears `find_pair_parallels`
  against **both** outer lines (0,1) and (1,2) **and** is consonant with both on strong beats (or
  a step-resolved suspension) (2.3/2.4). Selection among admissible candidates is by smoothness
  (nearest to the previous companion note). If **none** is admissible, the companion **rests** —
  never a `cands[0]` residual-parallel fallback (2.7). Resting is idiomatic here (§7), so the
  "no clean candidate" case degrades to silence, not to a fault.

Because the companion is a single voice, there is no fill-internal pair to police (the chordal
form's failure mode is absent by construction, 2.3).

The veto runs as a **whole-line** pass across rests (so a rest / re-entry seam is covered), not
merely per-gesture, matching how the existing inner-fill vets across rests.

---

## 5. The continuo bass — a dedicated narrow-band producer

Rather than gate "any bass idiom" (unrealisable, 2.9), continuo ships **one** bass producer the
planner selects directly, carrying its own declared register footprint (`min_band_width` /
band ceiling). It is a narrow, low, stepwise/functional line — the room above it is what the
companion fills. Selecting the continuo texture selects this producer; there is no compatibility
matrix over the upper-figure `idiom` axis (which does not name the bass, 2.9).

This makes "RH over any bass idiom" **false and abandoned**: continuo comes with its own bass.
The generality we keep is that the companion voicer reads the bass's *raw notes* — so a **future**
second narrow bass producer drops in without touching the voicer.

---

## 6. Register bands + "tight" refuse (single-line footprint)

The three bands are sourced from the scored voices' compass (available at emit; the register-band
"phantom dependency" concern was refuted — `scoring` carries the compass). The middle available
to the companion is `available_middle = sop_low − bass_high`.

The footprint is now a **single-line** footprint (no chord span):

```
min_footprint = clear_below + line_room + clear_above
REFUSE continuo iff  available_middle < min_footprint(setup)
```

- `clear_below` / `clear_above` — the anti-mud / melody-clear margins (named constants at the
  voicer's scope; ear-tuned; never one inlined global).
- `line_room` — a minimum vertical span for the companion to actually move (a static line is a
  negative-musical fixture, §10).
- `min_footprint(setup)` is actuator-parameterized: for a **distinct-timbre soloist** on top,
  `clear_above → ~0` (timbre keeps them distinct) so it is rarely tight; for a **single keyboard**
  the margin is real. The refuse is a **static** plan-time check per instrument (distinct from the
  dynamic rest of §7 — a momentary bass rise is a rest, not a refuse).

The graded full/thin/refuse density of the first draft applied to a **chord** thinning to fewer
notes; with a single companion it collapses to **sound-or-rest**. Density grading returns only
with the chordal form (§11).

---

## 7. Bass-gated rest — gesture-level, hysteresis

The companion **rests** when the bass rises to/near the companion floor, sounding only when the
bass is comfortably below. It reads the **raw** placed bass (2.6), so it is deterministic
(A005). The gate resolves over a **slot/gesture window with re-entry hysteresis**, never per-note
— per-note gating flickers as the bass wobbles around the threshold. This is what lets §5's bass
stay *prevailingly* low rather than hard-capped: the bass keeps its line; the companion yields.

---

## 8. Determinism & spelling

- All three lines are produced as **raw natural-midi** and spelled in **one** `spell_and_emit`
  (2.6) — cross-voice false-relation coordination and same-representation vetoing both hold.
- The companion voicer is pure: a function of the raw soprano, raw bass, grid, and frame — no RNG
  (A005), no render-time clock. Two engravings are byte-reproducible.
- The whole texture sits **before** the humanisation boundary; the one sanctioned RNG (the
  performance pass) is downstream and untouched.

---

## 9. Scope boundaries — what stays outside

- **Thematic-object generation** (`subject_generator.generate`) — upstream of every voice; feeds
  the soprano its fragments.
- **The soprano and bass line engines** — the companion consumes their raw output; it does not
  co-optimise them. (The bass producer of §5 is the one new line engine.)

---

## 10. Tests & acceptance (E003/E004)

Falsifiable checkers, specced before code (E003); the E004 quartet each; every validator ships a
fixture it must reject. Tests run at the gate (E009), not between edits.

1. **Scored & monophonic** — the companion is registered in `Scoring` and is monophonic; negative:
   an unscored companion note **raises** `assert_in_range`; a two-note "companion chord" **raises**
   `_split_by_voice` (proving the single-voice invariant, 2.1/2.2).
2. **Whole-piece all-pairs clean** — the emitted 3-voice piece passes `check_piece`
   (parallels over (0,1)/(1,2), R015 dissonance, exposed-seconds, crossing) with **zero** ERRORs;
   negative: a companion that parallels the soprano, one that parallels the bass, and one that
   sits a strong-beat 4th above the bass each **raise** (2.3/2.4).
3. **No crossing under register-ordered indices** — soprano 0 > companion 1 > bass 2 in pitch at
   every onset; negative: a mis-indexed bass (voice 1) makes the crossing check flag the whole
   piece (proving 2.5).
4. **Co-spelled, no false relation** — a bar with a raised degree spells the companion coherently
   with the outer lines (one `spell_and_emit`); negative: spelling the companion separately (post-
   pass) produces a false relation the co-spell fixture does **not** (proving 2.6).
5. **Bass-gate rest, no flicker** — a rising-bass fixture: the companion rests through the climb
   and re-enters at a stable low point; a wobbling-bass fixture does **not** stutter per beat
   (§7).
6. **Static refuse** — a tight-layout fixture (`available_middle < min_footprint`): the planner
   **refuses** continuo and does not emit a squeezed line (§6).
7. **Narrow bass legality** — the continuo texture selects its dedicated narrow bass producer; a
   recipe that tries to pair it with a wide low line **refuses** at construction (§5/2.9).
8. **Determinism** — two engravings are identical (A005).

Negative-musical fixtures reject a static (non-moving) companion and a companion that never rests
under a rising bass (E004).

---

## 11. Deferred — the chordal (N-voice) form, eyes open

A 2–3 note RH realization is a genuine N-voice texture and is deferred until the single companion
is auditioned. Owning its full cost up front:

- It is **N monophonic inner voices** (2.2), so it arms **fill-internal** parallel pairs (2.3) and
  needs genuine internal voice-leading, not block chords.
- It must stay **≤2 native voices per staff** (2.8) — so at most one added treble voice beside the
  soprano and one added bass-staff voice; a full triad on the treble is refused by notation.
- Density grading (full/thin) returns here (§6).
- It re-enters the four-voice arioso territory that was deleted for cause — build it only if the
  ear demands the fuller sound, and only on top of the single-companion machinery proven first.

## 12. Also deferred

- **Per-slot adaptive middle seating** beyond the per-onset floor/ceiling of §4.
- **Figured-bass literals** — harmony is read from the `HarmonicGrid`, not written figures.
- **A second narrow bass producer** — the voicer already reads raw bass notes, so it drops in
  without change (§5).
