---
id: 420
slug: keyboard-compass-reaches-keys-its-patch-cannot-sound
severity: medium
disposition: implemented
scope: data/instruments, src/publisher/fx_sources
rules: [L003, L021]
blocked_by: []
---

# The harpsichord and organ compasses reach keys their patches cannot sound, so those notes are silent

## Problem

Two instrument files let the planner place notes on keys the rendering patch has no sample for.
Such a note is sent to Sforzando and sounds NOTHING -- no error, no warning, a hole in the
audition render. Read from each patch's own key map (`publisher.sfz_keys.sounding_keys`, built
for #0412):

| instrument | compass (`data/instruments/`) | patch | keys the patch sounds | silent keys |
|---|---|---|---|---|
| `harpsichord` | [29, 89] (right hand [53, 89], `tessitura_high: 84`) | VCSL `Harpsichord, Flemish - Full.sfz` | 29-84 | **85-89** |
| `organ` | [36, 96] (right hand [53, 96], `tessitura_high: 96`) | VCSL `Renaissance Organ - Full.sfz` | 36-89 | **90-96** |

Every other consort instrument's compass lies inside its patch's key map (clavichord 36-84 in
29-84; harp 31-91 in 28-102; piano 36-96 in 21-108; the recorders, flute, oboe, bassoon, violin,
cello, viol_bass and violone all inside theirs).

The harpsichord keeps its planning ceiling at 84, so a note above it is a visit, not a habit; the
organ's `tessitura_high` equals its range top, 96, so organ lines are planned into the silent
seven keys as freely as anywhere.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key C --seed 1000 --out output\f0420
```

`invention_C_1000.human.mid` voice 1 plays key 86 (D6) once among its 317 notes; the
`harpsichord` consort's patch maps nothing above 84, so that note is silent in the FLAC. The key
maps above come from reading the patches (`sounding_keys`) against `instrument_compass`.

## Why its own session

It is not a temperament question -- a silent note has no pitch -- so #0412 only records it: a
temperament certificate covers each voice's SOUNDING compass (instrument compass cut to the
patch's keys) and `tools/certify_temperament.py` prints the silent keys. The fix is an operator
ruling with ear consequences:

- **(a) Narrow the compass to the patch** (harpsichord right hand to 84, organ right hand to 89).
  Changes what the planner may write, so pieces change.
- **(b) Extend the patches** (e.g. a derived SFZ stretching the top samples' `hikey`). A
  pitch-shifted top octave, and a third-party library edited outside the repo.
- **(c) Refuse a render that plays a key its patch cannot sound**, a structural check beside
  `publisher.bend_delivery` using `sfz_keys`. No silent notes ever ship, but pieces carrying such
  notes stop rendering until (a) or (b) lands.

## Operator ruling (2026-09-16): "Narrow the compass"

Option (a). The instrument ranges become what the samples sound: **harpsichord top 84, organ top
89** -- the right hands' `range` in `data/instruments/harpsichord.yaml` ([53, 89] to [53, 84]) and
`data/instruments/organ.yaml` ([53, 96] to [53, 89]), with the organ's `tessitura_high` (96) brought
down with it. It changes the notes the planner may write, so it is built in its own session, not
on the #0412 branch; this finding stays open until then.

**The temperament certificates do not need re-certifying.** A certificate keys each voice's
SOUNDING compass -- the instrument compass cut to the keys its patch sounds
(`publisher.certificate_key.sounding_compass`) -- not the instrument file: today that is already
[29, 84] for every harpsichord voice (`harpsichord`, `harpsichord3`, `harpsichord4`,
`flute_harpsichord`) and [36, 89] for the organ's, and narrowing the compass to exactly the
patches' tops leaves both unchanged, so the key and the certificates stay current. Only a top
narrowed BELOW the patch's last key (e.g. 83) would change the keyed compass; the render would then
refuse the stale certificate, naming the command to re-certify.

## Update 2026-09-16: the harpsichord half is SUPERSEDED by the operator's harpsichord change

**The narrowing's reach was wide, and the operator reopened the ruling on hearing why.** The build on
branch `s/f0420-narrow-compass` confirmed a hard stop:
- every harpsichord dance changed in 8-23 bars, and organ inventions in 13-21, because the right hand's
  whole register plan follows the compass top;
- two organ closes still landed on a silent A6;
- invention C/1002 newly refused.

The operator's question was: "why is harpsichord capped at c6? it's capable of f6". It is. The compass
[29, 89] is the instrument's real range. The cap came from one sample set:
- VCSL Flemish (Full and 8'), French and Italian stop at 84;
- English (Normal) and "Unk" reach 89.

**Ruling, 2026-09-16: "english harpsichord everywhere from now on"** (after a Flemish / English / Unk timbre
audition on the approved `preludes4` Eb_5 and Bb_4). `src/publisher/fx_sources/harpsichord.rpp` now loads
VCSL "Harpsichord, English - Normal.sfz", which sounds keys 34-89. So:
- **The harpsichord TOP gap is closed**, and the harpsichord compass is NOT narrowed; the narrowing build is
  not landed.
- **A BOTTOM gap opens:** keys 29-33 (F1-A1) sound nothing through the English patch. Across the 20
  harpsichord pieces delivered to `d:\downloads\serenda`, one plays there: `preludes2` Bb_1, three A1 notes
  of 608. **Closed the same day by operator ruling ("fix missing F1-A1 notes", option (b), no note changes):**
  `tools/extend_sfz_downward.py` writes `Harpsichord, English - Normal (down to key 29).sfz` (and the Lute
  stop's) beside the library's own patch, playing keys 29-33 from each group's lowest A#1 sample transposed
  down; `harpsichord.rpp` and `harpsichord_lute.rpp` load them, and the four harpsichord consorts are
  re-certified over the full compass [29, 89].
- **The organ half is unchanged and still open:** compass [36, 96], patch 36-89. Its ruled narrowing had the
  same wide-reach problem.

## The organ half MEASURED, and a third option the harpsichord's own solution opens (2026-09-20)

Measured during the findings drain, on the live library and a 20-piece organ sweep. Two results,
and together they say the organ's ruled narrowing should NOT be the move.

### 1. The organ's silence is far worse than "a visit, not a habit"

That phrase above is about the HARPSICHORD, whose planning ceiling (84) sits below its patch's top.
The organ has no such headroom -- `tessitura_high` equals its range top -- so lines are planned into
the silent keys freely, and they are:

```
invention x {C, G, Am, Dm} x seeds 1000-1004, --consort organ
20 pieces, 11,443 notes -> 227 notes on the silent keys 90-96, in 20 of 20 pieces
```

**Every single piece has holes in its render**, from 1 note (C/1000) to 44 (G/1003). Each patch is
confirmed against the library today: `Renaissance Organ - 4'`, `- 8'`, `- 4'+8'`, `- Full` and
`- Keyswitch` all sound 36-89, so keys **90-96 are silent** in every organ render.

### 2. A patch that covers the compass exists -- the harpsichord's own fix, unused here

When the harpsichord's narrowing was reopened, the operator's question settled it: *"why is
harpsichord capped at c6? it's capable of f6"*, and the answer was to change the PATCH, not the
compass. The same option exists for the organ and was never checked:

| patch | sounds | covers the compass 36-96 |
|---|---|---|
| `Renaissance Organ - *` (all five) | 36-89 | no -- 7 silent keys |
| **`Pipe Organ - Quiet`** | **36-97** | **yes, 0 holes** |
| **`Pipe Organ - Loud`** | **36-97** | **yes, 0 holes** |
| **`Pipe Organ - Keyswitch`** | **36-97** | **yes, 0 holes** |
| `Pipe Organ - * Pedal` | 36-67 | no (a pedal stop) |

So the organ can keep the TRUE 8' compass to C7 that the 2026-08-24 ruling deliberately widened it
to, with **no note changes at all** -- exactly the outcome the operator chose for the harpsichord.

### Why this drain did not act on either option

**Narrowing (the standing 2026-09-16 ruling) is now the weaker option and this drain did not do it.**
It reverses the 2026-08-24 widening, it changes every organ piece (13-21 bars each, measured on
`s/f0420-narrow-compass`), and the operator's own later reasoning on the harpsichord argues against
capping an instrument below what it can play. One of its two recorded blockers IS gone: *"two organ
closes still landed on a silent A6"* was the retrieved final's seat escaping the compass, which
**#0481 fixed on 2026-09-20** -- the close is now filtered and clamped to `voice_compass()`, so a
narrowed organ could no longer close above its top. That removes the blocker but not the objection.

**Swapping to the Pipe Organ is a TIMBRE change and is the operator's ear, not a drain's.** A
Renaissance organ and a pipe organ are different instruments, not two harpsichord builds; the
harpsichord swap was ruled only after a Flemish / English / Unk audition on approved pieces. The
parallel step here is an organ timbre audition (`Renaissance 4'+8'` against `Pipe Organ Quiet` and
`Loud`) on a piece he has already approved.

**Owed to the operator: which of the two.** The measurement above is what the ruling needs; it is
recorded here so the ruling costs him a listen, not a session. Finding stays open.

## Operator ruling 2026-09-21

**SWAP THE ORGAN PATCH.** This SUPERSEDES the operator's 2026-09-16 ruling ("narrow the compass"),
which was given before the measurement that follows.

Every Renaissance Organ patch sounds only 36-89, so keys 90-96 of its 36-96 compass are SILENT: a
20-piece sweep put 227 notes of 11,443 on silent keys, in 20 of 20 pieces. Pipe Organ
Quiet/Loud/Keyswitch sound 36-97 -- the whole compass, zero holes.

Swap to the Pipe Organ. **Not one note changes anywhere**; the silence simply goes. Narrowing was
refused because it changes 13-21 bars in every organ piece (so all of them need re-hearing) and it
reverses the deliberate widening of 2026-08-24. This is the harpsichord's own solution, applied to
the organ.

It IS a timbre change, so deliver ONE organ render for his ear after it is built -- verification,
not a further decision. It is a one-line revert if he dislikes the sound.

**READY FOR CODE.** This finding carries the operator's ruling and needs no further input from him before it is merged. A code session may take it end to end.


## Bob delegation, 2026-09-21 -- and why this one still reaches the operator

Operator ruling: *"for everything that needs my ear, i delegate to bob"*. Bob is now the gate; a
clean Bob read releases a change and nothing waits on the operator.

**This finding is one of the four exceptions, and the reason is capability, not authority.** Bob
reads the `.note` -- the NOTES. He is blind to timbre -- whether the Pipe Organ sounds right in place of the Renaissance Organ, which is where this finding's question lives, so
delegating it to him would not be a shorter route to an answer, it would be no answer at all.

So it proceeds WITHOUT blocking: build to the measurement, render, and DELIVER to
`d:\downloads\serenda\` with a one-line note of what changed and what to listen for. Do not wait
for a verdict and do not park the finding on him. He vetoes asynchronously if he disagrees, and the
finding closes on delivery.

## Resolution -- the organ plays the Pipe Organ, and the silence is gone (2026-09-21)

**EAR-APPROVED.** Operator on `invention_C_1000` rendered through the new patch: **"lovely"**.

`src/publisher/fx_sources/organ.rpp` now loads `Pipe Organ - Quiet.sfz` in place of
`Renaissance Organ - Full.sfz`, and `data/tuning/certificates/organ.yaml` is re-measured.

| | sounds | silent keys in the organ compass [36, 96] |
|---|---|---|
| Renaissance Organ - Full | 36-89 | **7** (90-96) |
| **Pipe Organ - Quiet** | **36-97** | **NONE** |

**Not one note changed.** That is the whole point of the swap over the narrowing this finding
was first ruled toward: narrowing moved 13-21 bars in every organ piece and reversed the
2026-08-24 widening, while the patch swap moves nothing and simply gives the compass samples.
The 2026-09-16 "narrow the compass" ruling is SUPERSEDED, on the operator's 2026-09-21 ruling
made after the measurement.

Certified over the full compass: A4 414.95 / 414.81 Hz against 415, fits 0.01-0.15 cents, and
the certificate now covers keys 85-96, which had no samples to certify before.

**How it was done, because this finding said it could not be.** The patch path lives in an
opaque base64 Sforzando state chunk, and `src/publisher/_readme.md` section 4 calls authoring an
fx_source "the permanent human step" -- which is true of BUILDING one and not of REPOINTING one.
`publisher.rpp_sforzando.repoint_file` decodes the chunk, rewrites the `<Slot name="...sfz">`
path, rebuilds the state and the header length, and re-verifies by decoding what it wrote. Its
`apply_remaps` is prefix-anchored, so passing the full old path as the prefix swaps the entire
patch. No REAPER GUI, no new code.

The harpsichord half of this finding closed on 2026-09-16 by its own route (the English patch,
plus `tools/extend_sfz_downward.py` for F1-A1). Both halves are now closed.
