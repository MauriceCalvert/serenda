# Tier3_Design — Continuo Realization as a Texture

Status: DESIGN (E001 — full end-to-end design before code; E002 — interfaces frozen here).
No code in this document. This is the "separate document" deferred by
`line_engine_socket.md` §11 (basso continuo as a texture that consumes the socket).

This is a forward design (E008 — no byte-identity, no golden diff, no "sounds like the
old one" gate). Acceptance is the falsifiable checkers of §9, not a comparison with any
prior output.

Owner subsystems unchanged: the surface algebra (`src/surface/`), the line-engine socket
(`src/realizer/`), `HarmonicGrid`, `spell_and_emit`, and `find_pair_parallels` (the single
L017/D013 authority). This document adds **one accompaniment primitive**, **one register
layout**, and **one planner legality rule** — all additive.

---

## 0. Verdict — continuo is a SURFACE over two tracked voices, not a third voice

Under the standing 2-voice ontology (soprano + bass are the only tracked lines; a chord is
one harmonic gesture, not N voices), a basso-continuo texture is:

- **soprano** — voice 0, a tracked line (a runner, or a fixed external soloist).
- **continuo bass (LH)** — voice 1, a tracked line; *any narrow-band low bass idiom* selected
  through the line-engine socket. Nothing new; walking bass is one legal choice among many.
- **RH realization** — **untracked chordal fill** seated in the middle band. It is an
  `ACCOMPANY` surface primitive (`surface_algebra.md` S4.4), a **sibling of `pulsing_triad`**
  (`surface_accompany.py:42`), *not* a voice and *not* a line-engine companion.

The RH realization is a pure function of `(HarmonicGrid, placed[bass], placed[soprano])` — the
figured bass **determines** the realization, silences included. It is deterministic and
engraved (A005/A008): two engravings of the same piece are byte-reproducible; only the
humanisation pass past the engraving boundary may differ.

**This is the historically exact texture, not a compromise.** A solo/trio sonata *is* two
contrapuntal lines with a realized middle. The fullness comes from a **surface**, never from a
third tracked line — which is precisely why it does not reintroduce the excised four-voice
arioso texture (`harpsichord4`, deleted).

**Relation to `line_engine_socket.md`.** The socket doc (§0, §11) frames continuo as a
monophonic *follower* under `placed[upper] = soloist`. That is the **thin, "2.5-voice"
reading** — a single inner line. This document specifies the **full** engraved realization: a
multi-voice chordal `ACCOMPANY` surface. The two are the low- and high-density ends of one
axis (§7); the socket follower remains valid for the 2.5-voice case and is not superseded.

---

## 1. Root cause — why continuo is a surface, and where it already half-exists

The composer's fullness so far came either from tracked voices (the excised four-voice arioso)
or from a single companion line (the socket follower). Neither is a figured-bass realization:
the first is too many *voices*, the second too few *notes*. The realization is a **vertical
stack of chord tones re-struck under a lead, seated in a register window, voice-led against the
lines already placed** — which is exactly the `ACCOMPANY` family's job.

That family already ships one member that is **90 % of a rhythmic continuo**: `pulsing_triad`
(`surface_accompany.py:21`) — "the three lower voices as a parallel-clean triad struck on each
metrical pulse," each bar's voicing the first the `find_pair_parallels` veto clears. It is
merely seated *below* an arioso melody rather than *between* two outer voices. The file comment
already reserves the slot: *"A companion ... and a walking_bass are the next entries (S7.4)."*
The realization is one more entry beside them.

**Root cause (one sentence):** there is no `ACCOMPANY` primitive that seats a chord *between*
two placed outer voices, vetoes against **both**, and gates itself to rest when the bass rises
— so continuo cannot be expressed even though every ingredient exists.

---

## 2. The three-band register layout

The bands come from **one place** — the `register_layout` family (`surface_frame.py:42`), which
produces a `SurfaceFrame` carrying `ranges: dict[int, tuple[int,int]]` per voice. A new entry
`continuo` (the "two-voice / trio register" deferred at `surface_frame.py:8`, S7.4) partitions
the instrument's compass into three non-overlapping bands:

```
                        ┌───────────────── instrument compass ceiling
   soprano band   [sop_low , sop_high]        voice 0 (singing band)
   ─── sop_low ──────────────────────────  ← upper bound of the middle
   RH continuo    [rh_low  , rh_high ]        untracked fill (acc voices)
   ─── bass_high ────────────────────────  ← lower bound of the middle
   bass band      [bass_low, bass_high]       voice 1 (low band, capped)
                        └───────────────── instrument compass floor
```

The middle band available to the RH is `[bass_high, sop_low]` — **defined by the bottom of the
soprano and the top of the bass** (the operator's framing).

**The partition is a planner decision, delivered by the frame — never a message between
renderers.** The bass idiom reads `ranges[1]` and fills it exactly as it fills any window; it
never learns *why* its ceiling is capped. Every line reads its own band from the frame. A
renderer→renderer coupling (the RH reaching into the bass) is forbidden (A006/A009); a
planner→bass coupling through the frame is correct and is the whole mechanism.

**One bound decision, not two knobs.** Selecting the continuo *texture* selects the continuo
*register layout*. The planner cannot land in the incoherent state "RH continuo requested, bass
still in a high 2-voice band with no room above it," because the texture choice and the register
partition are one recipe selection.

---

## 3. Bass-idiom legality — continuo requires a narrow-band bass

RH continuo is idiomatic only over a **narrow, low-ambitus** bass (stepwise / functional /
walking / sustained). An **arpeggiated** bass is excluded — not because it *might* rise, but
because it is **intrinsically wide**: it needs an octave-plus to be itself. Cramp it into the
low band and it is no longer arpeggiated; leave it wide and there is no middle band for the RH,
so the realization never sounds and there is no continuo texture at all.

**Encoded as a property, not an allow-list (A001/A003).** Each bass idiom declares the band
width it needs to stay in character (`min_band_width`); the continuo layout declares the maximum
bass band it can leave (`max_bass_band`, the residual after reserving the RH minimum footprint of
§5). The pairing is **illegal** when `idiom.min_band_width > layout.max_bass_band`:

- the planner **never generates** the illegal pairing; and
- a hand-authored recipe that declares it **throws at construction** with a named message
  (surface-contract style, `surface_contract.py`), never a silent re-seat.

No degrading fallback (fallback is a sin): an incompatible request is an error at source, not an
accommodation.

---

## 4. The RH is bass-gated — it rests, gesture-wise, when the bass rises

The RH realization is **not a fixed chord grid**. It reads `placed[bass]` and **rests when the
bass rises to or near the RH floor**, sounding a chord on a metrical pulse only when the bass is
comfortably below it. This is the socket's `intensity: tacet` applied per-slot — deterministic
(it reads the already-placed bass; no RNG, A005), engraved.

This is what lets §3's narrow-band constraint stay **soft**: the bass is not hard-capped to
*never* cross up (which would fight its character); it keeps its line, and the RH yields. The RH
is the flexible party. The bass need only be *prevailingly* low.

**Gate at the gesture/slot level, with hysteresis — never per-beat.** Naive per-note gating
flickers (chord / rest / chord / rest as the bass wobbles around the threshold). Real continuo
drops out for a whole gesture when the bass climbs and re-enters at a stable low point.
Therefore the sound-vs-rest decision resolves over a **slot or gesture window**, with a
re-entry hysteresis, not instantaneously. This is the line between "idiomatic continuo" and
"chord machine with holes in it" and is a first-class acceptance property (§9).

---

## 5. "Tight" — the refuse threshold is a footprint, not a magic number

The RH continuo has a **minimum footprint**, three stacked requirements (three named constants
at the primitive's scope, each musically justified and ear-tuned — never one inlined global,
per the constants rule):

| term          | requirement                                             | ≈ semitones |
|---------------|---------------------------------------------------------|-------------|
| `min_chord_span` | a believable realization is ≥3 notes, close-voiced 6th–octave | 8–12 |
| `clear_below`    | the stack must not sit on the bass (same-timbre mud), ≥ a third | 3–4 |
| `clear_above`    | stay clear under the melody so the tune reads, ≥ a tone/third   | 2–3 |

`min_footprint = min_chord_span + clear_below + clear_above` ≈ **13–19 st**.

**"Tight" is a STATIC band-geometry check, made at plan time, per instrument:**

```
available_middle = sop_low − bass_high        # from the register layout
REFUSE continuo iff  available_middle < min_footprint(setup)
```

- **comfortable** — `available_middle ≥ ~19 st` (an octave and a half): full realization.
- **thin** — `min_footprint ≤ available_middle < comfortable`: thin the realization (§6).
- **refuse** — `available_middle < min_footprint`: no continuo for this instrument/tessitura.

**Keep the static refuse distinct from the dynamic rest (§4).** A momentary bass rise is *not*
"tight" — it is a rest. A genuinely cramped *layout* is a refuse. Do not let a transient squeeze
trigger a refuse, nor let a cramped layout pass because "the RH can just rest a lot."

**`min_footprint` is parameterized by the actuator — which is why there is no single number:**

- **distinct-timbre soloist on top** (violin over harpsichord continuo): `clear_above → ~0` —
  the RH may overlap the melody's register because timbre keeps them distinct. Effectively never
  tight.
- **single keyboard**: `clear_above` is real (same timbre) *and* a hand-span ceiling caps the RH
  from above. Tight is common.

So the threshold is `min_footprint(setup)`, not a constant — the "instrument/actuator" is what
sets the `clear_above` term and whether a hand-span cap applies.

---

## 6. Graded density — full / thin / refuse (not binary)

Between *comfortable* and *minimum*, the primitive **thins** the realization rather than
refusing: a 3-note stack drops to a 6th, or to a single supporting tenth above the bass. This is
**idiomatic** continuo (players thin their chords in tight tessitura), a legitimate
geometry-keyed voicing choice resolved deterministically — **not** a degrading fallback, so it
is law-clean. Refuse applies only below the 2-note floor. The density is thus a pure function of
`available_middle`, decided at plan time and fixed in the engraving.

---

## 7. The density axis — one family, two arities

| framing              | arity      | home                                             |
|----------------------|------------|--------------------------------------------------|
| "2.5-voice" one line | monophonic | socket `Companion` — `echo_follower`             |
| full continuo (chord)| multi-voice| surface `ACCOMPANY` — `continuo_realization`     |

Same conceptual object (untracked fill determined by the harmony + placed voices); the density
knob is *how many lower voices the surface emits*. The socket follower (`realize_follower.py`)
serves the thin end and is unchanged; this document builds the chordal end.

---

## 8. The contract — the new `ACCOMPANY` primitive

`continuo_realization` joins the `ACCOMPANY` table (`surface_accompany.py:42`) beside
`pulsing_triad`, reusing its voicing spine (`candidate_voicings`, `find_pair_parallels`-clean per
slot). The one **additive** shape change over `pulsing_triad`:

- it takes the **placed bass** as an input (today `pulsing_triad` sees only the `lead`), so it can
  (a) seat above it in the middle band, (b) veto against it, and (c) read it for the §4 gate.

**Veto against BOTH outer voices.** `introduced_parallels` (`surface_contract.py:47`) today
checks the fill against the lead only. Continuo fill sits between soprano *and* bass and must
clear parallels against **both**: extend the check to also run the fill against `placed[bass]`.
The single L017 authority (`find_pair_parallels`) is unchanged; only its call sites grow. The
chord-tone contract (`assert_accompaniment_chord_tones`, `surface_contract.py:33`) already covers
"every fill tone is a chord tone of its slot" and is reused verbatim.

**No new line engine.** The bass is an existing socket line; the RH is a surface primitive. The
only new *code* is one `ACCOMPANY` entry, one `register_layout` entry, one legality predicate,
and the two-sided veto extension.

---

## 9. Tests & acceptance (E003/E004)

Acceptance is falsifiable checkers, specced before code (E003). Each ships the E004 quartet
(positive/negative technical, positive/negative musical). Tests run at the gate (E009), not
between edits. Every validator ships a fixture it **must reject** (a validator that never fails
proves nothing).

1. **Chord-tone** — every RH tone is a chord tone of its slot; negative fixture: a non-chord RH
   tone **raises** (`assert_accompaniment_chord_tones`).
2. **Two-sided parallel veto** — `find_pair_parallels(rh, soprano) == []` **and**
   `find_pair_parallels(rh, bass) == []` in every slot; negative fixtures: a realization that
   parallels the soprano, and one that parallels the bass, each **raise**.
3. **Bass-gate rest** — a rising-bass fixture: the RH **rests** every slot where the bass is at
   or above the threshold, and never sounds above the RH floor.
4. **No flicker (hysteresis)** — a bass wobbling around the threshold: the RH does **not** stutter
   on/off per beat; it drops for the gesture and re-enters at a stable low point.
5. **Refuse (static)** — a tight-layout fixture (`available_middle < min_footprint`): the planner
   **refuses** continuo (raises / offers bare 2-voice), and does **not** emit a squeezed stack.
6. **Legality** — a recipe pairing an arpeggiated (wide-band) bass with continuo **throws** at
   construction with a named message.
7. **Graded density** — a mid-gap fixture (`min ≤ available < comfortable`): the RH emits a
   **thinned** realization, not a full triad; a comfortable-gap fixture emits the full stack.
8. **Determinism** — two independent engravings of the same piece are identical (A005/V001).

Negative-musical fixtures reject a realization that never rests under a rising bass, and a
per-beat-flickering realization (E004).

---

## 10. Scope boundaries — what stays outside

Unchanged from `line_engine_socket.md` §7:

- **Thematic-object generation** (`subject_generator.generate`) — a per-piece object, upstream of
  every surface; it feeds the soprano its realized fragments and is not part of this texture.
- **Pair-producers** (the episode CP solver, both-voice span renderers) — a named producer
  category above the socket, keeping their own contract. Continuo consumes the two placed voices
  they (or the socket) produce; it does not co-optimise them.

The soprano and the continuo bass are produced by the existing line machinery; this texture only
adds the fill *between* them.

---

## 11. Contract delta (the new surface)

Additive; nothing existing is rewritten in place:

1. `continuo_realization` in the `ACCOMPANY` table — reuses `pulsing_triad`'s voicing spine, takes
   `placed[bass]`, gates to rest (§4), thins by geometry (§6).
2. `continuo` in the `register_layout` table — the three-band partition (§2), with the bass-band
   cap and the reserved middle footprint.
3. A **legality predicate** — `idiom.min_band_width ≤ layout.max_bass_band` (§3); planner filter +
   construction-time assert.
4. `introduced_parallels` grows a **second side** — the fill vetoes against `placed[bass]` as well
   as the lead (§8). `find_pair_parallels` untouched.
5. The **footprint constants** — `min_chord_span`, `clear_below`, `clear_above`, at the primitive's
   scope, with the `clear_above`/hand-span parameterisation by setup (§5).

Every new module is M008-bound (≤80 SLOC / ≤30-line functions). No layer boundary is crossed
(A006/A009): this is within-surface vocabulary, import-legal.

---

## 12. Deferred

- **Per-slot adaptive middle seating** — the fixed middle band (§2) is the first cut; seating the
  RH a fixed interval above the *current* bass note and below the *current* soprano (still
  deterministic, reads `placed`) is richer and built only if the fixed band sounds static.
- **Figured-bass literals** — this design reads harmony from the `HarmonicGrid` directly, not from
  written figures; a figure-annotated input path is out of scope.
- **Non-keyboard continuo bodies** (lute, organ registration) — the `ACCOMPANY` primitive is
  instrument-agnostic, but body-specific voicing idioms are separate entries.
