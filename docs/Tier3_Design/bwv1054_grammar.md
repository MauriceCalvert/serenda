# BWV 1054/i — the concerto-allegro grammar (verified analysis)

*Written 2026-07-08. Evidence base: full-depth `.note` extracts from bach.db —
the target `samples_full/bach/1256_…BWV1054….note` (8393 notes, 174 bars, D major,
4/4) analysed under five independent lenses (form, ritornello anatomy, episode
grammar, harmony/bass, two-voice reduction), each lens adversarially verified
against the raw note rows; plus seven comparative witnesses: BWV 1042/i (the
violin original), 1052/i, 1053/i, 1055/i, 1056/i, 1058/i, and the Italian
Concerto 971/i (the solo-keyboard witness). The full lens reports, verifications,
sibling profiles, synthesis dossier and completeness critique were archived in the bwv1054 analysis dossier, retired in the canonical.db rebuild (#0269). This document is the operative
distillation; where a verifier corrected a lens claim, the correction is what
appears here.*

*House conventions: 1-based bars, landings quoted as `bar.beat`; letter chords,
no roman numerals; quoted pitch strings are **evidence of classes, never
templates** (§9 governs reuse).*

---

## 1. The form, top level

BWV 1054/i is a **da-capo concerto allegro**: `A (1–52) · B (53–122) · A′
(123–174)`, where A′ is a near-verbatim reprise of A (pitch-identical modulo
ornament-timing reflow; bar 174 truncates bar 52 at its beat-3 PAC and adds a
written-out closing turn). A is itself a **complete ritornello cycle** in the
tonic orbit; B is the solo-dominated development owning all minor keys, all
dominant standings, the register ceiling, and it closes in the **mediant minor**
(F♯m) — spliced cold against the D-major reprise with no dominant of D anywhere
between (the third-relation splice). Proportions 52:70:52 ≈ 3:4:3; tutti:solo
≈ 1:1; the false-reprise evasion lands at 0.61 of the movement, the far-key PAC
at 0.70.

Across the eight witnesses two closing conventions exist: the **da-capo family**
(1054/1042, 1053, 971 — A is a closed tonic block, restated whole) and the
**suffix-reprise family** (1052, 1055, 1056, 1058 — only the final ritornello
returns, possibly only R1's tail). Rule: da capo iff A begins and ends PAC in
the home key with a complete interior key-excursion, and B closed in a
non-dominant key; the da capo needs **no retransition** — its precondition is
only that the returning material opens with a root-position tonic hammer.

## 2. Ritornello anatomy — a phase-bank of severable limbs

R1 (bars 1–11.3) = `H T | F1 | M M M | C | E(Y P P K Z)` — five severable
limbs, two open joints, one closed end:

| limb | bars | contract | ends |
|---|---|---|---|
| **H+T** head pair | 1–2 | plant the tonic: hammer bar + turn bar (§3 H, T); harmonically static, rhythmically two-state (pillars → running 16ths) | tonic, kinetically open |
| **F1** walk-up | 3 | two returning-cells chained down a step + a scale sweep; first-inversion bass walk-up 4–5–1 | **OPEN: dominant held from beat 3 — the universal branch joint** |
| **M×3** drum motor | 4–6.2 | falling-fifths chain at half-bar harmonic rhythm; repeated-pitch melody (the 3rd of the minor station = 7th of the next dominant) stepping down one degree per bar; bass = rising octave 16th sweep then applied-dominant arpeggio; **n = 3 always** | runs on |
| **C** cascade | 6.3–8.3 | returning-cell chained 2/bar, anchors descending by step, one register-reset drop of a 4th after 4–5 cells | **OPEN: half-close — dominant-7th over its 3rd in the bass emptying into octaves at beat 4** (not an instant unison) |
| **E** Epilog | 8.4–11.3 | the cadence machine, fixed cell order **Y → P P → K → Z** over walking/octave-hop bass; cadence-walk bass 1–6–4–5–1 in half-beats under Z | **CLOSED: PAC, tonic quarter ON BEAT 3** |

Every structural landing in the movement is **beat 3**; beats 3.5–4.5 belong to
the next unit's anacrusis. The Epilog is ≈3 bars (Y=1, P+P=1, K+Z=1).

**The head class** (what makes bar 1 instantly recognisable): three detached
strikes on quarters 1–2–3, melody unfolding the root-position tonic triad
bottom-up one degree per strike (1-3-5), total rhythmic unison (the only
homorhythmic texture in the movement), bass in root octaves, beat 4 a melodic
gap punctured by a two-16th stepwise anacrusis (degrees 3–4) into degree 5;
then the turn bar answers stasis with kinesis — 16ths on a degree-5 axis over
a tonic pedal animated 1-2-3-2. Profile: *strike–strike–strike–rest–ignite*.
The head survives transposition, inversion staircasing (melody starting on
3 or 5), augmentation, and omission of the turn bar — but strike-rhythm +
triad-unfold + unison texture must all hold or it stops reading as the head.
Contrast: 1052's head is a unison line, 1055's a tumbling arpeggio, 971's a
repeated-note crown, 1058's a static chordal hammer — the *triad-unfold across
the strikes* is 1054's distinguishing member.

## 3. Vocabulary (abstract cell classes)

Currency = the 16th; 32nds are marked events (cadence eruptions + cadenza only).

| cell | class (contour / intervals / rhythm / slot / function) |
|---|---|
| **H** hammer | 3 detached quarter strikes, melody = triad unfold 1-3-5 (or inversion start), unison texture, beat-4 gap + 2-16th anacrusis (3-4); unit-opening only; tonic assertion / key stamp |
| **T** turn | 16ths, 1 bar: anchor degree 5, lower-third turn 5-(3-4)-5, spike to 8, stepwise fall 5-4-3-2-1; over animated tonic pedal 1-2-3-2 breaking to 1-7; follows H |
| **C** returning cell | 4×16th anchor+step+step+anchor; chained at descending steps, 2 cells/bar; register-reset drop of a 4th after 4–5 cells |
| **S** scale sweep | unbroken 16th ascent, 1–2 octaves; melodic launch or bass motor (root-to-root octave filling a half-bar) |
| **M** drum motor | one pitch in even 16ths ≈2.5 beats, = 3rd/7th of the chord, stepping down 1 degree/bar; keyboard form = **octave alternation** |
| **D** dominant-arp answer | beats 3–4 of a motor bar: down-up 16th arpeggio of the NEXT station's dominant 7th |
| **Y** sigh chain | anacrusis of 3 rising 16ths, then falling step-pairs re-attacked, entries displaced one 16th past the beat (7-6/4-3 feel); Epilog opener |
| **P** paired ascent | 16th note-pairs climbing degrees 5-6-7 into 8; stated twice, second as echo; pre-cadence lift |
| **K** climb | zigzag 16ths widening upward to the upper octave; penultimate-bar |
| **Z** close | two overlapped 4-note stepwise descents from degree 4 then degree 3, landing degree 1 as a quarter **on beat 3**; terminal only, never interior |
| **F5** rising triadic scaffold | 16th ascent through the tonic triad with returning notes from a downbeat unison; head-derived diminution; solo entry |
| **F6** turn-descent cascade | 1-beat cells `[top, −1, −2, top]` falling by step, released into a straight scale; phrase close; 32nd variant at cadences only |
| **F7** chord-spin | arpeggio oscillation through one (usually seventh) chord anchored on repeated tones, 1–3 bars/chord, over pedal LH; dominant-plateau workhorse |
| **F8** leap-and-cascade | low anchor 16th, leap up a 6th–7th, stepwise fall; 1-beat cell sequenced down by step; travel |
| **F9** axis oscillation | 8×16th cell `[axis, LN, axis, leap, peak, leap, axis, LN]`; axis quasi-pedal falling by step per 1–2 bars; harmony walks quarters beneath; chromatic-LN variant and climbing-peak climax variant (peak +1 step per **bar**) |
| **F10** pendulum turn | `[anchor, 2 up, peak, 2 down, anchor, chord tone]`; 2-beat harmonic rhythm; circle-of-fifths carrier |
| **F11** fifths scale-chain | 2-beat cell = 4-note falling scale + compensating rise; roots by falling fifths; progressive re-sharpening; retransition |
| **F12** dim7 cascade | paired-16th descent through a diminished stack ≥2 octaves over a frozen bass; catastrophe/cadence |
| **F13** anchored cadence-turn | repeated-note + turn circling degrees 5–1 over a sustained chord; local close |

Bass classes: tonic-pedal motor (repeated root, neighbour oscillation 1-2-3-2 —
the key-stamp texture); rising-octave 16th scale sweep (arrival = dominant of
next at beat 3); one-bar cadence walk 1–6–4–5–1 in half-beats (variants
1-3-4-5-1, 6-3-4-5-1, 4-3-2-5-1); lament descent 8-7-6-5 of the minor, one
step/bar, each step tonicised (diminishable to one step/beat); walking 8ths
with chromatic lift (descend the prevailing dominant-7th to its root, lift a
semitone into the next dominant's first inversion); quarter-note chord
arpeggio; repeated-8th dominant pedal stations and dim7 bass staircases;
half-close descent 1-7-6-5; octave-hop walk (each walking quarter struck low
then high).

## 4. Return / surgery rules (the reuse ledger, generalised)

1. Returns quote **limb subsets, never the whole** (except the frame): head-only
   (R2a = H T F1′ where F1′ keeps two C-cells and halts on the beat-3 dominant),
   tail-only (M×3 C E — R2b in the dominant key, R3 at home), Epilog-only,
   1-bar head pillars. Head and tail are complementary halves that **reunite
   only at the frame**.
2. Never the same limb twice consecutively in the same key.
3. **Returns re-elaborate, never photocopy** (verified: R3 vs R1 keeps phase
   order and downbeat harmonies but ~30% of events differ across all six
   tracks — re-voiced inners, bass octave displacement, inserted solo cascade,
   recomposed close). The rule: keep phase sequence + downbeat harmony + cell
   classes; re-instantiate the surface.
4. Solo may overlap a return: enter ON the resolution beat (bar 11.3 class),
   embroider the Close, or insert a 1–2-bar cascade inside the final Epilog
   carrying the registral summit (D6 at 49.1 — the summit is rationed to this
   spot plus the far-point zone).
5. **Echo insertion**: P may be restated 1–2× piano between Epilog cells
   (texture thinned, low bass out); echoes change scoring, never harmony.
6. The motor package never appears without its Epilog; the Epilog never without
   at least a compressed Y before Z; **Z is terminal only**; H never mid-limb.
7. Minor keys never get the full ritornello — H+T quotes or Epilog vocabulary
   only.

## 5. Episode grammar

Fixed skeleton, every episode parses as: **launch figure → motion module(s) →
standing on the target dominant → cadence formula → seam figure.** Episodes
contain no free-floating themes: figuration derives from ritornello cells or
key-portable neutral cells; the 16th motor never breaks across a seam.

**Launch figures**: *elide* (solo enters on the tutti's landing beat — default);
*carrier swap* (solo takes the running-16th stream mid-figure, no seam chord);
*lament link* (bass link inside the cadence bar converts the tonic to the
relative minor's entry); *post-cadence run with flat-7 tilt* (the just-won
tonic takes its minor 7th and slides subdominant-ward; the one 32nd run outside
the cadenza); *hijack* (a fully prepared dominant is stolen — bass leaves
degree 5 by chromatic step-descent; reserved for the structural climax, once).

**Motion modules** (sequence models):

| model | cell | step | legs | bass |
|---|---|---|---|---|
| falling-fifths chain | half-bar/1 bar | down a 5th per station | 3–7 | scale-octave sweep or roots/7ths |
| descending ladder | half-bar/1 bar | down a 2nd | 3–6 | stepwise; 7-6 chains in outer 10ths |
| ascending ladder / 5-6 rise | half-bar/1 bar | up a 2nd | 3–5 | rising scale |
| lament tetrachord | 1 bar (or 1 beat) | down a 2nd | 4 | 8-7-6-5 minor, steps tonicised |
| head-chain ladder | 2-bar quote + 1-bar link | down a 2nd (1054/1042) or a 5th (1052) | 3 | station pedals; the solo link IS the applied dominant-7th of the next rung |
| dominant standing | frozen | — | 2 bars (4 at climax, peak line climbing +1 step/bar) | pedal root |
| chromatic-descent rail | half-bar | down a semitone | 4–8 | chromatic bass |

**Motor-entry rule** (observed 4×, verified): the falling-fifths chain enters on
the chord a diatonic **third below** the preceding dominant arrival, keeping
the arrival pitch as the new chord's third and as the repeated motor note.
**Flat-7 pivot**: a tonic just cadenced converts to the dominant of the next
unit by adding its minor 7th in the anacrusis.

**Cadence formulas** (portable): wave-crest approach (1-beat arpeggio cell
repeated, peak rising by step, leading tone injected in the last cell);
paired-16th ladder rising by step over a 3-4-5→1 bass in parallel 10ths;
ascend-the-melodic-minor; dim7 cascade onto the downbeat; dominant-ramp of
falling fifths; anchored trill-turn.

**Seam figures** (exhaustive in the witness): **elide** (shared landing beat),
**dovetail** (one force fades while the other assembles, always across a
dominant), **butt-joint** (clean downbeat exchange — early positions only),
**subvert** (freeze/hijack — B-section only). Seam intensity escalates through
the movement: A = elisions and dovetails; B = solo-alone cadence, hijack,
cadenza gate, third-splice.

**Dialogue registers** (strings inside episodes), escalating with weight:
(1) punctuation — detached beat-chords, ≤1 bar; (2) quotation — the head ONLY,
1–2-bar root-position stamps pinning a key (incl. the head-quote ladder:
2-bar tutti quotes stepping down one degree per rung, hinged by 1-bar solo
links that are the applied dominant of the next rung); (3) counterpoint —
suspension chains and one-beat head-canon, reserved for the peaks.

## 6. Harmony, bass, cadences

**Tonal itinerary (major-mode schema):** home → dominant annexed (the half
close prolonged into a 4-bar dominant plateau carrying the head-motor texture —
this plateau IS the arrival certificate) → dominant confirmed by transposed
tail-ritornello PAC → home re-entered subdominant-tilted (head over tonic
pedal with flat-7 colour) → ‖ relative minor by direct juxtaposition → dim7
pivot traffic → head-chain ladder down 2 rungs → subdominant-side stations
(for D: G → Am → Em via the chromatic-lift loop, interior solo PAC at the
loop's last rung) → falling-fifths retransition, progressive re-sharpening →
false home reprise driven to a held dominant — **EVADED** (chromatic bass
descent from degree 5) → far point = **mediant minor**: bar-long stations with
the head augmented in canon, 4-bar dominant pedal (peak +1 step/bar), 2-bar
dim7 plateau, Epilog-vocabulary cadence, cadenza gate (half cadence, written
silence, ~2-octave solo sweep, bare minor quarter-chord) → far-key PAC ‖ cold
da capo. Only four keys get real estate (home, dominant, relative minor,
mediant minor — each stamped by the head and/or a tutti cadence); the rest are
sequence stations.

**The gearbox (invariant): freeze → walk → sprint.** Head bars 1 chord/bar;
sequence bars 2/bar; cadence bars 4–5 chords in the bar; solo plateaus 1 chord
per 1–2 bars; and the **pre-cadential freeze** — the slowest harmony in the
neighbourhood (2+ bars of dominant or dim7 pedal) immediately precedes every
structural cadence. Tension is duration, not chord count.

**Arrival-strength taxonomy** (distilled from the verified cadence inventory):
- **PAC-pillar** — root-position dominant→tonic bass drop, soprano to degree 1,
  beat 3, tutti scoring; form-articulating. Seven-and-one pillars in 174 bars.
- **IAC-light** — same formula but soprano on degree 3/5 or stepwise bass;
  interior traffic.
- **HC-joint** — arrival ON the dominant, held from beat 3 (the branch joint).
- **Deceptive** — falling-third re-rooting under a kept common tone (the motor
  entry), or dominant → relative substitution.
- **Evaded** — bass leaves degree 5 by chromatic step instead of dropping;
  budget exactly one, at the false reprise.
- **Plateau** — dominant standing; not a cadence, gates one.

**Interior punctuation is deliberately covered** (= the house flow rule,
observed in Bach): interior PACs land beat 3 and are *always* elided — the next
unit's first attack is on the landing beat, or the landing bar's second half is
already the next unit's link (tail-run, lament link, flat-7 anacrusis). Or
weakened: texture-thinned landings, soprano off degree 1, instant
contradiction (tonic → its own dominant-7th in the pickup), or covered by a
cadential 4-3 suspension on beat 3 resolving down to the tonic third (finding
#0145 — the interior Epilog closes ache without stamping). Only the final Z +
cadence-walk closes hard, once, struck on beat 3 and held.

**Bass declares the texture**: doubled-octave motor/sweep/walk = tutti;
single-line sustained/arpeggiated/lament = solo. The low octave-doubler's
weight (not literal contrabass silence) is the episode flag; in 971 the same
flag is pure register (deep bass only at structural downbeats).

## 7. Two-voice realisation (Bach's own solution, mined)

The decisive quantitative fact: in Bach's own harpsichord part, **LH = 1552
onsets, 100% monophonic; RH = 2570 onsets, 95.2% single notes** — the 103 dyads
+ 20 triples cluster exclusively in hammer/turn tutti bars. The whole reduction
problem is one texture state; everywhere else the piece already IS two voices.

**Texture-state machine** (each state = frozen (RH contract, LH contract);
the freeze inside a block is what makes the seam-flip audible on two voices):

| state | RH | LH | reads as |
|---|---|---|---|
| **HAMMER** | one top chord tone per attack; tops arpeggiate the triad up across the strikes; ≥2 octaves above LH | root, octave-alternated low (never same pitch+register twice in a group) | tutti pillars |
| **TURN** | single line: degree-5 axis turn with one octave leap | conjunct 1-2-3-2 walk in even 8ths | tutti melody bar |
| **RECITE** | one chord tone hammered in 16ths, octave-alternating (or paired-16th ascent) | conjunct climbing bass filling an octave (or octave-leaped paired bass a 10th below) | tutti drive / cadence build |
| **SPIN** | continuous 16th figuration, sequenced | root-per-harmony, sparse, off the RH attacks | solo over continuo |
| **PAD-SPIN** | as SPIN | octave-rocking one-pitch pedal on the pulse | solo over string pad |
| **DIALOGUE** | cell | answering cell (LH takes the figure) | interjection / echo |
| **PEDAL-BARIOLAGE** | two-stream alternation: fixed tone vs line climbing one degree per bar | pedal root + oscillating arpeggio (dominant-7 form vs tonic-6-4 form) | climax over dominant pedal |
| **CADENZA** | free flourish, chromatic runs | contrary-motion line or silence | written-out cadenza |

**Mined micro-rules**: (i) every repeated pitch/chord surface → octave
alternation; (ii) a string-bass line is registered into C2–G3 with contour
never simplified; (iii) at a harmonic hinge both hands switch to
contrary-motion arpeggiation of the new chord; (iv) when a doubled-note
rhythm matters, keep the rhythm and pay with octave leaps; (v) statement →
answer: the paired-16th cadence ascent is stated once (RH holds an anchor tone
or LH rests), then restated with the bass answering in parallel 10ths;
(vi) keep the structural tone grid — ornament is performance, not text;
(vii) priority when two voices cannot carry everything: functional bass >
identity line > everything else.

**LH policy**: the LH is the real bass everywhere (it never rests a full bar in
174 bars); tutti states put it low (C2–D3 floor, octave alternation, ≥2-octave
hand spread); solo states lift the floor (hands ≤2 octaves apart). Where the
orchestra gives one quarter per bar (lament pillars), the LH fuses root +
broken-chord walk: root low on beat 1, arpeggiate above it inside the bar.

**Seam rules**: a seam is heard when ≥3 of {attack density, register spread,
bass behaviour, homorhythm} flip at a downbeat — never fade, cut on the beat.
Into a solo: one reduced cadence-echo bar (low octave out, grid thinned) or a
direct cut after a half-bar chord. Into a tutti: no preparation; the solo line
lands on a degree adjacent to the coming hammer top. Ritornello identity in two
voices = the HAMMER+TURN pair transposed intact. The pre-da-capo link is
solo-with-punctuation (SPIN with LH striking the chord roots), not CADENZA.

## 8. What the witnesses disagree on (report the range, not a fake consensus)

- **A:B:A′ ratio**: 3:4:3 (1054/1042) vs ≈1:0.8:1 (1053) vs 1:4.4:1 (971) —
  frame symmetry is the only invariant; 3:4:3 is a 1054 dialect datum.
- **Head-chain step**: down a 2nd (1054/1042) vs down a 5th (1052) — seed choice.
- **Tutti:solo**: 0.35–1.4 across witnesses; ≈1:1 is 1054 dialect.
- **Tempo**: every witness header tempo is a MIDI artifact; no corpus datum.
- **Minor-mode schema** (1052/1056/1058): relative major gets one station,
  subdominant-minor marks the darkest panel, dominant-minor may replace the
  dominant; not built into the 1054 dialect (major-mode primary).

## 9. Plagiarism boundary

**Generic baroque property** (safe as classes): falling-fifths sequences,
lament basses, dominant pedals, dim7 plateaus, suspension chains, cadence-walk
basses, scale sweeps, turn/returning cells, ritornello alternation itself, the
gearbox, octave-alternation tremolo, elided cadences, Vordersatz–Fortspinnung–
Epilog architecture.

**1054-identity elements — evoke as classes only**: the triadic-hammer + turn
head class; the drum-motor Spin entered by the falling-third joint; the
Y-P-P-K-Z Epilog order with beat-3 terminal Z; 3:4:3 + tutti:solo 1:1 + far
point at 0.6–0.7; mediant-minor far point + third-relation splice; the
head-quote ladder and one-beat head-canon; the cadenza gate. *Evoking = same
class parameters, different instances. If a listener who knows BWV 1054 says
"this is that kind of piece" — success. If they can hum along — failure.*

**Never reproduce**: any multi-bar literal pitch string from any witness, at
any transposition, with matching rhythm; the actual theme as a connected
utterance, even ornamented or re-metred; the signature event chain at pitch
(D-major hammer head + A5 drum chain + F♯m far point in one artefact).

**Reviewer test** (mechanical, run on every generated piece against the
witness extracts): encode every voice as (interval-to-next,
duration-ratio-to-next) pairs; slide every window of 8 consecutive intervals
(9 notes) over the same encoding of every witness voice; exact interval+rhythm
match = FAIL (plain-scale and full-triad-arpeggio windows whitelisted);
additionally any ≥6-interval identity between the generated head pair and the
1054/1042 head = FAIL. Matching limb order, beat-3 landings and gearbox profile
is compliance, not plagiarism: **figures, contracts, proportions and joints are
grammar and must be reused; pitch strings are evidence and must never be.**
