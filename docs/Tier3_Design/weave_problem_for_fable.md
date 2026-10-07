# Weaving a certified invertible complex into living counterpoint — a problem to solve

## 0 · The request

Find a **general method** that turns a *certified invertible counterpoint complex* into a
full-length, counterpoint-clean, N-voice piece a musician hears as **directed conversation** — not a
block, not a loop. State the method (its algorithm and, more importantly, the *principle* that makes
it work), and **demonstrate it on the worked examples in §4, showing that it resolves each named
failure**. The method must be **generic across genre, metre, mode, and voice count**, and grounded in
measured corpus grammar rather than an invented recipe.

The problem is easy to state and hard to solve because the two obvious ways to keep the counterpoint
clean produce dead music, and the one thing that makes music alive — *direction* — is exactly what
those clean methods cannot supply. A correct answer resolves that tension. This document is
self-contained; nothing outside it is assumed.

---

## 1 · The objects (all parametric — no genre/metre/mode is privileged)

**Scale, key, metre, mode.** Diatonic degrees are 1-based (1 = tonic … 7 = leading tone). A **mode**
(major or minor) fixes the scale steps; a **key** fixes the tonic pitch-class; a **metre** `(m, d)`
(e.g. 4/4, 3/4, 6/8, 3/2) fixes the bar length and which onsets are metrically strong. Durations and
onsets are in whole-note units (a crotchet = 1/4). A **pitch-level** is a signed diatonic offset that
carries a line's octave-register contour independently of octave placement.

**Line.** A melodic line is `(degrees, durations, pitch_levels)` in a given key/mode/metre, confined
to a voice **compass** (a register band). A whole-octave shift of a line preserves every interval it
makes, so a line may be re-seated up or down by octaves freely.

**Complex.** A complex is a set of **N** short lines `{L0, L1, …, L(N-1)}` — a subject `S = L0` and
`N-1` fixed countersubjects — all beginning together on one shared **cell-unit** (one bar, or one
phrase). The complex is **invertible**: it has been *certified* so that (at least) the register
re-orderings the music deploys are counterpoint-clean, i.e. any permutation of the lines top-to-bottom
sounds correct. Invertibility is the property that lets one subject rotate cleanly among the voices.
N, the metre, the mode, and the cell-unit are inputs; the method may not assume particular values.

**The counterpoint gate (HARD, binary).** A realized surface either has zero *error* faults from a
counterpoint checker or it does not. The checker's error categories (generic to species/baroque
counterpoint): parallel/consecutive perfect intervals; an unprepared strong-beat dissonance; a
dissonance whose resolution is *masked* by a co-sounding attack; an exposed second/seventh over a
sustain; an illegal or unplayable melodic leap; a voice out of its compass; and **literal repetition**
(a voice looping the same cell too many times, or a bar's contour held unchanged across too many
bars). Passing this gate is necessary but **not** sufficient.

**The weave grammar (the corpus target the output must reproduce).** For the target genre, a set of
**measured distributions** the surface must match within tolerance:
- *cell length* — how long a voice runs between rests (fragment size), typically register-graded;
- *rest grammar* — rest lengths and where they fall;
- *currency* — the note-value mix each voice runs at;
- *dovetail* — at the finest grid, the co-sounding voices rarely attack **together** (attacks are
  staggered, not locked);
- *rotation cadence* — how often the busiest/leading voice changes, tied to entries;
- *support rotation* — at any moment one voice holds/rests while the others move, and which voice does
  so **rotates**;
- *register pairing* — the momentary spacing between register-adjacent voices (often asymmetric).

These are the *statistics* of the texture; they are genre-specific inputs, mined from a corpus. The
method consumes them; it does not invent them.

**The perceptual gate (the REAL goal — what a musician hears "in the dark", from the notes alone).**
Independent of the checker. Five requirements, each verifiable from structural correlates:
1. **Register separation (dynamic).** At every moment the listener can point to top / middle / bottom;
   voices keep distinct central bands; a crossing is a rare, deliberate, audible event, never an
   incidental collapse of two lines into one octave.
2. **Role stability.** Over a *span* exactly one voice is recognizably the lead; a change of lead is a
   **marked** event (an entry, a rise, a rhythmic assertion), not a per-bar hop. The lead must not
   flicker so fast that no line is "the line" long enough to follow.
3. **Recessive prominence (rotating).** At each moment one line is foreground and the others *behave*
   as support (steadier, lower-relief, holding/answering) — never by a loudness setting or a label,
   only by behaviour; and **which** voice leads rotates through the piece.
4. **Call-and-response.** Statements are answered **displaced** in time and/or register (imitative
   entries), a genuine back-and-forth — not all voices equally busy in the same bars (that reads as
   noodling).
5. **Direction (every line, over its span).** Each line **goes somewhere** — an arch to a placed apex,
   a descent into a cadence — rather than wriggling in place; and the piece **arrives** (cadences),
   it does not merely stop. This is the requirement the clean-but-dead methods fail.

---

## 2 · Why the obvious answers fail (the crux — read this before proposing anything)

There are two ways to keep the counterpoint clean **by construction**, and both produce dead music:

- **The block.** Sound all N lines continuously, in fixed voices, for the whole piece. Clean (it is
  the certified complex), but it is a *wall*: 0 % rest, roles fixed, all voices attacking together —
  the ear hears mush, not conversation. Fails perceptual 2–5.
- **Rearrange + rest.** Rotate *which* line each voice carries (invertibility keeps every vertical
  clean) and rest whole cells (a subset of a clean vertical is still clean). This supplies **register
  separation and nothing else.** With no change of material it is either the block again or, once you
  cycle the rotation, a **repeating loop** — which the checker flags as *literal repetition* and the
  ear hears as an inert ostinato with no development and no cadence.

And the two clean levers are in **direct tension with the perceptual gate**:

- *Cleanliness vs. tenure.* Rotating the lead **every bar** escapes literal repetition but makes the
  lead flicker (fails role stability). Rotating **slowly** gives a line tenure but parks it into a
  literal repeat (fails the checker). Fast-and-clean and slow-and-musical pull opposite ways.
- *Direction needs transformation, which risks the counterpoint.* Genuine direction — a line that
  travels, a harmonic journey, a cadence — requires **transforming** the material: transposing/
  sequencing the complex through a tonal plan, deploying the answer / inversion / stretto, and
  **fragmenting the lines into cells and redistributing the cells** across voices. But the complex is
  certified only in its **home alignment**; any transposition or de-aligned dovetail creates verticals
  the certification never blessed, some of which are dissonant. Every device that adds life can break
  the gate.

**So the core difficulty is: generate material variation and directed lines that (i) stay
counterpoint-clean and (ii) reproduce the mined weave grammar — simultaneously, at length.** A method
that gives up (i) is not counterpoint; one that gives up (ii)/direction is a clean corpse. The
solution must show how both are held at once, and *why* its mechanism does not collapse to a block or
a loop.

---

## 3 · The contract (inputs → output)

**Input.** A complex `{L0…L(N-1)}` with its key, mode, metre, cell-unit, per-voice compasses, and its
certified invertibility (the clean register orderings). A weave grammar (the §1 distributions) for the
target genre. A target length and formal frame (e.g. exposition + episodes + strettos + final cadence;
or ritornello returns; whatever the genre specifies). A means to test any candidate surface against the
counterpoint gate.

**Output.** An N-voice piece as timed notes `(onset, pitch, duration, voice)` that (a) passes the
counterpoint gate with **zero errors**, (b) passes the perceptual gate on all five requirements at set
level, and (c) matches the weave-grammar distributions within tolerance — over the full target length.
The realization must be **deterministic** given its inputs (a single sanctioned humanization pass, if
any, is separate and downstream).

---

## 4 · Examples the answer shall resolve by demonstration

The examples span different `(genre, metre, mode, N)` so the method is proven generic. One is given
fully concrete, with real failing outputs the solution must repair; the others fix the parameters the
method must also handle. **A solution is credited only if it produces output and shows the output
meets the demonstration criterion.**

### Example A — the un-blocking / un-looping test (concrete): 3-voice, 4/4, minor (A minor)

A real certified complex (degrees / durations / pitch-levels):

```
S    degrees [5, 3, 1, 5, 3, 2, 1, 7]   durs [1/4, 3/16, 1/16, 1/4, 1/16, 1/16, 1/16, 1/16]   pl [0, 5, 3, 7, 5, 4, 3, 2]
CS1  degrees [3, 4, 5, 6, 5, 4, 5]      durs [1/8, 1/8, 1/4, 1/4, 1/16, 1/8, 1/16]             pl [0, 1, 2, 3, 2, 1, 2]
CS2  degrees [3, 7, 1, 2]               durs [1/2, 1/4, 1/8, 1/8]                               pl [0, -3, -2, -1]
```

All three pairs are octave-invertible; every register ordering of the three lines is certified clean.
Two naive realizations, and what is wrong with each (these are the failures to repair):

- **BLOCK output** — the three lines sounding continuously in fixed voices, every bar. Signature: 0 %
  rest per voice; roles fixed (S always on top); at the beat grid ~54 % of beats have all three
  attacking; the top pair sits about a seventh apart. Verdict: *a wall / mush.*
- **LOOP output** — rotate the lines among the voices every bar and rest the notes that would fault at
  the seams. This **passes the counterpoint gate for 8 bars** (0 errors) at full 3-voice density — and
  is still **inert**: it is one 3-bar cell photocopied, no line travels, nothing modulates, no
  cadence, the lead flickers every bar, and it stops mid-figure. Verdict, blind, from the notes: *a
  dead loop; not fit to hear.*

**Demonstration required.** From the **same** complex, produce ≥ 16 bars in which: every voice
fragments into cells (rests present, cells register-graded ~ the grammar); at the finest grid the
co-sounding voices seldom attack together (dovetailed, not a block); the subject rotates among the
voices at **marked** entries with a real span of tenure between them (not per-bar flicker); the
material **develops** — the complex is carried through a tonal journey with at least one real
modulation and a final cadence that **arrives**; and each line traces an arch to a placed apex. All of
this with **zero** counterpoint errors. Show, by measurement, that the block's "0 % rest / all-attack"
and the loop's "literal repeat / no direction" signatures are both gone.

*Target signature to reproduce (this genre, measured on the corpus):* cells ≈ 4.75 beats pooled
(bass shortest, treble longest); rest ≈ 10 % per voice, rests short (≈ an eighth); at the sixteenth
grid only ≈ 10–14 % of co-sounding moments attack together; the lead changes at ≈ half of bar
boundaries via entries; support rotates (the inner voice holds most); register pairing top ≈ a fifth,
bottom ≈ an octave — **and** each line has direction and the piece cadences.

### Example B — length & development test: 4-voice, 3/4, major (a fugal ricercar)

Same problem with `N = 4`, metre 3/4, **major** mode, a fugue-shaped frame (exposition of four
staggered entries, episodes, at least one stretto, a final cadence). The complex is
`{S, CS1, CS2, CS3}`, all mutually invertible. **Demonstration required:** the method must scale past
the rotation-period wall of Example A — produce a piece **long enough that a fixed rotation would trip
literal repetition**, and stay clean *and* directed anyway, which forces genuine material variation
(answer at the fifth, inversion, stretto, episodic cell-redistribution) rather than mere rearrangement.
Show the same two gates pass and the four-voice register bands stay legible with rotating prominence.

### Example C — mixed-density / metre test: 2 melodic voices + a slower bass, 6/8, minor (a trio texture)

`N = 3` but with an asymmetric role structure: two upper lines at the fast currency and a bass at a
slower currency (a continuo-like floor), compound metre 6/8, minor. **Demonstration required:** the
method must honour a genre whose grammar is *not* three co-equal voices — the two upper voices trade
the lead in call-and-response while the bass directs the harmony, with the compound-metre grouping
respected. This tests that the method reads the grammar as a parameter rather than assuming the
co-equal sinfonia texture of Example A.

*(If concrete certified complexes for B and C are not to hand, treat their lines as inputs and
demonstrate the method's behaviour on a plausible small complex you construct that satisfies the
invertibility contract; the point of B and C is to prove the method is not specialized to N = 3, 4/4,
or minor.)*

---

## 5 · Success criteria

A solution is a **method** (algorithm + governing principle) such that, for **any** input complex of
any `(genre, metre, mode, N)`, its output:

1. **passes the counterpoint gate with zero errors** over the full length;
2. **passes the perceptual gate** — all five requirements, at set level, not on a cherry-picked bar;
3. **matches the weave-grammar distributions** for the target genre within tolerance;
4. is **deterministic** and **grounded** (every device traceable to the complex or the mined grammar,
   never an ad-hoc fill);
5. and does all of the above **at length** — it must not degrade into a block or a loop as bars
   accumulate, which means it must show *where its variation comes from* and *why that variation stays
   clean*.

The heart of the answer is the resolution of the §2 tension: **how to obtain material variation and
per-line direction while preserving the certified counterpoint.** State that mechanism explicitly.

---

## 6 · What a solution must NOT be (ruled-out shortcuts)

- **Density-thinning** as the way to make a voice recede (making the support sparser) — refused;
  differentiation comes from register, role, prominence, call-and-response, not "fewer notes".
- **Per-voice function/importance labels or grids** — refused; a voice recedes by *behaving* as
  support, which the ear hears; a label it does not.
- **A reactive, invented inner fill** — refused as a FILLER (a line that only avoids the lead). The
  old wider ban -- "the material is the certified complex, never free connective tissue" -- was ruled
  ERRONEOUS by the operator on 2026-10-04 (*"counterpoint without fortspinnung is like ice cream
  without chocolate"*): FREE material is allowed, gated by the same counterpoint laws
  (docs/Tier3_Design/fortspinnung/design_fortspinnung.md, whose spun episode still drew every note from the complex).
- **Tuning weights or resting notes to silence a specific reported fault** — refused; that yields a
  checker-clean corpse (see the LOOP output). Fixes must be structural and musical.
- **A checker-clean surface presented as success** — the checker is a floor. The block and the loop
  both pass a checker (the loop fully); both are dead. Only the perceptual gate is the goal.

---

*The essence: a certified invertible complex is the raw thread; the counterpoint gate is a floor;
the corpus grammar is the target texture; and the open problem is to weave the thread into a
long, directed, clean, N-voice conversation — resolving the tension that clean-by-construction
rearrangement is inert, and that the variation which brings it to life is exactly what endangers the
counterpoint. Solve that, generically, and demonstrate it repairs the block and the loop.*
