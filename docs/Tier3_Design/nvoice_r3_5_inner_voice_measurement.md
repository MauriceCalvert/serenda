# R3.5 — What Bach's inner voice does (the keyboard-sinfonia measurement)

Status: **EVIDENCE for Gate R1b — the R3.5 report** (`nvoice_readiness.md` R3.5, the "key mining
question", pulled forward with R3.1). It is a MEASUREMENT the operator reads at Gate R1b to rule
R1.3 (the inner voice's distinguishing statement) and R1.5 (the carrying model). It does **not**
settle those — his ear and ruling do. Every claim traces to a number produced by R3.1's inner-voice
feature set (`feature_calc_inner.py`), run over the corpus.

Held to the make-or-break perceptual target (`nvoice_perceptual_target.md` §1/§2). The finding is
that the target's requirements manifest in the sinfonia in a specific, measurable way — and that one
of them (§1.3 recessive prominence) needs the operator to read it **dynamically**, not statically.

---

## 0 · Population and method

- **Population:** the 15 keyboard Sinfonias (three-part Inventions, BWV 787–801) — `genre =
  'sinfonia'`, catalogue 787–801, all **3-voice, 3-actuator** (one voice per actuator, so the inner
  stream is given, not split — voice separation stays refused). This is the campaign's ratified
  entry texture (R1.4b).
- **Excluded, logged (no silent truncation):** BWV 156 (`genre = 'sinfonia'` cantata movement) —
  the source states **no time signature**, so it is unbarrable and dropped. BWV 826 (the Partita 2
  "Sinfonia") — a different genre-instance (a French-overture sinfonia, not a 3-part Invention): its
  inner voice is a sparse accompaniment (78 of 1954 notes, 64 tacet bars), an outlier that would
  distort the invention picture; measured but excluded from the aggregates below.
- **Method:** R3.1's `features(limit=0)` over each whole movement. The inner voice = the stream that
  is neither the highest-mean (treble) nor lowest-mean (bass), per `_treble_bass` (#0256).
- **Caveats.** (1) The feature extractor reads the **raw** corpus notes, ornaments included (a 1/48
  trill grain survives), so the finest-currency figures over-count ornamental motion; a future pass
  could collapse ornaments (`ornament_collapse`) first. (2) n = 15 is the whole keyboard-Sinfonia
  genre; the broader keyboard N-voice population (109 three-actuator movements, §6.8) needs R3.2's
  one-voice-per-actuator screen. (3) **AR(1) stationarity and the inner voice's material relation to
  the subject are DEFERRED** by the R3.1 scope (R3.3 mining) — they are the two dimensions this
  report cannot yet speak to.

---

## 1 · The measurements (15 keyboard Sinfonias)

| dimension | median | mean | sd | range |
|---|---|---|---|---|
| **treble mean** (MIDI) | 73.8 | 73.3 | 1.3 | 69.1 – 74.6 |
| **inner mean** (MIDI) | 65.5 | 65.7 | 1.7 | 61.7 – 68.7 |
| **bass mean** (MIDI) | 53.5 | 53.3 | 1.1 | 50.6 – 54.7 |
| inner→treble range **overlap** (st) | 15.0 | 15.5 | 1.9 | 12 – 19 |
| inner→bass range **overlap** (st) | 15.0 | 15.0 | 4.5 | 7 – 22 |
| inner **ambitus** (st) | 24.0 | 25.0 | 3.0 | 21 – 31 |
| inner **onset share** (of total) | 0.282 | 0.284 | 0.041 | 0.19 – 0.34 |
| treble onset share | 0.353 | 0.351 | 0.040 | 0.28 – 0.44 |
| bass onset share | 0.350 | 0.365 | 0.035 | 0.31 – 0.43 |
| inner **entry bar** | 2.0 | 2.6 | 1.6 | 1 – 7 |
| inner **interior tacet bars** | 0.0 | 1.2 | 2.0 | 0 – 7 |

Derived counts: **tessitura order treble > inner > bass holds 15/15**; the inner **enters after bar
1 in 11/15**; it **reaches the final bar in 14/15** (interior tacet is near-zero once it has entered).

---

## 2 · Findings, mapped to the perceptual target

### 2.1 Register separation is TESSITURA, not ambitus (§1.1)

The tessitura order treble > inner > bass is **universal (15/15)** — the inner voice's *central band*
sits cleanly between the outers (∼8 st below the treble mean, ∼12 st above the bass mean). But its
*realised range* (a 2-octave ambitus, median 24 st) reaches a median **15 semitones into each outer's
range**. The three voices' ambitus interpenetrate by roughly an octave on each side; they are kept
apart by where each **predominantly sits**, not by disjoint bands.

**Consequence for the model (evidence, not a ruling).** §1.1's "each voice owns a register band" is
true as a **tessitura** claim and false as an **ambitus** claim. An N-voice register model that
enforced disjoint ambitus bands would cramp the inner voice into ∼a third of Bach's span and forbid
the range-crossings the corpus shows on every movement. The separation to enforce is central-band
(tessitura) ordering — which is exactly the `vocabulary.md` §6 distinction, and what the
register-authority campaign's seat/home machinery already targets. (This does **not** relax §1.1's
ear test — "the listener can point to top/middle/bottom" — it says the ear tracks tessitura, and a
momentary range-crossing is not a band collapse.)

### 2.2 The inner voice does NOT statically recede — prominence is DYNAMIC (§1.3)

The inner voice carries a median **28% of the onsets** against each outer's ∼35%, at the **same finest
currency** (inner running-share 0.020 ≈ the piece's 0.026). It is a **near-co-equal** contrapuntal
line — ∼80% of an outer voice's note count — not a thin support (a stacked fill would sit well under
10%). Density, again, is not the differentiator (#0107 stands): the inner is nearly as busy as the
outers.

**Consequence (the central Gate-R1b question).** §1.3's "the lead stands out; supports recede" does
**not** describe a static lead + recessive inner in the sinfonia — there is no permanent support. The
sinfonia is three co-equal imitative voices whose **prominence rotates**: the voice stating the
subject leads, the others accompany, and leadership passes at each entry. Read **dynamically**, §1.3
holds exactly — it is §1.2 (a marked hand-off) and §1.4 (the imitative answer *is* the call-and-
response) operating turn by turn. Read **statically** (one voice always leads, the inner always
recedes), it is the wrong model for this entry. **The measurement says the sinfonia's prominence
hierarchy is entry-driven and rotating, not fixed.**

### 2.3 Presence: a late fugal entry, then continuous (§1.2 / §4.3)

The inner voice **enters after bar 1 in 11/15** movements (median entry bar 2) — the alto's fugal
entry, a **marked §1.2 hand-off** by construction. Once in, it is essentially continuous: interior
tacet median 0 (max 7), and it **reaches the final bar in 14/15**. The presence pattern is "enter
late by a subject-entry, then sound through to the close" — not the drop-out/re-enter of a wind
consort. The presence/TACET scheduler (R4.3) for the sinfonia therefore owns mainly **one event**:
the entry bar (a late start), with interior rests rare.

### 2.4 The distinguishing statement — evidence for R1.3

Putting §2.2 and §2.3 together: Bach's sinfonia inner voice is a **third subject-bearing imitative
line** — it enters late with the theme (a fugal entry), carries near-co-equal density at the surface
currency, and takes its turn leading. Its "recessiveness" is the accompaniment it plays **between its
own subject-statements**, not a permanent thinness or a reactive fill. This is the **new evidence**
(not a new argument) the rejected-file demands before the layered route may be re-proposed
(`planner_authority_rejected.md` §4): the material the corpus shows is **not** the reactive middle
that was ear-refused (TV-2/T1b) — it is a co-equal imitative voice. What R1.3 must still settle
(operator, Gate R1b) is whether the engine's inner voice IS that imitative line, and if so how it is
generated — which folds into R1.5 (the carrying model): the sinfonia's inner voice points squarely at
the **imitative / fugue-native** model (entries ARE how the texture asserts register and rotates the
lead), the model the readiness doc records as parked-as-spinning and whose un-parking becomes campaign
scope.

### 2.5 Material relation — the inner voice DIRECTLY states the subject (confirms §2.4)

§2.4 inferred "subject-bearing" from density + entry. A direct measurement now confirms it. Using
the imitation detector (`feature_calc._lag` — a voice restating another's opening interval-string of
≥4 intervals, at some onset lag), **the inner voice shares the subject's opening interval-string with
an outer voice in 14 of the 15 sinfonias** (the exception, BWV 797, has no ≥4-interval match — a
short/uneven head, not an absence of imitation). It is not a passive answerer: it **LEADS** (states
the subject first, an outer voice answering) in 9/15 and **answers** the treble in 12/15, and the
bass answers the inner in 9/15. So the inner voice is fully inside the imitative web — it states the
subject and is imitated, exactly as an outer voice is.

This is the direct evidence the §2.4 inference wanted: the inner voice's material **is the subject**,
not a fill. (Caveat: `_lag` matches an opening interval-string at ANY later position, so the reported
lags mix exposition entries — the ∼1–4 whole-note ones — with later thematic recurrences; the robust
claim is the **binary** "shares the subject's head", 14/15, not the exact lag. The finer
subject-vs-countersubject-vs-free split still needs R3.3's subject data.)

### 2.6 The inner voice's register is STATIONARY — the AR(1) frame applies to it (R5.4)

The register-authority campaign models a voice's register as an **AR(1)-about-centre** walk
(`register_authority.md` §6.7; `planner_authority_rejected.md` §8 — the AR(1) *validates* the frame,
it never generates it). R3.5 owed the question: is the inner voice's register as stationary as the
outer lines'? Measured — per voice, the per-bar mean pitch as the series, φ the AR(1)-about-centre
persistence (φ = the lag-1 autocorrelation of the demeaned series; |φ| < 1 ⇒ mean-reverting /
stationary):

| voice | median φ | mean φ | range | stationary (\|φ\|<1) |
|---|---|---|---|---|
| treble | 0.527 | 0.475 | 0.10 – 0.76 | 15/15 |
| **inner** | **0.684** | **0.588** | −0.04 – 0.84 | **15/15** |
| bass | 0.548 | 0.421 | −0.17 – 0.74 | 15/15 |

**The inner voice's register is stationary in every sinfonia (15/15)** — nowhere near a unit-root
drift — so the same AR(1)-about-centre register-frame machinery the outer voices use extends to the
inner voice directly (R5.4). It is **slightly more persistent** (φ median 0.68 vs the outers' ∼0.54):
it holds its central band a touch more tightly, drifting back a little more slowly — consistent with
an inner voice that fills the middle steadily rather than arching like the treble. (Caveat: the series
is the per-bar *mean* register, a coarse aggregate; the finding is the clear stationarity, not the
exact φ.)

---

## 3 · What this does and does not settle

- **Settles (measured):** register separation is tessitura, not ambitus (§2.1); the sinfonia inner
  voice is near-co-equal in density and currency, not a thin support (§2.2); it enters late via a
  fugal entry and then sounds continuously (§2.3); and it **directly states the subject** — it shares
  the subject's opening interval-string with an outer voice in 14/15, leading in 9/15 (§2.5). The
  "subject-bearing imitative line" reading of §2.4 is therefore a measurement, not only an inference.
  And its register is **stationary** (15/15, AR(1)-about-centre φ median 0.68) — the register frame
  extends to it directly (§2.6).
- **Frames, does not settle (operator at Gate R1b):** R1.3 — is the engine's inner voice the
  co-equal imitative line the corpus shows, and what generates it? R1.5 — does the sinfonia commit
  the campaign to the imitative model (un-parking it)? §1.3 — the ratified requirement is read
  **dynamically** here; the operator confirms that reading.
- **AR(1) stationarity — now measured (§2.6):** the inner voice's register is stationary in 15/15
  (median φ 0.68, slightly more persistent than the outers' ∼0.54), so the AR(1)-about-centre frame
  applies to it directly (R5.4).
- **Owed by R3.3 (the one remaining inner-voice dimension):** the finer **material split** — where
  the inner states the subject vs a countersubject vs free material, and whether its head is prime,
  inverted, or in stretto against the outers. §2.5 has the binary (subject-bearing, 14/15); the split
  needs R3.3's subject data. With that, R3.5's five inner-voice dimensions (register / prominence /
  presence / material / stationarity) are all measured.

---

*Produced 2026-08-29 by running R3.1's `feature_calc_inner.py` over the 15 keyboard Sinfonias from
`corpus/canonical.db`. Numbers reproducible: `genre='sinfonia' AND catalog_number BETWEEN 787 AND
801`, `features(limit=0)`, barrable only. This is the R3.5 deliverable — the written report Gate R1b
reads.*
