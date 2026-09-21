---
id: 504
slug: episode-arpeggio-peaks-one-note-above-the-voice-compass
severity: medium
disposition: implemented
scope: episode (the certified-arpeggio realiser and its register seat), planner.register (the apex the frame plans)
rules: [L003, E010]
blocked_by: []
---

# An episode's certified arpeggio peaks one note above the voice's compass

## Problem

This is the RESIDUE of #0481, split out once that finding's dominant cause turned out to be
something else. #0481 was filed as "an episode's figuration sounds above the voice's compass",
measured at 122 range errors in 16 of 200 pieces. Root-causing its own worked case showed the
faults were in the CLOSE, not an episode: the retrieved Bach final could not be seated inside the
compasses at any whole-octave shift. Fixing that (2026-09-20) took a comparable 160-piece sweep
from 122 errors in 16 pieces to **one error in one piece** -- and that one IS the episode class
#0481 described, so it is recorded here rather than left inside a finding whose diagnosis has been
corrected.

An episode's `plain certified arpeggio` reaches one note above the voice's compass. The apex the
register frame planned is also exceeded, so two bounds are missed, not one. `range` is a hard error
(E010), so the piece is unfit for audition on a single note.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key C --seed 1009 --no-pdf --mechanical --out <dir>
```

`bar 36 beat 1.5: [error] range -- soprano: F#6 is outside this voice's range F1-F6`.

The bar is the head of `L2 Episode bars 36-37 C -> C device=dominant_prep`, realised as
`rep 0, kadenz skeleton, 4 of 4 skeleton notes: plain certified arpeggio`. Voice 0 sounds
D6 **F#6** D6 A5 D5 F#5 A5 F#5 D5 -- a D-major arpeggio whose second note, MIDI 90, is one
semitone over the F6 ceiling (89). The frame plans `apex v0=85` (the trace's `R1 Register frame`),
so the realised peak is 5 semitones above the plan as well as 1 above the compass.

## Coverage

1 note, in 1 of 160 pieces (invention, duetto, sinfonia and canon x C, G, Am, Dm x seeds
1000-1009), measured 2026-09-20 on the #0481 fix. It is the only `range` error left in that set,
and the only error at all in that piece -- so it costs one otherwise-clean piece.

## Fix sketch

The arpeggio's octave is chosen where the certified skeleton is seated, and nothing holds the
REALISED peak to the voice's compass or to the frame's planned apex. Hold it at source (never by
transposing the result afterwards, D008; never by dropping a figure, L030 -- refuse the seat and
choose another). The register frame's apex is the tighter of the two bounds and is the one the
piece was planned against, so an arpeggio that overshoots it is already off-plan before it is out
of range.

Note `episode_planner_octaves._assign_octaves` calls `nearest_register_octave` WITHOUT its
`compass` argument, although that parameter exists and is used on the dominant-pedal path (#0438).
That is the obvious first place to look; whether the fault is there or in the arpeggio realiser
downstream of it has NOT been traced, and this finding does not claim it is.

## Why its own session

It is a different subsystem from the close #0481 fixed, at a hundredth of the rate, and the fix
reaches every episode's register seat -- the neighbourhood of #0466 (hand spacing lurching between
entries and episodes) and #0439 (the operator's ear on invention episodes), either of which may
share the seat. Low severity: one note, one piece in a hundred and sixty.


## ROOT, TRACED AND MEASURED (2026-09-20 drain) -- and it is NOT the octave assignment

The fix sketch above points at `episode_planner_octaves._assign_octaves` calling
`nearest_register_octave` without its `compass` argument. **That is not the cause**, and the seat is
not chosen there at all: a `plain certified arpeggio` is seated by `render_certified_arpeggio`,
which ranks candidates through `rank_seated_refusing` -> `certify_slice.seat_faults` -> `check_piece`
with `_voice_ranges` -- the actuators' real compasses, and `range` IS in `_SEAT_HARD_KINDS`. The gate
is present, correctly wired, and it passed this seat.

**It passed because it judged a different note.** Instrumenting the winning candidate at the
repro's rep (invention C/1009, episode bars 36-37, `device=dominant_prep`, rep onset 35):

| | voice 0 (soprano), first four notes |
|---|---|
| what the SEAT GATE realised | 86, **89**, 86, 81 |
| what the piece RENDERED | 86, **90**, 86, 81 |
| compass | (53, 89) |

One semitone, on one note, and it is the whole finding. The slot is **V/V -- a D major chord in C**.
The candidate is built in DEGREES (`_chord_at` returns `scale.index(slot.root_pc) + 1`, so the chord
is "degree 2" and its third is degree 4 = F), and `theory.harmony_realise.realise_statement_voices`
spells those degrees in the plain key: F natural, MIDI 89, exactly ON the ceiling, no fault. The
renderer then applies the slot's raised natural and sounds F#, MIDI 90, one over.

So the arpeggio's own model of this chord is **D minor** while the piece sounds **D major**. The
range error is the visible symptom of that; every other check `seat_faults` runs -- parallels,
dissonance, masked resolution -- is being judged on the same mis-spelled surface wherever a grid
chord carries a raised natural. That is why this is no longer `low`.

`_all_slots_diatonic` does not catch it: off a modulating episode it is called with
`whole_chord=False`, so it tests only that the chord's ROOT is diatonic. D is; its third is not.

### What a fix has to do, and why it was not done here

`realise_statement_voices` ALREADY takes what is needed: an optional fifth element on each voice,
`alterations: list[int] | None`, a per-note chromatic delta, documented as byte-identical when absent.
So the shape of the fix is to build the arpeggio's candidate voices carrying the slot's alteration
per note, and the gate then judges what will sound.

The obstacle is where the candidates are built. `counterpoint.arpeggiate.arpeggio_dovetail_candidates`
works purely in degrees and receives only `chord_at: (onset) -> (degree, slot_start)`; the pitch
classes, and therefore `raised_natural_pcs`, never reach it. Threading the alteration means changing
that contract and every SliceVoice construction site in a module the certified-exchange path shares.

Two narrower routes were considered and REJECTED, so they are not re-proposed:

* **Tighten the seat compass by a semitone.** A magic margin for a case that is not about margins.
* **Pass `whole_chord=True` always**, so a chord with any non-diatonic member declines the arpeggio.
  It would remove the symptom by removing the music: every secondary-dominant episode rep would fall
  through to the joint path, and the arpeggio the renderer spells there is CORRECT -- a proper D
  major. Only the gate's copy of it is wrong.

The repro is unchanged and still fires on master (`invention C/1009`, bar 36 beat 1.5, F#6 outside
F1-F6, the piece's only error).

## BLAST RADIUS MEASURED (2026-09-21), and this finding's own obstacle is overstated

The section above says threading the alteration means "changing that contract and every SliceVoice
construction site **in a module the certified-exchange path shares**". Measured over the tree, that
is not so, and the fix is a great deal narrower than it reads.

**1. The realiser is already tolerant, by construction.** `theory.harmony_realise.
realise_statement_voices` reads its voices positionally and takes the alteration as an optional
fifth element:

```python
degrees, durations, pls, anchor_oct = vt[0], vt[1], vt[2], vt[3]
alterations: list[int] | None = vt[4] if len(vt) > 4 else None
```

So a 5-tuple is legal at every one of its twelve call sites today, and a 4-tuple stays
byte-identical. `SliceVoice` is a tuple ALIAS with zero constructor calls, and
`certify_slice.slice_faults` passes `voices` straight through without unpacking. Nothing on the
shared gate path has to change at all.

**2. `chord_at` lives in exactly two modules.** `counterpoint.arpeggiate` declares and consumes it
(seven mentions, all internal), and `episode.render_certified_arpeggio` builds the single closure
that is passed in. `counterpoint.arpeggiate` has exactly ONE importer -- that renderer.

**3. The certified-EXCHANGE path does not share it.** `render_certified_exchange` imports
`dovetail_candidates` from `counterpoint.diminish`; the arpeggio path imports only `_draw_fill` from
it, a RHYTHM helper that takes no voice tuples. The one 4-tuple destructuring in the tree,
`diminish.support_line` (`degs, durs, pls, anchor = structural`), is reached from the exchange
renderer and never sees an arpeggio candidate. The two paths share a rhythm draw, not a voice
contract.

**So the change is: `chord_at` carries the slot's alteration beside its degree, `arpeggiate` builds
its carrier voices as 5-tuples, and nothing else moves.** Two modules, one closure, one tuple width.
The "every construction site" worry was measured and is not there.

### What is still true, and is now the real cost

The fix makes the seat gate judge what will SOUND, so wherever a grid chord carries a raised natural
under an arpeggio the gate will rank candidates differently and may refuse the seat it takes today.
That changes the realised surface of every secondary-dominant arpeggio episode in every imitative
genre -- not a fault count, a texture. So the fix is cheap to write and its VERIFICATION is the
expensive half: a sweep to count how many of the 160 pieces move, then blind Bob on one that does,
before it is merged (`dont-merge-ear-gated-texture-changes`). That, not the contract, is what this
finding is waiting on.

The two narrower routes recorded as REJECTED above stay rejected.

## Resolution (2026-09-21) -- fixed, and my own blast-radius survey above was wrong

The change is what the root section said it should be: the seat gate is given the slot's alteration
so it judges the notes the renderer will write.

* **`counterpoint/arpeggio_alteration.py`** (new, 16 SLOC). `slot_alteration_at(grid, scale)`
  returns a closure giving the semitone delta a slot imposes on a diatonic DEGREE -- +1 where that
  degree's natural pitch class is in `raised_natural_pcs`, else 0. That is
  `counterpoint_spelling.realised_midi`'s rule asked at the degree level, so the candidate is judged
  as the notes the renderer writes. `altered_slice` attaches the per-note deltas as the OPTIONAL
  fifth element and returns the four-tuple UNCHANGED when every delta is zero.
* **`counterpoint/arpeggiate.py`**: `_arpeggio_line` collects its note onsets and carries them
  through `altered_slice`; `arpeggio_dovetail_candidates` threads an optional `alteration_at`.
* **`episode/render_certified_arpeggio.py`**: builds the closure and passes it. Zero new statements
  -- the module sits exactly on the M008 cap, so the closure went to its own home rather than being
  crammed in.

### Where the survey was wrong, stated plainly

The 2026-09-21 blast-radius section above concluded "the certified-EXCHANGE path does NOT share the
voice contract ... two modules, one closure and one tuple width". **That was wrong, and the original
finding's warning was right.** The survey grepped for four-way unpacks by VARIABLE NAME
(`degrees, durations, pitch_levels, anchor`) and so missed `s_deg, s_dur, s_pls, _ = subject`. The
first compose after the change died on it:

```
ValueError: too many values to unpack (expected 4, got 5)
  render_certified_arpeggio.py:293, in _refusing_gate
  render_certified_exchange.py:182, in _sig
```

`render_certified_arpeggio` imports `_seat` AND `_sig` from `render_certified_exchange`, and both
unpack exactly four. Re-run as a SHAPE search rather than a name search, the tree has twenty-one
four-way unpacks and those two are the only ones an arpeggio candidate reaches --
`rank_seated_refusing` passes voices through opaquely to `seat_faults` and `realise_statement_voices`,
both already tolerant. Both were repaired to read positionally, which is what
`theory.harmony_realise` has declared the contract to be all along.

**`_sig` gained a latent correctness fix with it.** It is the cross-rep `literal_repeat` dedup, and
it claimed to signature "identical pitches" while ignoring alterations. Two reps alike but for a
slot's raise do NOT sound alike, so the alterations now join the signature.

### Measured: 112 pieces, before and after

Sweep: invention, duetto and sinfonia x C, G, Am, Dm x seeds 1000-1009 (120 attempted, 112
produced, the same 112 both sides).

| | |
|---|---|
| byte-identical | **101 of 112** |
| changed | **11** (all keep their bar count; +/-3 notes each) |
| total ERRORS | **20 -> 19** |
| total WARNINGS | 377 -> 377 |
| pieces whose (errors, warnings) changed at all | **1** -- the repro, 1 error -> 0 |

The repro's own bar, voice 0:

```
before  D6 F#6(90) D6 A5 D5 F#5 A5 F#5 D5     <- 90 is one over the F6 ceiling
after   D6 F#5 A5 F#5 D6 D6 A5 F#5 D5         <- same D major arpeggio, seated in compass
```

Determinism holds (A005): a second compose of the repro is byte-identical. Targeted tests green
(277 in the arpeggio/certified/exchange/diminish area, 7 new in `tests/arpeggio_alteration_test.py`,
the falsifiable pair being that a raised natural alters exactly its own degree and that a diatonic
line stays a FOUR-tuple). Lawcheck `--new-only` clean; every touched module measured under cap.

### The honest cost

**Eleven pieces' texture moved**, which is ear-gated territory. Blind Bob read the changed
invention C/1009 and was asked to look hard at bars 35-38 without being told why. On the changed bar
he said: *"harmonically it is fine -- a perfectly ordinary I-IV-V-I in C, approached by V-of-V at
bar 36. Nothing is out of key, no parallels, no false relations."* He refused the PIECE, for the
close's register break (now recorded in **#0417**), for wholesale literal repetition, and for the
episodes' voice-density inversion -- all three pre-existing and none touched here.

One real regression, small and stated rather than buried: the new seat puts **one adjacent repeated
semiquaver** in bar 36 (`D6 D6`) where the old had none. Bob flags repeated semiquavers elsewhere in
the piece as "a stutter" and did not flag this one. Bar 36's bare-octave collisions, which he did
flag, are **unchanged** -- two before, two after -- so they are not this change's doing.
