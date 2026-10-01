# Breath and attention: why continuous motion needs breathing points

A guide to one listening rule and the evidence behind it. Written 2026-10-01 from the operator's listening of the
spun genres (preludes, praeludia, prelude_arch) and the measurements made for the N-voice parts lane's stage BR
(breath pauses).

## 1 · The rule

> **"After 30 seconds of continuous motion, start looking for a place to place a breath."**
> -- the operator, 2026-10-01

His observation behind it: *"after 30-40+ seconds of continuous motion, I start to lose the thread."* And the fault
that prompted it, on hearing our spun pieces: *"All of them lack breath pauses, like inventions."* Measured, the
running voice of every spun piece checked (prelude_arch Eb_1016, praeludia D_7 and G_8, D/23) has **no rest at all**
from the first bar to the close.

Three properties make it a rule rather than a quota:
- **It is counted in TIME, not bars.** What the ear tracks is seconds at the piece's tempo. Twenty bars of 3/8 are a
  third of twenty bars of 4/4; at 4/4 and 90 bpm, 30 s is about 11 bars.
- **It is a trigger, not a spacing.** Before 30 s nothing is forced. After 30 s the next SUITABLE place gets the
  breath; the piece's own phrasing decides where.
- **It is a strong default, not a law.** Some pieces are meant as one unbroken arc (S3). The rule says where to
  start looking, not that a piece which never breathes is refused.

## 2 · What a breath is

**The exemplar** (the operator's choice): `invention_C_1008`, set SQ, bars 17 and 26 -- *"it breathes at bar ends 17
and 26"*. Both are the invention's light interior cadences (the `comma_cantizans` into G, the `comma_puntata` into
Em; the trace marks them "drawn light, not stamped"). In 4/4:

| Moment | What the notes do |
|---|---|
| Approach (beats 1-2) | the bass holds the dominant for half a bar; the upper voice slows to quavers (or a dotted crotchet and a quaver) |
| Arrival (beat 3) | both voices land together on the tonic, an octave apart; the bass moves 5 -> 1, the upper voice leading tone -> tonic |
| Release | both hold a dotted crotchet, then **both fall silent for the bar's last quaver** |
| After | the next phrase (a new entry, often a new key) starts on the downbeat |

His remark: *"our inventions have subtle cadences which are heard as breaths."* The breath is the cadence's
articulation -- the motion slowing into an arrival, the arrival held, and a short shared silence -- not a pause
inserted for its own sake.

**Where it goes** (his rulings, the same day):
1. **Phrase ends.** *"phrase ends sound just right."* Not every joint of the plan: a prelude's device blocks change
   every three or four bars, and a breath at each would chop the line.
2. **Only where the harmony already arrives.** A phrase end whose planned harmony moves dominant -> tonic gets the full
   gesture above. The harmony is never re-planned or a cadence stamped to make one (*"if the plan doesn't have one,
   breathe elsewhere"*).
3. **Elsewhere, the natural joint.** A phrase end with no V -> I (the preludes, mostly) gets the same landing and
   release on its own chord, without the cadential harmony (*"preludes probably don't have V-I, but they have
   natural points where a breath is appropriate"*).

## 3 · What Bach does

Measured for stage BR (two-voice motion preludes, the praeludium model BWV 850, the inventions; numbers are
diagnostics, never targets):

| Repertoire | Breathing |
|---|---|
| Two-voice motion preludes | the longest stretch in which NEITHER voice stops: median 9.7 bars, max 29.5. 13 of 20 movements have an interior cadence, about one per 19 bars; at the cadence they are **never silent** (0 of 29): they breathe by THINNING -- one voice, usually the bass, lands on a long note while the figure runs on (10 of 13), or the runner lands while the other hand takes over (7 of 13) |
| One-arc preludes | BWV 846 and 850 run about 32-35 bars unbroken; 889 runs 64 bars with neither voice resting; 7 of the 20 motion preludes have no interior cadence at all. These are the deliberate exceptions to S1 |
| Two-part inventions | no pause in both voices, 15 of 15: one voice breathes while the other runs (every stop, 58/58). In the 4/4 inventions some voice stops in a median 47% of bars and the longest stretch with no stop is a median 5.75 bars. Every interior cadence breathes (4/4: 7 of 7) |

**Our inventions differ from Bach's** in one respect the operator hears and likes: both voices stop together for a
quaver at each comma (S2). Bach's inventions never stop both voices at once; his preludes never fall silent at a
cadence. The shared quaver is our invention's own idiom, and it is the one the operator chose as the model.

## 4 · What the literature says

The research supports the MECHANISM -- no boundaries, no chunks, no thread -- more than any exact number. No study known
to us names 30-40 s as a threshold, but the operator's figure sits where moment-to-moment hearing must be organised
into larger units, and that organisation depends on boundaries.

- **The phrase scale: a few seconds.** Snyder (*Music and Memory*, 2000) places the melodic and rhythmic level at the
  limit of short-term memory, about 3-5 seconds per group. Anything longer must be chunked into long-term memory at
  the "formal level", and chunking needs boundaries -- rests, long notes, cadences, changes of material. Lerdahl and
  Jackendoff's grouping rules (*A Generative Theory of Tonal Music*, 1983) name the same cues as the marks of a group
  boundary. A breath supplies exactly such a boundary.
- **The form scale: tens of seconds and up.** Cook (1987) found that tonal closure has only a weak effect on
  listeners, confined to fairly short time spans, much shorter than most compositions. Tillmann and Bigand (1996) and
  Lalitte and Bigand ("Music in the Moment?", 2006) found listeners largely insensitive to large-scale structure: we
  follow music mostly locally.
- **In between:** with no boundaries, continuous motion is never chunked, so it does not hold together as a unit in
  memory, and long unbroken stretches have little else to hold them. That is consistent with losing the thread after
  half a minute or so.

## 5 · How Serenda applies it

- **The spun genres** (prelude, praeludium, prelude_arch): stage BR of the N-voice parts lane
  (`docs/Tier3_Design/nvoice_parts.md` S10.6 item 205, his rulings R-1..R-8 there) plans breaths at phrase ends by
  S1's trigger and S2's placement, before the runner (fill 1) is planned; the runner lands and releases at source and
  the second voice (fill 2) reads it. Design and its measured prediction: `output/nvoice_parts/br/` (working files).
  **Built so far: BR.0, the placement, planned and traced only** -- the breaths reach no note until BR.1.
- **Where** (`planner/phrase_breath_ends.py`): the PHRASE ENDS the plan states. On the device walk (prelude,
  praeludium) every interior phrase close, every device-block seam where the key or the runner changes, and every
  owner-turn hand-over (R-7, *"Yes, count them"*). On the arch, which has no phrase plan by measurement, the circle's
  SEAM -- the end of each ii station, read off the spin's own progression, before IV restarts the circle -- and the
  spin's and the head's ends; a hand-trade counts only where it coincides with one of them. Never a pedal span, a
  runner-alone span, or the body's last bar.
- **When** (`planner/phrase_breath_plan.py`, the walk): in TIME at the brief's tempo, through one declared clock
  (`theory/tempo_seconds.py`, the second sanctioned crossing of L028), in exact fractions. Once 30 s of motion have run
  since the piece's start or the last breath's barline, the first SUITABLE phrase end breathes -- unless a
  comma-capable one lands within 10 s after it (R-6, *"Prefer the comma"*), which then breathes instead; the clock
  restarts at the breath's barline. A phrase end the preference passes is never reconsidered. The look-ahead the critique proposed (a 40 s cap) was put to
  him and refused (R-8, *"No, keep 30 s rule"*): a stretch may overrun 30 s until a suitable phrase end comes.
- **Suitable and its tier** (`planner/phrase_breath_suit.py`): a phrase end whose last chord window is at least a
  felt beat, holds a perfect fifth (never a diminished chord), whose approach lies in the same runner's window, and
  whose span and silence fit at the piece's tempo (else the walk moves on; no breath is sized off the rule).
  The **comma** where the plan's own harmony already goes V -> I into a tonic window of at most two felt beats (his
  exemplar's half bar): the bass holds the dominant, the upper part closes 2 -> 7 -> 1. The **thinning comma** into a
  longer tonic window: the bass lands at the arrival and holds while the upper part resolves and settles a felt beat
  later. **Plain** elsewhere: the landing and release on the phrase end's own chord.
- **How long** (`planner/phrase_breath_geometry.py`): sized in FELT beats (a dotted crotchet in a compound /8 metre,
  3/8 included; a minim alla breve; else a crotchet) -- the landing at least the bar's second half before the barline,
  the span nearest the exemplar's 1.29 s and never over twice it; the joint silence the legal value nearest a quarter
  of the span (the exemplar's hold : release 3 : 1), never under a quarter second.
- **The constants** have one home, `src/common/constants_breath.py`: 30 s, the 10 s comma preference, the census's
  report-only 65 s ceiling, the exemplar's span and its cap, the release share and floor, the comma's two felt beats,
  the leading tone's approach positions, the tiers and the phrase-end kinds.
- **The trace** states it all (`planner/phrase_breath_trace.py`): one `L2br Breath plan` line per piece -- the clock,
  every phrase end in time order with its seconds, kinds, chord and verdict, and every stretch past 30 s -- and one
  `L2br Breath` line per breath. The arch prints them flat; the device walk's trace tree prints the plan line as a
  child of its root and each breath as a BREATH node under its device block.
- **Every genre** (BR.1, not built yet): a report-mode checker measures continuous motion in seconds between breaths, so any genre can be
  read against S1; a cross-genre census of our pieces and Bach's models measures where each stands today.
- **The inventions** already breathe at their two commas; nothing changes there.

## Sources

- [Cook, "The Perception of Large-Scale Tonal Closure", *Music Perception* 5/2 (1987)](https://online.ucpress.edu/mp/article/5/2/197/93875/The-Perception-of-Large-Scale-Tonal-Closure)
- [Snyder, *Music and Memory: An Introduction* (MIT Press, 2000)](https://monoskop.org/images/f/f3/Snyder_Bob_Music_and_Memory_An_Introduction.pdf)
- [Tillmann and Bigand, "Does Formal Musical Structure Affect Perception of Musical Expressiveness?", *Psychology of Music* (1996)](https://journals.sagepub.com/doi/10.1177/0305735696241002)
- [Lalitte and Bigand, "Music in the Moment? Revisiting the Effect of Large Scale Structures", *Perceptual and Motor Skills* (2006)](https://doi.org/10.2466/pms.103.3.811-828)
- Lerdahl and Jackendoff, *A Generative Theory of Tonal Music* (MIT Press, 1983): the grouping preference rules.
