---
id: 0263
slug: english-suites-carry-no-metre-and-vanish-from-bar-anchored-analysis
severity: medium
disposition: wontfix
scope: docs/Tier6_Reference/bach_catalogue.yaml
rules: []
blocked_by: []
---

# 25 of 48 English Suite movements carry no metre, so half the dance repertoire is invisible to every bar-anchored query

Measured on `corpus/canonical.db`, build of 2026-08-02 (certify GREEN, 0 violations). This
is a DATA gap, not a code defect: the loader is behaving correctly and says so. What it
costs is specific and it lands on the repertoire this project composes from.

## Repro

```python
import sqlite3
c = sqlite3.connect("file:corpus/canonical.db?mode=ro", uri=True)
U = ("SELECT DISTINCT a.movement FROM tNote n JOIN tActuator a "
     "ON a.ID = n.actuator WHERE n.bar IS NULL")
for w in ("806", "807", "808", "809", "810", "811"):
    tot = c.execute("SELECT COUNT(*) FROM vMovement WHERE catalog_number=?",
                    (w,)).fetchone()[0]
    bad = c.execute(f"SELECT COUNT(*) FROM vMovement WHERE catalog_number=? "
                    f"AND ID IN ({U})", (w,)).fetchone()[0]
    print(w, bad, "/", tot)
```

```
806  8 / 10      809  3 / 7
807  5 / 8       810  3 / 7
808  2 / 8       811  4 / 8        = 25 of 48
```

## What is missing

Every one carries `metre_authority = none` -- the source MIDI states no time signature at
all -- so `quantise_rebar` withholds bar/beat rather than defaulting to 4/4 (which is the
sin the canonical corpus exists to retire). All 25 are 2-actuator keyboard music, and all
25 already carry a catalogue GENRE:

| work | ord | title | genre | notes |
|---|---|---|---|---|
| BWV 806 | 2 | Allemande | allemande | 1734 |
| BWV 806 | 3 | Courante I | courante | 858 |
| BWV 806 | 4 | Courante II | courante | 986 |
| BWV 806 | 5 | Double I | double | 1050 |
| BWV 806 | 6 | Double II | double | 1130 |
| BWV 806 | 8 | Bourree I | bourree | 1179 |
| BWV 806 | 9 | Bourree II | bourree | 874 |
| BWV 806 | 10 | Gigue | gigue | 1968 |
| BWV 807 | 2 | Allemande | allemande | 1302 |
| BWV 807 | 3 | Courante | courante | 1022 |
| BWV 807 | 6 | Bourree I | bourree | 1443 |
| BWV 807 | 7 | Bourree II | bourree | 604 |
| BWV 807 | 8 | Gigue | gigue | 1574 |
| BWV 808 | 7 | Gavotte II (La Musette) | gavotte | 318 |
| BWV 808 | 8 | Gigue | gigue | 1702 |
| BWV 809 | 2 | Allemande | allemande | 1614 |
| BWV 809 | 3 | Courante | courante | 804 |
| BWV 809 | 7 | Gigue | gigue | 2148 |
| BWV 810 | 2 | Allemande | allemande | 1431 |
| BWV 810 | 3 | Courante | courante | 1430 |
| BWV 810 | 5 | Passepied I en Rondeau | passepied | 717 |
| BWV 811 | 2 | Allemande | allemande | 1492 |
| BWV 811 | 3 | Courante | courante | 1404 |
| BWV 811 | 6 | Gavotte I | gavotte | 1095 |
| BWV 811 | 7 | Gavotte II (Musette) | gavotte | 754 |

Two more of the same shape sit outside the English Suites: **BWV 1025** ordinals 3
(`entree`) and 5 (`sarabande`).

## Why it matters

These are exactly the 2-voice dances the project's genres are built on. Unbarred, they
are excluded from `tKeyArea`, `tCadence`, `tSection` and every bar-anchored digest, so
`analyse.cmd --genre allemande` cannot see five allemandes that are sitting in the DB,
`--genre courante` cannot see five courantes, `--genre gigue` four gigues, `--genre
bourree` four bourrees. The genre slice is already a documented lower bound; this makes
it a lower bound on the dance families specifically, which are the ones being worked.

Scale check: 92 of the 1,322 preferred movements are unbarred; **51 of those are in the
composable 2-4 actuator slice, and 27 of the 51 are these suites.** The remaining 24 are
Passion and cantata recitatives, which cost this project nothing.

## The fix

Add `time_num`/`time_den` for these movements to
`docs/Tier6_Reference/bach_catalogue.yaml` and rebuild. For `metre_authority = none` the
catalogue is the **only** route -- the source states nothing, so there is nowhere else the
metre can come from. (An earlier read of this build criticised #0227's refusal message for
pointing repairs at the catalogue when catalogue-supplied metre fails 36% of the time.
That criticism was wrong for this population and is withdrawn: the 36% is over the 22
movements that already use catalogue metre, and for the 138 `none` movements the
catalogue is the sole source.)

## Two things that stop this being trivial

**1. The mechanism has a measured failure rate.** Catalogue-supplied metre currently
produces an unusable map on **8 of 22** movements (36%), against 13 of 1,816 (0.7%) for
MIDI-supplied metre. Additions must be verified per movement after the rebuild, never
assumed to have taken.

**2. The dance name does not determine the metre, and neither do the barred siblings.**
The siblings in these very suites carry values a dance-name rule would not predict:

```
BWV 808/6  Gavotte I   12/8      BWV 811/8  Gigue      12/16
BWV 810/7  Gigue        3/8      BWV 808/3  Courante    3/2
BWV 806/1  Prelude     12/8      BWV 811/4  Sarabande   3/2
```

A gavotte is a duple dance; 12/8 is at best an eccentric encoding choice. Whether those
sibling metres are CORRECT is a separate question this finding does not answer -- they
are `metre_authority = midi`, which means usable, not right. Either way they are not
templates to copy.

## Verification procedure

Per movement, after adding the metre and rebuilding:

1. **It bars at all** -- no NULL bar/beat remains:
   `SELECT COUNT(*) FROM tNote n JOIN tActuator a ON a.ID=n.actuator
    WHERE a.movement = :m AND n.bar IS NULL` must be 0.
2. **The bar count is plausible** for the piece -- a binary dance of ~1,500 notes barred
   into 200+ bars means the bar length is too short.
3. **Bar-anchored self-similarity appears.** This is the falsifiable one and it needs no
   score: a binary dance repeats material at bar multiples, so
   `tools/analysis/piece_digest_cli.py --db canonical.db --id <m>` must report a non-empty
   `RECURRENCE` section. Under a WRONG bar length the signatures misalign and recurrence
   collapses to nothing, so this discriminates a right metre from a merely usable one.
4. **Cadences populate** -- the movement gains `tCadence` rows where it had none.

Check 3 is the gate. Checks 1 and 2 can pass with a wrong metre; 3 cannot.

### CORRECTION, measured 2026-08-02: check 3 does NOT discriminate a metre from HALF of it

The sentence above is too strong, and the way it is too strong matters, because it invites
exactly the wrong build. Mechanising check 3 -- first as a SEARCH over candidate metres,
then, when that failed, as a comparison of a proposed metre against its neighbouring bar
lengths -- produced a tool that had to be thrown away. Measured over all 27 unbarred
movements of BWV 806-811 + 1025, using `piece_recurrence.recalls` unmodified:

* **As a search it returns the shortest admissible bar in 14 of 27**, and the answers are
  wrong in a way this repertoire makes obvious: five allemandes come out `3/8` or `2/4`,
  courantes come out at 160-192 bars.
* **A per-bar rate does not rescue it.** On BWV 806/8 the literal-match count per bar climbs
  `0.047 -> 0.812 -> 2.932` as the bar goes `1.5 -> 1.0 -> 0.5`, so normalising by bar count
  leaves the bias intact.
* **Nor does comparing against the neighbouring bar lengths.** BWV 806/2's Allemande passes
  under `4/4` (36 literal/transposed pairs against 16 at twice the bar) **and** under `2/4`
  (96 against 36). "Beats the bar twice its size" is the same bias one step removed.

**The mechanism.** A bar's signature is `(slot, semitones from the bar's first note)` per
stream, so a shorter bar carries a SHORTER signature; a shorter signature is less
constraining and matches more easily. Recurrence count is therefore confounded with bar
length -- it ranks candidates by how permissive their signatures are, not by how well they
fit the music. The curve is not strictly monotone (3 of 27) because real periodic structure
puts local bumps in it, but the confound dominates.

**What check 3 can still do**, and it is worth keeping in the narrower form: a proposed
metre that yields NO literal or transposed pair at all is REFUTED -- there, recurrence
really has collapsed. What it cannot do is choose between a metre and its half or double,
which is the commonest way a metre is wrong.

**Consequence for the fix above:** the 27 metres cannot be derived from the corpus. They
need a score, or someone who can read one. No tool is shipped for this, deliberately -- a
checker that passes both `4/4` and `2/4` for the same allemande is worse than none, because
it would launder a guess as a verification.

## What this is NOT

Not a loader defect -- refusing to invent a metre is the designed behaviour and is
correct. Not a certify failure -- the build is GREEN and reports the metre-authority split
honestly. Not the biggest coverage gap in the corpus either: theme extraction reaches only
73% of movements, but that hole is **uniform** across actuator counts (73.0% at 2-4
actuators, 73.1% at 5+, 71.4% at 1), so it biases no slice and is an algorithm limit
rather than a data gap. This one is concentrated, and it is concentrated exactly where the
project is working.

## Resolution

Triaged **wontfix** on 2026-08-25 in the findings-drain pass: low-value data judgement -- the English-Suite metre gap is a corpus-data limitation, not code work worth its own session now.
