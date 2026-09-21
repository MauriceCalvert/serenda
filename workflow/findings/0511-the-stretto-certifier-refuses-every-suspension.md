---
id: 511
slug: the-stretto-certifier-refuses-every-suspension
severity: high
disposition: open
scope: subject_generator.subject_dcp_stretto._check_verdict (the strong-beat gate); every certified stretto and mirror-stretto offset in every frame; the duetto's peroration, the fugue when it ships
rules: []
blocked_by: []
---

# No certified stretto can contain a suspension, because the strong-beat gate rejects the offset

## Problem

Blind Bob has now refused four duetti in a row for one thing, in four different sets of words.

> **No suspension is possible, because there is no dissonance to prepare.** (#0503, the committed
> frame, `prize_C_21_20`)
> **There is no suspension anywhere in the stretto.** Nothing is prepared, held over, and resolved
> down. (the half-bar frame, `prize_C_16_12`)
> Six sonorities, six consonances ... **there is no dissonance at all, so nothing prepares and
> nothing resolves.** (the half-bar frame, `prize_C_3_04`)

#0503 read this as a property of the SUBJECT -- a line confined to one triad cannot disagree with
itself -- and proposed a frame whose subjects span two harmonies. That frame was swept, three
pieces were composed off it and Bob refused them all (see #0503). The property is not the subject's.
**It is asserted by the certifier, in four lines, and it applies to every subject equally.**

## Root

`subject_dcp_stretto._check_verdict`:

```python
if is_strong and interval_st in INVERTIBLE_CONSONANCE_ST:
    return False, 1, 0          # admitted
if is_strong:
    return True, 0, 0           # REJECT -- and the caller returns `reject` for the whole offset
```

`INVERTIBLE_CONSONANCE_ST` is `{0, 3, 4, 8, 9}` -- unison/octave, thirds, sixths. So on a strong
beat (`theory.metre.is_strong_beat_onset`: beats 1 and 3 of a 4/4 bar) the gate admits only
consonances, and one strong-beat dissonance anywhere in the overlap rejects the entire offset --
not costs it, rejects it.

A suspension is a dissonance on a strong beat. That is its definition. Run against the live gate:

| the dissonance a suspension sounds | interval class | verdict |
|---|---|---|
| 4-3 (perfect fourth) | 5 | **rejects the whole offset** |
| 7-6 (minor seventh) | 10 | **rejects the whole offset** |
| 7-6 (major seventh) | 11 | **rejects the whole offset** |
| 9-8 (major second) | 2 | **rejects the whole offset** |

So **no offset that would produce a suspension can ever be certified**, in any frame, for any
subject, at any delay. Bob is not describing a shortage of good material. He is describing the
gate's output, faithfully, every time.

## The system already knows better, in its own checker

`checker.piece_checker_dissonance._dissonance_justified` admits exactly what this gate refuses, and
names the three shapes: "suspension: the note SUSTAINS into *position* (attacked earlier) and
resolves DOWNWARD by step to a contiguous successor"; the appoggiatura; the accented
passing/neighbour. It is falsifiable, it is tested, and it takes the same inputs -- a voice's notes
and a position.

So the two halves of the system disagree about the same vertical: **the checker would pass a
realised suspension, and the certifier refuses the offset that would produce one.** The library can
only ever offer the surface the checker is happy with minus the one figure that makes a stretto
sound like counterpoint.

The gate is not wrong about UNPREPARED strong-beat dissonance -- that is a real fault, and species
counterpoint agrees. It is missing the preparation test that turns the same interval into the
central device of the style.

## Why this is the root of the cluster, not another sibling

`quality = consonant / total` and a hard strong-beat consonance gate together mean every property
that removes friction raises or preserves the score, and the one figure that creates friction
legitimately is refused outright. That single mechanism produces all four reported symptoms:

- **#0503** a subject of chord tones certifies easily -- it cannot sound a strong-beat dissonance.
- **#0497** a static tail certifies easily -- a pedal is consonant against anything.
- **#0498** the pair stalls together -- two stationary voices hold one interval.
- **#0509** a chain of parallel tenths certifies perfectly -- thirds and sixths are the admitted set.

Each was filed as a defect of the material or the ranking. All four are the gate's own shape
reflected in what survives it.

## What must be measured, and what the fix costs

**The measurement.** Bach's strettos, from the corpus: at how many strong beats does the overlap of
two subject statements sound a dissonance, and in how many of those is it prepared (the same pitch
tied or sustained from the preceding weak beat) and resolved down by step? The claim to test is that
the figure is common rather than incidental. Do not turn the result into a ratio target (operator,
2026-09-19) -- it decides whether the gate should admit a prepared suspension, not how many to aim for.

**The fix shape**, if the measurement supports it: `_check_verdict` gains the preparation test
`piece_checker_dissonance` already states -- a strong-beat dissonance is admitted when the voice
sounding it attacked earlier and resolves down by step to a contiguous successor, and rejected
otherwise. `evaluate_stretto_offset` holds both voices' `VoiceEvent` lists, so nothing new is needed
at the call site.

**The cost, stated plainly.** This ADMITS offsets that are refused today, so every frame's certified
set grows and the rungs move: `tour_de_force` and `grail` are queries over `stretto_offsets` and
`inversion_stretto_offsets`, so rows that are `rich` today can become prizes. Every frame needs a
re-sweep and a promotion, which is the operator's ruling, and the duetto's grail draw changes with
it. It is additive -- nothing certified today stops being certified -- which is the one thing in its
favour.

## Repro

No compose needed; the gate answers directly.

```
.venv\Scripts\python.exe -c "import sys; sys.path.insert(0,'src'); from subject_generator.subject_dcp_stretto import _check_verdict; print([(ic, _check_verdict(is_strong=True, interval_st=ic)[0]) for ic in (2, 5, 10, 11)])"
```

Every one returns `True` -- reject. For the audible form, any of #0503's three pieces.

## Related

- #0503: the frame experiment whose negative result led here; its own hypothesis is refuted there.
- #0497, #0498, #0509: the three siblings this explains.
- #0500: orthogonal -- it truncates the follower, which shortens the overlap this gate judges.

## Independently confirmed by the ear, down to the beat (2026-09-20)

Run 3 of the #0503 experiment pinned the frame's highest non-chord-tone subject (0.38 of its
sounding duration, with a C held from the tonic half across the bar's midpoint into the dominant
half) and removed the #0509 contour fault -- Bob: *"oblique then contrary throughout, no parallels
at all"*. He still refused it, and the reason is this gate read off the surface by someone who has
never seen it:

> in 48 bars of two-part counterpoint there is, so far as I can find, **exactly one dissonance that
> is prepared and resolved at a duration you could hear** ... [bar 44's compound major seventh] is
> the only dissonance of real duration in the piece, **and it is unprepared**.

The detail is the confirmation. That seventh sits on **beat 4**, which `is_strong_beat_onset` calls
weak in 4/4 (strong = beats 1 and 3), so the gate COSTS it (`_SEMITONE_COST = 4`) and admits it. Had
the same seventh been prepared -- tied from beat 3½ and struck on beat 3 -- it would fall on a strong
beat and the whole offset would have been rejected. **The gate admits exactly the unprepared form of
the dissonance and forbids the prepared one**, and that is what the surface sounds like.

His one-sentence root cause for the piece: *"it never displaces an entry and it never lets a
dissonance last long enough to need resolving -- so it fills the resulting vacuum by repeating bars."*

That is four blind refusals, on four different subjects across two frames, naming one thing.

## MEASURED against Bach (2026-09-20). The gate is not modelling his practice

The measurement this finding asked for is done, committed as a mine, and it is not close.

`tools/mine_strong_beat_dissonance.py --db <canonical.db> --slice <name>` censuses every
two-actuator movement of a slice at its metre's STRONG beats (`theory.metre.is_strong_beat_onset`),
and classes each dissonance by the three shapes the system's own
`checker.piece_checker_dissonance._justified_index` names. Artefacts:
`data/mined/{inventions,duetti}/strong_beat_dissonance.yaml`.

| | inventions (15 works) | **duetti, BWV 802-805 (4 works)** |
|---|---|---|
| sounding strong beats | 710 | 453 |
| **dissonant** | **145 (20.4%)** | **97 (21.4%)** |
| per-work dissonant share p10/p50/p90 | 0.098 / **0.1875** / 0.351 | 0.075 / **0.257** / 0.384 |
| suspension | 21 | **32** |
| appoggiatura | 50 | 19 |
| accented passing | 17 | 1 |
| unjustified (upper bound) | 57 | 45 |
| per-work suspension share p50 | 0.0 | **0.53** |

**Bach sounds a dissonance on about one sounding strong beat in five, and the gate rejects a
stretto offset for ONE.** Not costs it -- rejects the whole offset. There is no reading of these
numbers on which `_check_verdict`'s strong-beat rule describes the music it is selecting material
for.

**The duetti are the decisive row.** They are the duetto genre's own reference corpus
(`bicinium_genre.md`: the operator's target is BWV 803), they are two-voice throughout, and
**over half their strong-beat dissonances are SUSPENSIONS** -- the one shape that is a sustain,
and so the one the gate would have to admit as such. A median duetto puts a dissonance on a
quarter of its sounding strong beats and prepares half of them. Our duetto cannot certify a
single one.

`unjustified` is an UPPER bound: the census does not apply the checker's further exemptions
(its figuration gate below an eighth, its pedal rule, its arpeggiated tritone), so some of those
57 and 45 are verticals the checker would clear too.

### What the numbers settle, and what they do not

SETTLED: the strong-beat consonance gate is wrong as stated, and #0503's, #0497's and #0498's
symptoms follow from it rather than from the material. The fix shape above stands -- `_check_verdict`
gains the treatment test `piece_checker_dissonance` already implements, so the certifier and the
checker stop disagreeing about the same vertical.

NOT SETTLED, and deliberately not decided here: **how much of the checker's test to port.** The
suspension alone is the conservative move and the one the duetti most want (32 of their 97). Adding
the appoggiatura and the accented passing tone roughly doubles what is admitted in the inventions
(50 + 17 against 21) but neither is a sustain, so neither is what Bob has been asking for. That is a
musical call on a ruling that re-sweeps every frame.

**No ratio here is a target** (operator, 2026-09-19). These locate the defect; they are not a dial.
