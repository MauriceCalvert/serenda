# The scarlatti PHRASE PLAN -- phrases, material, texture and line decided per phrase

2026-10-10. Status: **P1-P4 BUILT and AUDIBLE (2026-10-10/11, S8-S9); H1, several heads per piece, BUILT and
delivered (2026-10-11, S11); #528 closed by the seed sweep (2026-12-06, S12).** The genre is `essercizio`
(`data/genres/essercizio.yaml`, `--genre essercizio`), renamed from `scarlatti` on 2026-10-11; "the scarlatti genre"
below means it. The operator approved the scope and
the order P1 -> P2 -> P3 -> P4 and asked for the interior-cadence probe first (S5 risk 1: no wall). S2.2's numbers are
RE-MEASURED (S5 risk 4, `tools/research/scarlatti_phrase_returns.py`) and corrected below. Grounded in the W4 studies
(`scarlatti_grips/studies/W4-01..W4-03`), the scarlatti genre's G1-G3d.2 design (`scarlatti_genre.md` S4), and the
code it names. Replaces the grip planner's stay/enter walk (G3d) and the figure plan's per-bar chain (G3); absorbs
G2 (phrase grammar), which was never built.

## 0. Verdict

The operator: *"it's unclear why chords are struck where they are, seems random."* The W4 studies show why, and the
cause is larger than the chords. **Scarlatti decides texture per PHRASE and per unit of MATERIAL; our generator has
neither unit.**

| | Scarlatti (69 sonatas) | ours (16 seeds, G3d.2p) |
|---|---|---|
| cadences per piece | 11.7 (one per ~7 bars); phrases median 5 bars [4, 7] | **2** (the double bar and the final): spans of 6-28 bars |
| material | 37% of phrases return an earlier phrase's material (14% the previous, 24% one further back), rising through the piece: new 83% / 59% / 39% by third (S5 risk 4's committed re-measure; the scratch 88% is refuted) | one head per piece; a per-bar STATE / RESTATE / FREE chain |
| chords | follow the material (a chorded earlier occurrence over two bars back: 51.5% vs 4.8%); a returning phrase keeps its source's chording 81-83%; start only at accents; never where nothing is accented | a per-hand stay / enter walk that reads only the bar's rhythm |
| line | phrases peak early (56% in the first third) and fall to the cadence; leaps 24% of steps, arpeggiating chord tones on dominants | an arch peaking mid-span (climax at 0.50); leaps 15% (FREE bars walk stepwise) |

So the design is a **phrase plan**: a new planner layer that segments the piece into phrases with cadences, gives
each phrase its material (new, or a return of an earlier phrase), and decides each phrase's texture and line shape
from that -- the four things the studies found decided at phrase level. Every number below is measured (W4), none
authored; the few still to mine are named in S6.

## 1. What we have (the code the design changes)

- **Form:** `composition_model/periodic.py` lays a binary spine (G1: `planner/binary_plan.py`) with TWO cadence stamps
  (the double bar, the final); each half is ONE figuration span (`FigurationSpec`), 6-28 bars. There is no interior
  cadence and no phrase.
- **Material:** one head per piece (the subject's Kopfmotiv, `L1 Head`); the figure plan (`planner/figure_plan.py`)
  draws each bar STATE / RESTATE / FREE from the mined bar-pair chain -- the bar is the unit, never the phrase.
- **Line:** `melody_fill.fill_line` (the `sequence_head` deployment) aims each bar at the gait's ARCH anchors
  (`_melodic_anchors`: the chord tone near the seated root plus the arch offset -- a mid-span peak); FREE bars walk
  stepwise to the next goal (`_walk_melody_pitches`).
- **Chords:** `planner/grip_plan.py` walks each hand's chain (stay / enter, one sonata's row, capped by G3d.2a); the
  surface (`surface_grip*`) chooses the pitches -- that half is sound and is KEPT.
- **Bass:** `beat_bass`, the priced line (G3d.2p) -- kept.

## 2. The phrase plan (new: `planner/phrase_plan.py`, drawn once per piece, A005)

### 2.1 Phrases and their cadences (G2)

Each half is divided into phrases of measured lengths (the experts' phrase marks: median 5 bars [P25 4, P75 7], 1-4
bars 40%, 5-8 bars 43%, 9-16 bars 15%, 17+ 2%), each closing on a cadence of a type drawn at its measured rate for its
position (HC / PAC / IAC / deceptive / evaded, by position in the half and key area -- to mine, S6). The two existing
stamps stay (the double bar, the final); the interior closes are LIGHT cadences in the span's own key (periodic's
`phrase-antecedent` half close already exists; an interior PAC / IAC slot is the cadence planner's question, S5 risk
1). A phrase is then the planner's unit for everything below; the figuration span becomes the run of bars between two
cadences (several per half, as Scarlatti's).

### 2.2 Material per phrase

Each phrase is NEW or a RETURN, drawn at the measured rate for its position in the piece (re-measured, S5 risk 4,
at a 0.4 similarity threshold whose shuffled control finds 0-1%: first third new 83%, returns of the previous phrase
12%, of an earlier one 5%; middle third 59 / 16 / 25%; last third 39 / 13 / 48%), with the binary RHYME a structural
return: 51% of the phrases in the second half's last third return a first-half phrase. A return keeps its source's
length 69% of the time, sounds in another local key 49%, at the same degree 50% (an octave away 26%), and matches a
median 77% of its source's points (P10 33%, P90 100%).

- A NEW phrase draws its own HEAD (several per piece, as Scarlatti's sonatas have -- G3's "one head per piece" gap)
  and its own figure cells (the mined right-hand bar rhythms) -- its MATERIAL.
- A RETURN copies its source's material: the head, the figure cells, the RESTATE / STATE pattern of its bars, its
  texture (2.3) and its line contour (2.4), transposed to its key (a diatonic shift in the local key: the W4 points
  measured restatements this way). The fuzziness Scarlatti allows (60-100% of points kept) is a measured variation
  rate (S6), not exact copying.
- Within a phrase, the existing bar chain (STATE / RESTATE / FREE) still draws the bar-to-bar figure -- but only for a
  NEW phrase; a return reuses its source's bars (the scorecard: ours vary figures 6.4 per ten bars, Scarlatti 4.5 --
  he restates).

### 2.3 Texture per phrase (replaces the grip walk)

The decision moves from the bar to the phrase, in three layers, each a W4 finding:

1. **Material:** a RETURN takes its source's chording (a chorded source -> chorded 88%, a plain one -> 31%), restated
   onset for onset on the aligned bars (W4 Part A: distant aligned onsets 51.5% vs 4.8%).
2. **Accent:** a NEW phrase draws, per hand, whether it chords (69% of new phrases chord somewhere; per hand to mine),
   and WHERE its chording starts: at its first downbeat after the previous phrase's cadence (the left hand's
   repeated-chord accompaniment, W4-02's reading), or at the cadential approach (the cadential 6/4 and V7, a
   suspension) -- weighted by the W4 scorecard's held-out model (P(chord | context), calibrated; the table mined
   from `scarlatti_chord_predict.py`'s fitted coefficients, S6).
3. **Persistence and exclusion:** once begun, chords continue along the pulse to the phrase's end or to a leap or a
   run of 16ths; and a chord is NEVER placed on an excluded onset (no harmony change with stepwise or passing motion,
   off the beat grid, the other hand holding while this one runs short values, a bar of seven or more onsets) -- a
   construction rule of the grip plan, like G3d's member rule: the plan never offers those onsets.

The grip SURFACE (candidates, targets, the joint search, the contract) is unchanged: it receives a different plan.
G3d.2a's role-and-legal target, its cap and its class chain stay; the cap becomes the phrase boundary.

### 2.4 The line per phrase (replaces the arch)

- **Contour:** each phrase's goals follow a measured CONTOUR instead of the gait's arch: the peak at a drawn position
  (phrase peak position: median 0.26 [0.06, 0.61]; 56% in the first third), about three bars before the cadence, then
  falling to the cadence's departure (which G3 already aims the span's last bar at); the range drawn by phrase length
  (15 / 17 / 19 / 23 semitones for 1-4 / 5-8 / 9-16 / 17+ bars). A RETURN keeps its source's contour, transposed.
- **Leaps:** a FREE bar no longer walks stepwise everywhere: on dominant and applied-dominant harmony, with the line
  on a chord tone, it ARPEGGIATES (leaps between chord tones, continuing the leap down after a leap), at the measured
  rate (W4-03: held-out 54-74% where the base is 22-24%); a non-chord tone is reached by step (a leap onto one: 0-13%).
  Target: Scarlatti's 24% leaps per step (ours 15%).

## 3. A005, L017, contracts

- Every new random choice is the planner's (phrase lengths, cadence types, new / return and its source, heads, the
  texture draws, contour peaks, arpeggiation draws) on salts of their own; the surface reads the plan and draws
  nothing.
- One authority per fact: the phrase is `phrase_plan`'s; the material identity (which phrase a return restates) is
  the plan's, read by the figure plan, the grip plan and the line; the exclusion predicates are written once (a
  `common/` module the miner and the planner share, as `grip_classes` is).
- Every gait genre and every other periodic genre is byte-identical: the phrase plan is drawn only when the genre names
  it (`plan_models:`), as G1's binary plan.

## 4. Stages (each audible, each with its written prediction, the W4-03 scorecard as part of its gate, Bob, and a
16-seed sweep -- finding #528, now the Q1 set `ES`, S12)

| Stage | What | The scorecard must move | Bob listens for |
|---|---|---|---|
| **P1** phrases and cadences (G2) | 2.1 | cadences 2 -> ~12 per piece; phrase lengths median 5 | phrases he can hear end; no "stalled middle" |
| **P2** material | 2.2 | figures per ten bars 6.4 -> ~4.5; literal returns appear; the rhyme | returns he recognises; less "wallpaper" |
| **P3** texture per phrase | 2.3 (grip walk replaced) | chord placement held-out log-loss under the W4 model; zero chords on excluded onsets; RH chord share toward 12% | chords that "belong"; no random-sounding chord |
| **P4** line contour and leaps | 2.4 | leaps 15% -> ~24%; climax 0.50 -> ~0.26; range 28 -> ~32 | the "caged treble" gone; phrases that fall to their cadences |

P1 first: everything else needs phrases. G3d.2's paused C4 / C5 (re-struck chords) fold into P3 (the re-strike is a
texture decision inside a chorded phrase, at the row's measured rate).

## 5. Risks and walls

1. **Interior cadences -- PROBED 2026-10-10: NO WALL.** An in-process patch of `periodic.plan_spine`
   (`output/build_scratch/p1_probe_one.py`) stamped a light close every 6 bars of each half (alternating
   phrase-antecedent HC and span-end PAC, each in the journey's key at its bar) on C/1, G/2, Am/2, Dm/4, Em/7, D/11,
   Gm/8, Am/13: 7 of 8 composed with 0 ERRORs (6-9 interior closes each), warnings no worse than the tree's but for
   one new kind, `unrooted_arrival` at every half close. Gm/8 refused (LH MIDI 66 over a compass top of 65). Both
   were DEFECTS the probe surfaced, fixed at source (S8): the half close's grid planned a lone V over a stamp whose
   bass opens on the tonic; `beat_bass` tested the compass on the unspelled pitch (F 65, sounded F# 66). With both
   fixed, all 8 composed clean.
2. **Several heads.** The subject source composes one subject per piece on demand; several heads need either several
   subjects or heads derived from one (Scarlatti's new phrases are often new figures, not new subjects). P2 measures
   which.
3. **Fuzzy returns.** A return copies 60-100% of its source's points; the variation rate and kind (which notes change)
   are to mine; copying exactly would over-restate (the checker's `literal_repeat` binds three identical bars).
4. **The phrase-material numbers -- RE-MEASURED 2026-10-10** (`src/analysis/phrase_returns.py`,
   `tools/research/scarlatti_phrase_returns.py`; 994 expert phrases, 69 sonatas; a shuffled-levels control finds 0-1% returns
   at every threshold). The scratch figures were wrong: 37% of phrases return (not 88%), and new material spans the
   whole piece, thinning toward the end (83 / 59 / 39% new by third), S0 and S2.2 corrected. S2.3's
   texture-by-material numbers came from the same scratch pass and are re-measured with P3.
5. **#528** (2 of 16 seeds refuse, 3 carry checker ERRORs, all on master): every stage gates on 16 seeds, so #528's
   causes are met early; its register and bass ERROR causes may need fixing before P1's gate can pass. (Closed
   2026-12-06, S12.)

## 6. Still to mine (each a committed tool, verified)

- Cadence type by phrase position and key area (tCadence x tScoreMark), and phrase lengths by half.
- The material plan: new / previous / earlier by position (S0, re-measured), the rhyme's share, the return's
  transposition (diatonic shift) and its variation rate (points kept).
- Texture per phrase per hand: P(chorded | new), P(chorded | return, source chorded / plain), where the chording
  starts inside a new phrase.
- The W4 chord model as a table (feature weights by population) for P3's placement weights.
- Leap rates by harmony (dominant / applied / other), line role and previous step, for P4.
- Phrase contour: peak position and range by length (S2.4, committed from `scarlatti_line_shape.py`).

## 7. Decisions for the operator

1. **Scope and order:** this design absorbs G2 and replaces both the figure chain and the grip walk -- a larger change
   than G3d.2 was. Agree to the order P1 -> P2 -> P3 -> P4, P1 first?
2. **P1's probe first:** probe the cadence planner for interior light closes (S5 risk 1) before designing P1 in detail?
3. **G3d.2 C4 / C5** fold into P3 (no separate build)?

## 8. P1 as built (2026-10-10)

**The plan** (`planner/binary_phrases.py`, `binary_phrases_load.py`; the table `data/mined/scarlatti_binary/
binary_phrases.yaml`, mined by `tools/research/mine_binary_phrases.py` through `analysis/phrase_cadences.py`, reported by
`tools/research/scarlatti_phrase_cadences.py`). Measured from the experts' 809 cadence marks over 136 halves: cadences per half
median 5 [4, 8], one per 7 bars [4.4, 9.5]; the gap between successive closes median 5 bars [3, 8]; interior closes
HC 36% / PAC 34% / IAC 22% / DC 5% / EC 3%, by third of the half HC-heavy in the middle (54%) and PAC-heavy in the last
(53%). Each half's interior closes are drawn at the measured gaps -- the structural close is the half's last gap, so
the last phrase follows the same distribution -- each of its third's measured type (the evaded close, 3%, has no
gesture). `periodic.plan_spine` stamps them after the medial on the shared cadence stream (A005); the binary
invariant finds the medial by bar, not by position.

**The gesture** (`data/cadences/templates.yaml` `arrivo_*`, `cadence/cadence_interior_draw.py`): D017 permits interior
closes where idiomatic -- Scarlatti closes 11.7 times a sonata -- and requires them LIGHT, thinned not halted (#0490):
the scarlatti genre carries them (`carry_interior_cadence: true`). In 3/8 a carried close is a DOWNBEAT ARRIVAL: its
bass one degree (the tonic; the sixth of a deceptive close; the dominant of a half close), rooted on the downbeat and
held two quavers, the soprano landing on a tone of that chord and moving once within it, both hands releasing on the
last quaver; its approach is the span's last bar, which closes on the dominant (`periodic._arrival_close`), its bass
the dominant's root (`surface_beat_bass`: an authentic close's definition) and its last melody note a step from the
arrival (`melody_fill._clausula`, now `surface/melody_landing._clausula`). The grid plans the arrival's one harmony; the members are drawn without repeating
one while another is fresh, and once spent, never the most recent. The double bar keeps its comma; the final its
family.

**Defects surfaced and fixed on the way** (each with a falsifiable test): the half close's grid (I -> V, every metre);
`beat_bass`'s compass on the spelled pitch; a bass may not hold a key the right hand strikes (Bob's BLOCKER, Am/5 bar
47: unplayable by one player); D006's palindrome guard reads a line of five notes or more over two bars or more (a
neighbour or a turn is a figure: the short spans sang C B C); a run's next chord tone is searched by step from the
note, not in a window fixed on the bar's root (F/12: `min()` of nothing); the opening's rooted bass wins over the
span-close seam force on a one-bar first span.

**The screen** (18 pieces: the four and seeds 1-16, `output/p1/screen5/`): 17 compose. The only ERRORs are #528's
(D/3 bar 6, F/4 bar 65, both identical before P1); F/12 refuses with #528's lead register (MIDI 93). Cadences per piece
median 11 [7, 15] (Scarlatti 11.7), the gap between closes median 4 bars [3, 6] (his 5 [3, 8]). Warnings are no worse
than before P1 (`unrooted_arrival` 1 -> 0, `parallel_perfect` 0).

**Bob** (three rounds, blind, BLOCKER / FLAW / TASTE). Round 1 (C/1, Am/5, Dm/14): one BLOCKER (Am/5 bar 47, fixed:
the held key above) and two FLAW causes on every read -- the closes all one gesture and final-sounding, the half
close a bare fifth -- fixed by the measured types and the leading-tone half arrival. Round 2 (the four): no BLOCKER;
one cause on all four -- every close landed its tonic on the second quaver after a dominant downbeat (the span had
already walked V | I), "no close both on the downbeat and in root position" -- fixed by the downbeat arrival. Round 3
(the four, final): no BLOCKER. **What remains, recorded (FLAW, the operator's ear to rule):** the closes still read as
too many and too alike -- "both hands silent on beat 3 ... ten times; the piece keeps stopping" (G/2), "the same
closing formula over and over" (Dm/4) -- now on the release and the count, not the landing. Its causes, for a P1b if
his ear agrees: the arrivals all RELEASE (Scarlatti often elides: the next phrase starts on the arrival's own bar);
the two-bar gaps (14% of the corpus's) put two arrivals three bars apart; and the material between them is one
figure plan for the whole piece -- P2's subject. Also unchanged by P1 and named by Bob: a binary plan drawing the
`half` medial never leaves home (Dm/4, Am/5: G1's plan), the left hand never leads, thin final cadences.

## 9. P2-P4 as built (2026-10-11)

Each stage measured its numbers first in a committed tool (the scratch S0 / S2.2 / S2.3 numbers were refuted, S5
risk 4), mined into the one phrase table (`data/mined/scarlatti_binary/binary_phrases.yaml`,
`tools/research/mine_binary_phrases.py`), drawn by the planner on salts of its own (A005), screened on 18 pieces, scored, and
read by Bob in the dark.

**P2 -- material** (`planner/binary_phrases.py`, `planner/phrase_material.py`; measured by
`analysis/phrase_returns.py`, `tools/research/scarlatti_phrase_returns.py`). Each interior phrase is NEW or a RETURN of the
PREVIOUS / an EARLIER interior phrase at the measured rate for its third of the piece (83 / 12 / 5%, 59 / 16 / 25%,
39 / 13 / 48%); a return keeps its source's length and close and takes, bar for bar, its figure-plan and grip rows and,
span for span, its progression -- in its own key and register, so it restates fuzzily, as the experts' do. The RHYME
(the second half's last phrase restating the first half's, at 39%) where the half has room. Never a third consecutive
statement of one material (D019: the first screen's Dm/6 looped one bar four times). Screen: figures per ten bars
6.1 -> 5.6 (Scarlatti 4.5); errors only #528's. Bob (G/2, D/11, Am/5, C/1): no BLOCKER; the returns are recognised,
the large-scale ones help ("the closing theme in G ... the best-judged return"), a long return at the same pitch reads
as wallpaper, and the homecoming rhyme is often missing (FLAWs, recorded: P2b -- returns transposed, the rhyme as the
closing group rather than one phrase).

**P3 -- texture per phrase** (`planner/grip_plan_phrases.py`, `planner.grip_plan` step 8; measured by
`analysis/phrase_texture.py`, `tools/research/scarlatti_phrase_texture.py`). Over the experts' new phrases the right hand chords
in 57%, the left in 44%; a return chords 92% / 82% when its source did and 20% / 10% when not (P2's copy); the first
chord falls at the phrase's opening ~60%, mid-phrase ~25%, at the cadence's approach ~14%; from it ~73% of bars chord.
The grip walk now draws, per phrase and hand, whether it chords, where it starts and a persistence from the sample;
the stay/enter walk and G3d.2a's passage cap retire for a phrase-planned genre (the onsets, the right hand's class and
restatement copy unchanged). Screen: RH chord share 0.030 -> 0.044 (Scarlatti 0.118); errors only #528's. Bob (C/1,
Am/5, G/10): no BLOCKER; "the placement follows the phrase ... placed, not random", the right hand's chords "belong";
FLAWs recorded: the arrivals stay unchorded (thin cadences), the left hand thick mid-phrase. Not built: the exclusion
predicates of S2.3 (3) beyond the table's eligibility.

**P4 -- the line** (`planner/phrase_line.py`, `surface.melody_fill._arpeggio`; measured by
`tools/research/scarlatti_line_shape.py`, `tools/research/scarlatti_line_leaps.py`). The measurement CORRECTED the design: leaps do not
favour dominant harmony (a chord tone is reached by a leap 35.9% on dominant harmony, 35.4% elsewhere, a non-chord
tone 15.7%); what they follow is the broken chord's persistence (57% after a leap, 26% after a step). So each FREE bar
arpeggiates -- chord tone to chord tone, skipping one -- at 26% after a stepwise bar and 57% after an arpeggiated one,
any harmony; and each span's arch takes its own peak position (the phrase sample, median 0.26) and half its length
band's measured range. Screen: leaps 16% -> 19% (Scarlatti 24%), line range 26 -> 28 semitones (his 32), errors only
#528's (Em/15's now clean). **A surprise, recorded, not tuned (the hard stop):** the PIECE's climax moved later (0.55 ->
0.64; his 0.26). The phrase arches peak early, but the piece's highest note falls in whichever phrase draws the
tallest arch -- a long phrase, anywhere in its half. Scarlatti's halves peak early too (0.28): the phrase heights must
fall through the half, a half-level contour this stage did not measure. Bob on the four: no BLOCKER on any of the four (C/1, G/2, Am/2, Dm/4). The line, in his words: C/1 "not caged: it ranges D4 to D6 and does climb", singing in its stepwise sequences; G/2 "caged rather than singing ... the few passages that actually travel are where it breathes"; Am/2 "caged for the first 33 bars, a singing keyboard line only in bars 36-40 and 53-62"; Dm/4 "a caged keyboard line with two singing passages". The cause he names on three of four is ONE head cell stamped through the half (S5 risk 2, several heads: the next session's), not the arpeggios, which he reads as broken chords that belong; his other FLAWs are the stages' recorded ones (the key plan, thin cadences, crowded hands).

**Outstanding for the next session (recorded, not built):** P1b (elided closes; the closes' count reads as many), P2b
(transposed returns, the rhyme as a closing group), P3b (chords at the arrivals, the exclusion predicates), P4b (the
half-level contour), several heads per piece (S5 risk 2: one head stamped through a half "cages" the line, Bob on
Am/2; BUILT as H1, S11), the `half` medial that never leaves home (G1's plan), and #528 (its three seeds; cause 1, the
lead's register, fixed by H1).

## 10. His ear on the phrase plan (2026-10-11) -- the cadences and the tempo

*"they all have unusual cadences. scarlatti_Am_2 end of bar 6, end of bar 14, end of bar 20. the 3/8 pieces come out
ridiculously fast."*

**The cadences.** The 3/8 arrivals (S8) were AUTHORED, not measured: the right hand flicked up a third or a fifth after
the arrival and both hands fell silent on the last quaver. Measured now (`tools/research/scarlatti_cadence_bars.py`, the
experts' interior cadence marks in the 3/8 sonatas: 97 PAC, 59 IAC, 85 HC): the arrival falls on the downbeat
(85 / 97, 44 / 59, 58 / 85), the bass lands and HOLDS the bar (its commonest arrival bar), and the right hand never
stops (silent before the barline 0-2%) -- it lands and moves on through the chord (PAC 1-3-5 / 1-3-1, IAC 3-2-1, HC a
held 2 or 1 leaning onto 7). The six `arrivo_*` templates are now those shapes, filling the bar with no release.
Measured 7-6-5 half closes were not taken: descending, the speller takes the minor's natural seventh (a G natural over
an E-major dominant in A minor). Every phrase now runs on through its close, as his do -- which is also P1b's elision.

**The tempo.** The genre named no tempo, so Freude's Allegro derived quarter 132 in 3/8 (the felt beat a dotted
quarter by his ruling: dotted quarter 88, sixteenths 8.8 a second). The genre now names `tempo_term: Moderato`:
quarter 104, dotted quarter 69, sixteenths about 7 a second. Not a change to the tempo engine: his 3/8 ruling stands.

## 11. H1 -- several heads (2026-10-11)

**The measurement** (`analysis/phrase_heads.py`, `tools/research/scarlatti_phrase_heads.py`; the experts' 994 phrases, P2's
material reading). A phrase's HEAD is its first k upper-staff notes: signed diatonic intervals in the local key and the
rhythm over its shortest value. Each phrase's head is related to every earlier phrase's head (the strongest of: the
same intervals and rhythm / the same intervals / inverted / the same rhythm only / the same contour only / none), with
a CONTROL that relates the same head to the earlier phrases of another sonata in the same metre. At k = 4 (the
Kopfmotiv's length; k = 3 and 5 agree):

| | same | intervals | inverted | rhythm | contour | none |
|---|---|---|---|---|---|---|
| NEW phrase vs any earlier | **14%** | 3% | 2% | 53% | 8% | 21% |
| NEW vs the piece's first phrase | 4% | 1% | 1% | 30% | 7% | 58% |
| control (another sonata) | 1% | 2% | 3% | 43% | 13% | 37% |
| RETURN vs any earlier | 64% | 2% | 0% | 27% | 2% | 4% |

A NEW phrase brings a NEW melodic head: 86% of them restate no earlier head, and the derivations S5 risk 2 asked about
(inversion, contour) sit at or below chance -- a new head is not made from an old one. The rhythm is shared barely
above chance (53 vs 43%): it is the genre's common figure rhythm, which the figure plan already draws, not the head's
identity. 14% of new phrases do open on an earlier phrase's head (14 times chance), a third of those the piece's
first. The returns validate the reading (64% keep their source's head). Distinct heads per piece: median 9 of 14
phrases.

**The design.** D020 binds: thematic material comes from the subject source, never a raw head gesture. So a NEW phrase
sings the Kopfmotiv of a SUBJECT OF ITS OWN, composed on demand like the piece's first (the brief's seed salted by the
phrase); the first phrase keeps the piece's subject. A RETURN sings its source's head. A new phrase REUSES an earlier
head at the measured rate (the table's `heads`, `planner/binary_phrases_heads.py`: new phrases, reuses, reuses of the
first), the first phrase's at its measured share, otherwise one of the other earlier heads. The owner per phrase is the
phrase plan's (`planner/phrase_head_owners.py`, its own salt, A005); `periodic.build_spans` composes one subject per
owner (`composition_model/periodic_heads.py`) and hands each span its phrase's head on its own `GaitVariant` (the
surface already reads the head per span). The head gives the
SHAPE only, as before: rhythm, roles and cells stay the figure plan's.

**Prediction (written before the build).** The first phrase's bars are byte-identical (its head is the piece's
subject's, unchanged); from the second phrase on, the right hand moves in every STATE bar of a new phrase with a new
head and in the walks after them -- most of the body's right-hand notes, well over E011's 2%. The left hand moves only
where `beat_bass` prices against a moved melody. The figure plan, phrase plan, grips and cadences are untouched, so
cadences per piece, figures per ten bars and RH chord share are unchanged (within the RH's moved pitches). Heads per
piece rise from 1 to about the count of new-material owners (~6-8). Must NOT appear: a new checker ERROR kind, a
compass refusal (`melody_skeleton` reserves each span's own head reach), a subject-source assert. Hard stops: any of
those, or a scorecard measure moving that the change does not touch.

**What the gate found (the prediction failed twice; each failure re-analysed, not tuned).** The screen is now 20
pieces (`output/build_scratch/screen.sh`: the four and seeds 1-16 on their seed-drawn keys; S8's 18-piece script was
lost with its worktree). Master composes 19 (seed 12 refuses), with two ERRORs (seeds 3 and 4, #528's
`masked_resolution`).

1. *Seven compass refusals* (the frame's "no octave places the figuration root", and the lead at MIDI 91). Every
   refused piece had drawn a head opening on an octave leap and climbing on (`[7, 1]`, `[7, 1, 1]`, `[7, 2, 2]`: 8-11
   steps), and master's seed 12 refuses for its own subject `[7, 1, 1]`. The reading was extended: Scarlatti opens a
   phrase on an octave leap often (15% of four-note heads hold a leap of 7+ steps), but his heads climb or fall at most
   **7 steps (P95)**, at every head length. So a head is LEGAL within the experts' bounds (the table's `heads`
   `reach_up` / `reach_down`), and an owner whose subject's head exceeds them sings the next subject of its own
   deterministic sequence (`periodic_heads.owner_heads`) -- the first phrase too, which cures seed 12.
2. *Am/2 then refused at bar 61* (MIDI 93) on a head within the bounds (`[0, 2, 0, 2]`): #528's first cause, met on one
   of the four. A STATE bar states its head from the bar's GOAL, the arch anchor up to `peak_steps` above the seated
   root, while the frame reserves only the head's reach above the root, and only a RESTATED figure was checked against
   the compass. A stated head is now born in compass (`melody_fill._head_in_compass`: stated from the chord tone nearest
   the goal that keeps it in, as a restatement already kept to the compass). Reserving the arch in the seat instead was
   rejected on paper: arch 7 + head 4 + cushion 3 leaves the peak bar no octave, the first refusal again. #528's repros
   Dm/6 and F/12 now compose (F/12 with its cause-2 ERROR).
3. *The scorecard's repeated notes went OUT* (0.062 -> 0.095; Scarlatti 0.028): the subject source's heads repeat
   notes far more than his -- 35% hold a repeated note (his 17%), 12.6% are ONE pitch said over and over, `[0, 0, 0]`
   (his 1.7%), a reciting pitch, the caged sound itself. The same P95 bound on the share of a head's intervals that
   repeat a note (his: 0.667) now excludes exactly those.

**As built** (screen `output/h1/`, 20 pieces): 20 compose; ERRORs only #528's cause 2 (seeds 3 and 4 identical to
master, and seed 12's `unresolved_struck_second` at bar 3, a kind #528 records). The four's first phrases are
byte-identical (the first differing bar is each one's second phrase: C/1 bar 7 -- its second phrase is a landing
bar -- G/2 7, Am/2 7, Dm/4 5); 27.7% of notes moved, the left hand about as much as the right (`beat_bass` prices
against the moved line -- more than predicted). Heads per piece: 5-9, median 7 (Scarlatti: median 9 distinct four-note heads in 14 phrases). Scorecard (ours
before -> after, Scarlatti 3/8): leaps 0.182 -> 0.200 (0.244), window range 17 -> 19 (19), repeated notes 0.062 ->
0.066 (0.028); worse: figures per ten bars 5.9 -> 6.2 (4.5: realised figures count new heads as new figures, so the
prediction "unchanged" was wrong), restated share 0.21 -> 0.19 (0.26), and the climax 0.24 -> 0.61 (0.26) -- the
piece's highest note now falls in whichever phrase draws the tallest arch AND head, P4b's subject (the half-level
contour), measured next.

## 12. #528 closed -- the seed sweep (2026-12-06)

**The sweep, before.** Master `eafaad994` composed 156 essercizio pieces (the four; seeds 1-16 and 17-91 on their
seed-drawn keys; seeds 1-56 on six rotating minor keys; #528's five repros). The repros of S5 risk 5 all composed clean
by then (H1 and the later stages had moved them). Six pieces failed, on four causes, each a band or an ERROR kind
the generator read only after the fact:

| Piece | Outcome | Cause |
|---|---|---|
| C/14, Bm/22, Cm/17 | `literal_repeat` (bass) | the moving bass loops one cell three times |
| G/4 | refused: lead MIDI 90 over the band's 89 | a bar opens on the chord tone nearest its arch goal, above the band |
| Bm/16 | `range` (soprano) F#6 | an interior PAC's 1-3-5 formula rises from a B5 departure over the harpsichord's F6 |
| Gm/51 | refused: `chord_stepping` cannot move | the topic's moving tune is seated five steps over an anchor near the top, at MIDI 93 |

**1. The bass loop.** `beat_bass` is a deterministic function of the lead and the harmony, so a chord held across
bars of 16ths (Cm/17 bars 13-14: the line sweeps the triad's three tones), a restated bar (Bm/22 bars 71-73) or
one-bar spans between identical `arrivo` stamps (C/14 bars 49-54: the stamp's held tonic completes the third copy)
make it loop. `literal_repeat` is an ERROR kind, so the line search is hard on it: `gait.gait_bass_priced.priced_line`
takes a REFUSAL, a predicate on a line prefix, and extracts the line as a depth-first walk under a warning budget
raised one unit at a time, so it returns the least-warning unrefused line, preference-first. The refusal
(`surface.surface_beat_bass_loops`) reads the checker's own finder (`checker.repetition.find_loops`, hard mode, L017)
on the bass as it will sound: the bass the piece already sounds before the span (spans, and the cadence stamps that
end by its start, as `driver_pipeline.cadence_notes` will sound them), then the prefix, and for a complete line the
stamp that follows. Without a refusal, or where the preferred line is clean, the walk is today's extraction byte for
byte. The walk is exact; its cost is bounded by the lines a refusal forces it through, which for a loop is a note or
two (24 beats under one chord: two refusals, 26 prefixes read).

**2. The bar's opening tone.** `surface.melody_fill._reached_anchor` opens a bar on the chord tone nearest its arch
goal within a sixth of the note before; a goal at the band's ceiling (G/4 bar 101, F6 over V) found F#6 nearest. The
opening tone is now chosen in the bar's compass, as a stated head already is (S11); in compass, the choice is the same.

**3. The cadence formula's compass.** An interior formula keeps the walk's departure (`planner.cadence_planner_octaves`'
note: the approach is planned against it). Its contour may carry it past the instrument, which is playability, a hard
bound: `planner.cadence_formula.formula_in_compass` seats it from the nearest octave of the departure that keeps it
inside (Bm/16: B4 D5 F#5), and the span's `departure` re-aims at the new first pitch, a plan-time fact.

**4. The chord-stepping seat.** A `chord_stepping` topic started on its anchor whatever the compass; the pedal's seat
already reserved its room (Gm/16). It now starts on the anchor where the first pair sits in the compass with a pair to
move on to (`two_tune_pairs.continues`: `next_pair`'s own test), else on the nearest chord tone, within an octave,
that does.

**The gate.** The sweep is the Q1 set `ES` (`data/selection/q1_sets.yaml`): 46 pieces, composed by
`tools\q1.py compose <out> ES`; a stage passes when every item exits 0 and every `batch_summary.txt` counts 0 errors.

**The sweep, after.** 156 of 156 compose, 0 checker ERRORs. Only the six pieces above moved (C/14 0.2% of notes,
Cm/17 0.2%, Bm/16 1.2%, Bm/22 1.9%; G/4 and Gm/51 composed for the first time); the other 150, the four among them,
are byte-identical. The Q1 confirming sets of every other genre are recorded in the log entry of this change.

