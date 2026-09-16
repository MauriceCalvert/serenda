---
id: 420
slug: keyboard-compass-reaches-keys-its-patch-cannot-sound
severity: medium
disposition: open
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
