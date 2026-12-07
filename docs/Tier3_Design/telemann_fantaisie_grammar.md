# Telemann TWV 33 keyboard fantaisies — grammar (verified analysis)

*The opening/head grammar is §§1–8; the whole-piece FORM (full-depth) is §9.*

> **Status (2026-12-07):** the analysis stands as a corpus record. The `fantaisie_*` genres it fed
> (§9.7) were culled on 2026-08-06; see the banner of
> [telemann_fantaisie_genre.md](telemann_fantaisie_genre.md).


*Written 2026-07-10. Evidence base: the 25 distinct keyboard-fantaisie openings of
Telemann's **36 Fantaisies pour le clavessin, TWV 33** (Nos 1–13, 25–36), extracted
from the corpus DB **`corpus/telemann.db`** (`extract_features.py`, reading the
DB directly). This is an **opening / head-grammar** analysis: the feature extractor
windows to the **first ≤128 notes** (~bars 1–16) — enough for the Kopfmotiv, the
two-voice grammar and the opening tonal move (the bulk of what a genre needs). The
**whole-piece FORM** (the "general structure" — sections, development, cadence
architecture, returns) is analysed separately in **§9**, from the FULL pieces (161–293
bars each; `telemann.db` holds the whole works — it was a 128-note opening extract until
the corpus was rebuilt 2026-07-10; `form_digest.py` reads the full depth). §§1–8 are the
opening/head grammar; §9 is the form. Each opening was profiled under its own agent, the
25 profiles clustered into
archetypes, and the vocabulary mined under five lenses (head-gesture, two-voice,
rhythm/figuration, harmony/tonal, plagiarism); every lens claim and the three
genre picks were adversarially re-verified against the raw note rows. The full
profiles, lens reports, verdicts and the deterministic feature table are archived
in the telemann_fantaisie analysis dossier, retired in the canonical.db rebuild (#0269)
(`workflow_result.json`, `features.json`).*

*Tooling note: the `extract_features.py` / `form_digest.py` / `*_workflow.js` that ran
this pass have since been generalised into the reusable `analysis/` harness
([analysis_harness.md](analysis_harness.md)) — `src/analysis/features/features.py` +
`src/analysis/form/form_digest.py` over `src/analysis/io/corpus_reader.py`, driven by
`src/analysis/run.py` + `src/analysis/workflows/`. The committed JSON above remains the numeric record.*

*Method mirrors [bwv1054_grammar.md](bwv1054_grammar.md): the abstract figures,
contracts, proportions and joints are grammar and may be reused; **quoted pitch
strings are evidence of classes, never templates** (§8 governs reuse). House
conventions: 1-based bars; letter chords and functional words, not roman numerals;
sharp-internal accidentals.*

---

## 0. The corpus and its two traps

`telemann.db` lists each TWV 33 fantaisie under **two naming schemes** — `36
Fantaisies … No.X in KEY` and `twvXXXX` — which are two independent MIDI encodings
of the **same 25 works** (18 of the 25 pairs are byte-identical; the rest differ
only in encoding, e.g. ornament realisation). Several `No.X` encodings collapse the
two hands into a **single track**; the `twvXXXX` twin keeps them separate. The
canonical set therefore picks, per fantaisie number, the encoding with the most
voices (`extract_features.py:canonical_set`). Numbers 14–24 are absent from the DB.

Two header fields **lie** and must be overruled by the notes (samples/README §Gotchas):
`inferpitch` (the inferred tonic — wrong for Nos 2, 9, 10, 13, 26, 30, 31, 33; e.g.
No.13 "in C" is inferred E minor but the notes spell C minor) and, occasionally, a
mis-parsed `timenum/timeden`. The bar/beat grid and the pitch rows are the truth.

## 1. What a Telemann keyboard fantaisie opening IS

**The set is overwhelmingly a book of moto-perpetuo toccatas, not "fantasias" in
the Bach-BWV903 sense.** There is no chromatic-recitative dissolution, no
enharmonic wandering, no earned fugue. Bar 1 almost never states a *tune*: it
launches **figuration** — a shape spun in the fastest currency straight off the
downbeat, no upbeat, usually no closed chord — and the identity of the piece is the
*continuity of the spinning*, not a cadenced theme. The opening plants the tonic
(most often by **stasis**, a held/reiterated anchor), spins a **Fortspinnung**
sequence, and arrives **poised on an open dominant with no interior cadence** —
framed by literal restatement (ritornello) rather than sealed by a close. This
matches, and predates, the operator's own "continuous flow, keep only the final
cadence" aesthetic ([[no-interior-cadences-ruling]]).

The whole set is organised by one question — **which hand carries the running
figuration, and how the free hand relates to it** — a *who-carries* hierarchy, not
a melody/harmony one.

## 2. The archetype taxonomy (25 openings, every one assigned once)

Clustered on four discriminators readable in both the profiles and the mechanical
feature table: the imitation flag (null vs. a real canon/echo lag), the RH:LH onset
balance (relay ⇒ balanced, single-carrier ⇒ RH-dominated), the presence of a
harmonic-stasis drone, and cantabile-melody vs. perpetual-figuration.

| # | archetype | members | count | defining relation |
|---|---|---|---|---|
| A | **Carrier-swap moto-perpetuo dialogue** | 1, 6, 10, 25, 27, 29, 36 | 7 | the running figure is **hocketed hand-to-hand** at a fixed period; the free hand collapses to sparse punctuation or a held axis. Non-imitative role-exchange. Near-balanced onsets are its fingerprint (27=63/65, 25=66/62). Telemann's dialect signature. |
| B | **Single-carrier RH toccata** | 3, 5, 8, 9, 12, 30, 32, 34, 35 | 9 | the **RH owns all figuration and never yields it**; LH a strictly subordinate bass (~⅓ the onsets) in one of three modes — walking, arpeggiated, or parallel-thirds. RH-dominance is the signature (35=96/32, 32=87/41). The largest group. |
| C | **Pedal-point drone toccata** | 7, 11, 28, 31, 33 | 5 | a sustained/reiterated **pedal freezes the harmony** while the other hand spins; the anchor **migrates** (bass drone → treble axis → new bass drone), carrying the tonal plan. |
| D | **Contrapuntal-onset (canonic / octave-tutti)** | 2, 4, 26 | 3 | the **only** openings whose hands relate contrapuntally: a strict two-octave canon (26, lag 1 bar), an echo at a lag (4), or a grave parallel-octave tutti (2). The head **dissolves** into figuration and **returns** as ritornello. Graver, minor-mode. |
| E | **Ornamented galant cantabile** | 13 | 1 | the **lone non-toccata**: a singable descending upper-tetrachord line capped by a written-out turn, over a **repeated-quarter-note chordal** bass, slow half-bar harmonic rhythm, ornament (a measured trill) rationed as decoration, not motor. |

Groups A, B, C are one **running-figuration family** differing only in *where the
spin sits* (relayed / fixed-in-RH / anchored-over-a-drone); underneath all three
runs the **bariolage inner-axis engine** (§4). D and E are the genuine loners.

## 3. Head-gesture (Kopfmotiv) vocabulary

Bar 1 sorts by announcing **shape**, not by 16-bar texture. Nine classes:

| head class | contour / contract | evidence |
|---|---|---|
| **Axis-bariolage incipit** | a fixed pivot pitch restruck on the weak subdivisions vs. a stepwise companion on the strong; the oscillation spells the tonic triad and *is* the theme; axis will migrate | 1, 9, 12, 25, 35 |
| **Reiterated reciting-tone hammer** | one tone struck repeatedly in fast currency, escaping via a leap or scale-tail; toccata reciting-tone launch | 3, 8, 34 |
| **Melodic turn / arch circling the tonic** | stepwise neighbour-turn or leap-up-to-peak-then-step-down arch, often accelerating or answered imitatively | 4, 26, 28, 30 |
| **Ornamental trill / turn flourish over an anchor** | a held anchor decorated by a written-out 32nd/64th trill-cluster; the ornament is the announcement | 11, 29, 32 |
| **Running-figuration launch over a tonic drone** | pure directional running (scalar/rocket/broken-chord) anchored to a pedal octave; stasis is the statement | 7, 27, 31 |
| **Arpeggiated broken-chord announcement** | the tonic triad spelled as a rocking or falling broken-chord cell; mode fixed by the third | 33, 36 |
| **Struck-chord / octave-unison declamatory incipit** | both hands in bare parallel octaves or a struck chord; grave, tutti, minor-mode | 2, 6 |
| **Two-line linear incipit (wedge / bass-led)** | two independent lines from note one — contrary-motion wedge, or bass leading as carrier under a sustained top | 5, 10 |
| **Cantabile sung head** | a stepwise falling upper-tetrachord capped by a cadential turn, over a repeated-chord pulse; the lone lyrical head | 13 |

Common to almost all: **no upbeat, fastest currency from beat 1, tonic planted as
static prolongation, harmonic move deferred.** The promise is perpetual motion.

## 4. Two-voice / texture-state grammar

These are **states pieces move between within one opening**, not exclusive buckets;
most openings visit two or three. The RH/LH contract per state:

| state | carrier / support contract | reads as | evidence |
|---|---|---|---|
| **Carrier-swap relay** | one hand = continuous fast subdivision across a bar; free hand = ≤½ the onsets, marking beats or holding an axis; running role hands off at a fixed period, figuration continuous across the seam | one perpetual line thrown between the hands | 1, 6, 10, 25, 27, 29, 36 (+28, 31 hybrid) |
| **Single-carrier RH toccata** | RH = perpetual spin (often launched by a written-out ornamental head); LH = subordinate bass at ~⅓ density in mode (a) walking, (b) arpeggiated, (c) parallel-thirds | a right-hand étude | 3, 5, 8, 9, 12, 30, 32, 34, 35 |
| **Pedal-point drone** | drone hand = one reiterated/held octave, zero harmonic motion; spinning hand = perpetual subdivision; the anchor migrates and carries the tonal plan | rhetorical stillness, then modulation by pedal-migration | 7, 11, 28, 31, 33 |
| **Bariolage inner-axis** (intra-hand) | *within one hand*: a fixed axis-tone on alternate subdivisions vs. a stepwise/triadic companion — implied two-voice from one line; partner hand is meanwhile bass/pedal/swap-counterpart | fake two-part writing; the shared figurative DNA | 1, 8, 9, 12, 27, 32, 34, 35, 36 |
| **Imitative onset** | leader states a compact head; follower restates it at a fixed interval + lag (strict double-octave canon; echo at the tenth; or lag-0 octave tutti); dissolves to figuration, returns as ritornello | genuine subject-and-answer polyphony | 2, 4, 26 |
| **Homophonic melody + chordal accompaniment** | RH = cantabile line + ornament, exclusive lead; LH = 2–3-voice repeated-chord pulse, slow half-bar harmonic rhythm | a galant aria | 13 |
| **Parallel/contrary consonance-lock** (transient) | the two lines momentarily fuse in parallel 3rds/6ths/10ths, or mirror in a contrary wedge | a textural swell at a phrase peak | 5, 7, 9, 32, 34 |

The **decisive quantitative fact** (mirroring Bach's 1552/2570 onset split in 1054):
the LH:RH onset ratio *is* the archetype fingerprint — balanced (≈1:1) reads as
relay, ~1:3 reads as single-carrier, and the drone hand's apparent "leaps" are only
octave-bounce, not motion.

## 5. Rhythm & figuration vocabulary

**Metric palette** — three families carry the whole set: (1) **fast one-to-a-bar
simple time** — 3/8 felt as one pulse of six 16ths (1, 6, 25, 27) and quick 3/4 read
as a subdivision-carried moto (8, 10, 28, 30, 31, 36); (2) **driving duple/quadruple**
— 2/4 (3, 26), cut-time / broad 4/2 (7, 2), common 4/4 (5, 12, 13, 29, 32, 35); (3)
**compound lilt** — 6/8 (11, 34), 12/8 (4), 9/8 (33), plus No.9's notated 4/4 that is
really pervasive eighth-triplets. The **metric variety across the book is itself a
hallmark**.

**Running currencies** — the surface is almost always a *single unbroken fastest
currency* = moto perpetuo. The **16th** is the default carrier (1, 7, 11, 25, 36); a
large sub-group runs continuous **32nds** (3, 5, 8, 12, 29, 32, 34, 35), with **64th
bursts reserved for written-out trills** (8, 32, 34, 35). Nothing shorter than the
carrier appears except at ornaments; longer values (quarters/halves) surface only at
pedals, anchors, and the rare arrival. **No.13 is the one non-moto exception** (a
quarter-note chordal throb under ornamental trills). A recurring signature is the
**written-out accelerando head** (values speeding up into the spin: 4, 26, 30) and its
inverse the **anchor-then-fast-tail** incipit (2, 6, 11, 34).

**The nine figure cells** (contour + rhythm + function, abstract):

1. **Axis-oscillation bariolage** — reiterated axis on weak subdivisions vs. a
   stepwise/small-leap companion on the strong; period = one beat-unit; prolongs one
   harmony while faking counterpoint. *The single most pervasive cell in the set.*
2. **Broken-triad arpeggio spin** — continuous notes spelling the triad by a rocking
   shape; the default answering hand when the running role swaps.
3. **Directional scalar run** — stepwise run of a 4th–8ve, ascending rocket (gains
   energy) or descending cascade (vents it); occasionally a contrary-motion wedge.
4. **Neighbour-turn / measured-trill ornament** — a 3–5-note oscillation circling one
   tone in the quickest values; decorate/intensify/punctuate (and in No.13, promoted
   to the sequential engine itself).
5. **Reciting-note stammer** — one chord tone struck 2–3× before the line moves;
   gathers energy, marks a phrase-limb start.
6. **Anchor-and-flourish incipit** — a held anchor answered by a fast spill (scale-
   tail, turn, arpeggio); a written-out accelerando; declamatory, improvisatory.
7. **Fortspinnung sequence cell** — a 1–2-bar figure restated transposed by step/third
   over a walking bass; the spin-out that reaches a dominant/relative key *without any
   interior cadence*.
8. **Migrating pedal / drone axis** — a sustained/reiterated anchor that forces stasis
   AND migrates (bass drone → treble axis → new bass drone) while the carrier relays.
9. **Parallel-consonance run** — two strands locked in parallel 3rds/6ths/10ths (or a
   contrary wedge); thickens a sequence at a modulatory or cadential push.

**The pedal/axis mechanism is the structural engine.** Every opening prolongs
harmony through a reiterated/sustained anchor, and the defining Telemann move is that
the **anchor migrates** and the **fast carrier relays hand-to-hand around it**.

## 6. Harmony & tonal opening grammar

**Key-planting** — one of four ways: (a) **harmonic stasis** (a multi-bar tonic
pedal/drone/axis — the toccata default); (b) **tonic↔dominant see-saw** oscillation;
(c) an **arpeggiated tonic-triad incipit touching the raised seventh** and curling
back; (d) — only in the two chord-driven openings (12, 13, 30) — a **real functional
period** out through a pre-dominant to the dominant.

**Fortspinnung engines** power the spin: rising sequence over an **ascending walking
bass** (anabasis, to a registral peak or the dominant); **descending-third /
tetrachord** sequence (catabasis, often in parallel tenths); **model-and-sequence**
bodily transposition (each step a small tonicisation, often up a third to the
relative major); **applied-dominant tonicisation chains** walking toward V.

**Where it travels** — nearly uniform: an **open I→V half-close, left poised on an
unresolved dominant**; minor-mode openings frequently reach the **relative major
(i→III)** instead, confirmed by a texture-recap transposed onto the new key.

**Cadential shape = ABSENCE.** Continuous spinning with **no interior close**; the
paragraph is framed by **ritornello / literal restatement** — a verbatim head-return
inside the first period, a whole strain repeated at pitch, or the **head re-announced
on the dominant**. Only Nos 7 and 10 actually cadence (PAC) within the extract — the
marked exceptions. Chromaticism is **local colour** (harmonic-minor raised 6/7,
applied dominants) over a clear diatonic frame; No.6 is the near-chromatic-saturation
outlier and should be treated as a special idiom, not a default.

## 7. What the corpus disagrees on (report the range, not a fake consensus)

- **Metre**: no single dialect metre — 3/8, 2/4, 3/4, 4/4, 2/2, 4/2, 6/8, 9/8, 12/8 all
  occur; the *variety* is the datum.
- **Currency**: 16th vs 32nd carrier is a per-piece choice, not a rule.
- **Where the carrier sits**: relayed (A) vs fixed-RH (B) vs droned (C) — three equally
  Telemann answers; picking one is a design choice, not a fidelity question.
- **Tempo / inferred key**: every header tempo and inferpitch is a MIDI/inference
  artifact — **not** a corpus datum; read tempo character from the metre+currency and
  key from the notes.
- **Whole-piece form**: now analysed at full depth — see **§9**. (The openings alone
  cannot show it; §§1–8 govern the opening section, §9 the whole architecture.)

## 8. Plagiarism boundary

The boundary is drawn at **deployment**, then again at the **literal pitch surface**.

**GENERIC baroque syntax — the shared lingua franca of the whole high baroque
(Bach/Handel/Scarlatti/Vivaldi/Telemann alike); reuse AND realise freely at pitch:**
moto-perpetuo subdivision; Fortspinnung by model-and-sequence; scalar sweeps;
turn/trill ornaments; the open I→V frame; walking/broken-chord figured bass; parallel
thirds/sixths/tenths; pedal point *as such*; canon / imitation-at-a-lag / octave-tutti
*as procedures*; the arpeggiated-triad and functional-period incipits.

**TELEMANN-FANTAISIE DIALECT — characteristic *deployments* of generic atoms; evoke
ONLY as abstract contracts, regenerate the figure from scratch:** the **bariolage
carrier-swap relay**; the **migrating axis/pedal** anchor as the tonal pillar; the
**reiterated-axis bariolage** as the opening identity; **tonal-answer head-framing**
(head on I then re-announced on V, or a literal ritornello head-return inside the
opening); the **pecked-peak / flick** articulation; the **compound-over-simple cross-
frame** lilt; the **free-fantasia declamatory incipit** (written-out accelerando /
octave-tutti / trill-flourish).

**NEVER-REPRODUCE — the identity-bearing pitch/interval surface:** the **head
incipit**; the **imitative subject + answer** (doubly exposed — the answer quotes it);
any **sequenced or reiterated cell** (a short quote propagates across many bars).

**Mechanical gate** (mirrors 1054's, run on every generated piece against the source
openings): encode each voice as `(interval-to-next, duration-ratio-to-next)` pairs;
reject any window of **≥6 consecutive melodic intervals** matching a source
fantaisie opening, **tightened to ≥4 at the exposed head/subject loci**; whitelist
plain scales and full-triad arpeggios. *Governing principle: bariolage and pedal-point
are generic atoms, but the carrier-swap-with-migrating-axis **deployment** is the
dialect fingerprint, and the actual notes of any cell are off-limits.* Because all
three genres (§ [telemann_fantaisie_genre.md](telemann_fantaisie_genre.md)) generate
deterministically from progression grids / a freshly generated subject pair — never
from stored corpus note streams — there is no literal-copy path; the exemplar ids are
archetype steer (key, mode, metre, tempo, head-vocabulary) only.

---

## 9. Whole-piece form (full-depth analysis)

*Added 2026-07-10 from the FULL pieces (161–360 bars each), read by `form_digest.py`
(annex `form_result.json`). Each piece's form was profiled from a windowed
texture/tonal/return digest, the 25 clustered into form types, the section /
development / cadence / reprise grammar mined under four lenses, and the taxonomy's
headline claims adversarially re-verified against the window-level data. Bar numbers are
of the MIDI as encoded (long — several pieces play their `||: :||` repeats out).*

**One metre per piece.** No TWV 33 fantaisie changes time signature (the DB records a
single metre; the initial signature holds throughout), and tempo is single-marked for
all but the fast-slow-fast group. **Sections are cut by a CURRENCY CLIFF** — a jump in
the fastest note value (32nd ⇄ 64th, or 32nd ⇄ 8th/quarter) plus a register and
homorhythm shift — **not by metre or tempo marks.** This is the master parsing rule.

### 9.1 The five form types

| type | share | members | defining return economy |
|---|---|---|---|
| **A. Da-capo ternary toccata** (ABA′) | **10/25** | 1,3,5,25,26,27,30,31,33,35 | toccata A · ONE contrasting middle · a **structural head-return** late (frac ≈ 0.56–0.77) → sole final cadence |
| **B. Fast-slow-fast** | 5/25 | 2,6,8,12,34 | three panels, a genuinely **slower** middle (Adagio/Grave/held chords); the fast return is recomposed. Holds the longest pieces (2 = 360 bars) |
| **C. Ritornello / rondeau** | 3/25 | 7,11,36 | a fixed head returns **3+ times** as a periodic tonic refrain (7: b1/49/97/145, ~every 48 bars) framing recomposed episodes |
| **D. Through-composed toccata** | 4/25 | 4,9,13,29 | the head **never** returns; coherence from transposed re-spinning of an interior module/subject |
| **E. Rounded / recapitulatory binary** | 3/25 | 10,28,32 | binary skeleton with an **early/rounded** head reprise, no full central-contrast da capo; written-out `||: :||` (10: b85–156 = b1–72) |

**The dominant pattern is A (da-capo ternary toccata).** Its distinctively Telemann
trait: the contrasting middle usually **ACCELERATES** — a 64th / `1/64` virtuoso display
(26, 30, 31, 33) — the *inverse* of the galant/Classical slow middle (only group B
slows). The head-return is at pitch in the tonic (1 at b97, 3 at b137, 33 at b65) or
recomposed (texture-and-key only: 27, 30, 35). **A da-capo/ritornello RETURN is a late,
structurally-placed restatement after intervening contrast; a `||: :||` repeat is an
immediate verbatim re-run of adjacent material and carries no formal weight** — some
pieces have both (25, 27).

### 9.2 Section grammar (the section types + two ordering rules)

Section types, chained: **Toccata head-statement** (obligatory opener — establishes key,
carrier-swap texture, and the head whose later return/absence decides the form) →
**Fortspinnung spinning-span** (the *sole* development engine) → **ONE central panel**,
either the *accelerating display-panel* (32nd→64th, the signature) or the minority
*slow/decelerating middle* (chordal, lyrical, or a held-note Grave island) → **caesura
seam** (a texture-cliff to a single held/sparse window — often the only rest) →
**head-return** or **ritornello refrain** → **cadential drive / recap-collage coda**.

Two ordering RULES: (i) **currency-cliff boundaries** (§9 preamble); (ii)
**tonic-framing / excursion-quarantine** — the head asserts home at the start and the
close reconfirms it, every tonal excursion quarantined to the interior; the arch is
tonally closed. The one contrast TECHNIQUE that is pure dialect: **carrier-swap** — the
running line is passed hand-to-hand (the RH:LH onset split inverts window-to-window),
and a wholesale hand-role reversal (LH takes the figure into the bass) is a structural
event in its own right.

### 9.3 Development grammar (Fortspinnung, never fugal argument)

Development is **Fortspinnung, not motivic dissection**: one running figure is spun
continuously and the piece **TRAVELS** by re-planting that figure onto a moving bass
ladder. The figures: **monothematic Fortspinnung engine** (spin one idea across the whole
body); **carrier-swap continuation** (hand-to-hand handoff, the current unbroken);
**sequence-ladder tonal travel** (the *bass* carries the modulation — falling-fifths, a
chromatic step, or a full diatonic key-ladder tour — 36, 34); **transposed module
recycling** (re-plant a cell on new roots at long range, never harmonised the same way
twice — the coherence device when the head never returns); **currency-gear escalation**
(intensify by accelerating the note value into the central diminution flourish, then
reset — the signature); **textural role-reversal / homorhythm toggle** (recast the same
DNA by flipping RH↔LH lead and free-spin↔locked-chordal); **register as a developmental
axis**; **cadence-withholding through-drive** (carry the modulation inside the figuration
so the music never settles until the goal — the moto-perpetuo travel ethos); and
**recapitulatory re-spinning redirected home** (re-run the opening's spinning core
transposed and aimed at the tonic — a re-figured recap, not a literal repeat).

### 9.4 Cadence & tonal architecture — the full pieces VALIDATE law D017

The whole pieces confirm the continuous-flow contract ([[no-interior-cadences-ruling]] /
[laws.md](../Tier1_Normative/laws.md) **D017**): **most "arrest" windows the digest flags
are textural sparsenings — a density collapse, a narrowing register, the hands locking —
NOT harmonic full-stops.** Real interior cadences are rare and load-bearing:

- **DeferredTerminalClose** — withhold every unequivocal full-stop until the final bar;
  the interior is one uninterrupted span (11, 12, 6, 26).
- **MedialSeamCadence** — exactly ONE structural interior cadence, at the formal join
  that launches the contrasting middle; both flanking spans run cadence-free (4, 29, 3).
- **DominantPillarRetransition** — regain home not with a fresh interior PAC but by
  prolonging the structural dominant as a pedal/half-close that IS the retransition into
  the reprise or the final tonic (6, 13, 34, 26).
- **SectionalMovementCadence** — only the fast-slow-fast / multi-strain pieces (2, 8, 34)
  close a bounded interior movement with a genuine full-stop (D017's "where idiomatic").
- **RitornelloRefrainCadence** — the cadence is timed to the periodic tonic refrain: each
  episode approaches home just before the head re-enters, the refrain carrying the weight
  (7, 36, 11).

Tonal design: **HomeAnchoredTonicFrame** (home at both ends; variety from transient
secondary-dominant tonicisations that colour but never abandon the tonic — 1, 5, 34);
**MinorRelativeMajorArch** (minor home → III / flat side → reclaim i via the dominant —
32, 13, 30); **RemoteMiddleExcursion** (the contrasting middle is the point of MAXIMAL
tonal remove, a bold sharp-side / near-tritone excursion that is the tonal climax, then
reeled back — 2, 9, 26); **OffTonicOpeningTonicGoal** (open on the dominant/subdominant/
relative and confirm home only later — 9, 26, 25).

### 9.5 Reprise grammar

The strongest single event is a **Post-Medial Head Da Capo**: after ONE contrasting
middle the head returns **once**, reliably in the last quarter-to-third of the form
(frac ≈ 0.56–0.77: 33/31 ≈ 0.59, 1 ≈ 0.60, 3 ≈ 0.65, 26 ≈ 0.76), driving to the sole
terminal cadence — at pitch in the tonic or recomposed. Around it: **Internal
Counter-Statement** (the head restates *within* A, early, rounding the opening block
before any middle — 5, 26, 30, 31); **Periodic Tonic Ritornello** (3+, near-metronomic —
7, 36); **Transposed Head Recall** (the head returns re-rooted, an allusion/tonal answer,
not a pitch reprise — 31: state on the tonic, answer up a fifth); **Written-Out Adjacent
Repeat** (a strain re-run verbatim right after itself — a `||: :||` made explicit,
carrying no formal weight — 10, 25, 27); **No-Return Through-Composition** (4, 9, 13, 29);
**Recapitulatory Redirection** (off-tonic exposition material returns re-figured and
redirected home — a proto-sonata pull, 28: b77–124 re-figures b1–48); **Reprise
Preparation** (a sparse dominant-region prolongation-arrest, or the middle ending on the
dominant as a half-close, stages the return).

### 9.6 Form dialect vs generic (plagiarism §8 extends to form)

**Generic** (reuse freely as structure): da-capo ternary, fast-slow-fast, rondeau/
ritornello, rounded binary, `||: :||` repeats, Fortspinnung continuation, falling-fifths
travel, tonic-framing, the minor→relative-major arch. **Telemann-fantaisie dialect
signatures** (evoke as contract, never a pitch string): the **faster-not-slower central
display-panel**; **carrier-swap** as the development texture; **monothematic Fortspinnung
as the SOLE engine** (no second theme, no fugue); the **near-metronomic ritornello
period** (~48 bars); the **currency-cliff** as the section-boundary operator; the
**single-held-note caesura** as the only breath. No whole-piece *form* is copyrightable;
only the note strings that realise it are (§8's gate stands).

### 9.7 What this means for the three genres (a real gap, honestly stated)

The three genres (`telemann_fantaisie_genre.md`) model the **opening / A-section only** —
a single continuous span (the moto toccata, the cantabile, the canon), which is exactly
one section of a real fantaisie. **A full TWV 33 fantaisie is multi-section with a return
(ABA′ da-capo dominant), not a single continuous panel.** So the genres are faithful to
the *surface and the opening flow* but not to the *whole architecture*. The honest
extension (a follow-up, not built here): a **sectional / da-capo form** for the fantaisie
— A (continuous toccata, the current genre) · a currency-cliff into a contrasting middle
(an *accelerating* 32nd→display panel, the Telemann signature) · a structural head-return
· one final cadence — with exactly **one MedialSeamCadence** at the A|B join (D017's
"interior cadences only where idiomatic": the ternary seam is idiomatic) and otherwise
continuous flow. This maps onto the existing `sectional` composition_model (block
contrast + return) plus the `continuous_flow` knob applied per-section. Until then, the
genres deliver an authentic fantaisie *opening*, not a whole fantaisie.
