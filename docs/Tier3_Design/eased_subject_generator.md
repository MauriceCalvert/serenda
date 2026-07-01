# Easing the subject generator — findings & rationale (2026-07-01)

What we learned pursuing a freer, prelude-worthy subject generator. This is the
*why*; the forward design is [fortspinnung_operator.md](fortspinnung_operator.md).
Written so the reasoning survives (the audition scripts lived in session
scratch and are gone; the recipes below reproduce them).

## Starting point

The prelude/figuration path had no good melodic material. Two candidate sources:
- **melody_core** (`src/figuration/melody_core/`) — a from-scratch, musical-rules
  heuristic soprano. Its bare 4/4 output was ruled **"pathetic"** by the operator.
- **subject_generator** (`src/subject_generator/`) — the CP-SAT imitative engine
  that makes the *good* invention/fugue subjects, but entangled with fugue
  machinery.

Question: can we harvest the subject generator's quality without the fugue?

## What the subject generator actually is (load-bearing facts, verified in code)

- **CP-SAT generates the subject MELODY itself**, not just the counter-subject.
  The kopfmotiv (head) is enumerated; the **fortspinnung + kadenz continuation is
  a CP-SAT solve** (`continuation.py` → `solver.solve_pitch_sequence`, with
  `fixed_voices=[]`) and has **no deterministic fallback**. So the melody quality
  lives in the CP-SAT continuation. Corollary: **"remove CS" ≠ "remove CP-SAT."**
  The CP-SAT-free generator IS the melody_core — the one we rejected.
- **The "fugue apparatus"** = answer (`answer_generator.py`), counter-subject
  (`countersubject.py`, `cs_contributions.py`, `transform.py`),
  invertible-counterpoint constraints (`inversion_distances`), stretto, episode
  cells (`cells.py`, `cell_tables.py`), and the pair-quality gate. It is TWO
  kinds of thing: (i) downstream **phases** (free to drop) and (ii) **constraints
  baked into the subject solve** (inversion/stretto — they *shape* the subject).
- **The solver is already a contributor pipeline** (`solver._CONTRIBUTORS`);
  fugue contributors self-gate on ctx (e.g. `_StrettoCompatibility` needs
  `stretto_offsets` + `fixed_voices`). Two features are already brief-selectable:
  `brief.stretto` (enum none/expected/required) and `brief.inversion_distances`
  (empty ⇒ `combined_safe_intervals([])` returns ALL consonances = unconstrained,
  NOT over-constrained). Models never emit `[]` (imitative requires non-empty;
  non-imitative default `[7]`), so the free state is reached by override.
- **Fork vs flag:** a subject-only *flag* dominates *forking* the package on every
  axis (DRY/A007; the decomposition doc warns a blind split "only moves code");
  both keep CP-SAT anyway.

## The "free subject" experiment (EAR-APPROVED)

Recipe (reproducible; zero source edits) — Phases 0–3 only, apparatus off:

```
brief = resolve(invention/Freude/C/seed)                 # invention = 4/4, full field set
brief = replace(brief, inversion_distances=[], stretto="none")   # free the fugue geometry
ctx   = _prepare_seed(brief, seed, clamp_span=False)     # generate.py (private)
cand  = <a candidate from> search_continuations(ctx..., objective_weights, SUBJECT_MAX_SPAN_DIATONIC, ...)
degrees = km_degrees + fort_degrees + kad_degrees; durations likewise; pitch_levels = cand.pitch_levels
midi  = degrees_to_midi_with_octave(degrees, pitch_levels, home_key, opening_degree, opening_octave)
# render midi via _write_mid (whole-note onsets)
```

Because invention carries a real `subject_length_bars`, these are proper SHORT
subjects (~3 bars), not the 16-bar melody_core sprawl.

**Verdict (operator, bare harpsichord):** seeds 42/13/3331 → "all perfectly
acceptable"; 13≈42 a seed coincidence, 3331 different. A dozen from *true-random*
seeds confirmed real variety (9/12 leap-openings, wide register spread) — the
13≈42 collision was luck, not a scalar bias. **Green light on the free base.**

## The rhythm-variety finding (the deep lesson)

The operator observed: **nice subjects have ≥3 distinct durations and no minims.**
Pursuing it exposed how the engine actually varies:

- **The objective pulls toward scale-runs.** Freude's `step_bias 0.70` makes
  `stepwise_bonus = 28` (~3× the leap bonus), stacked with `ascending_bonus 10`,
  `continuity_weight 40` (anti-zigzag ⇒ monotone runs), `span_bonus 30`,
  `figure_weight 100` (forces running rhythm). For many seeds the optimum IS a scale.
- **Selection matters.** Taking the top-ranked candidate every seed = same scalar
  shape; *sampling* the pool = varied. (Don't take rank-0.)
- **Zeroing the whole objective** removed the scalar pull (jumpier, wider) but the
  first-feasible solve became deterministic ⇒ **head-collisions** (different seeds,
  identical openings). Traded one sameness for another.
- **THE KEY FACT: rhythm in this engine is nearly SEED-INVARIANT.** It is
  enumerated deterministically from the fixed subject length + affect; the seed
  varies the *pitch/head*, not the rhythm. So **variety lives in the pitch, not the
  rhythm.**
- **Therefore hard-filtering the operator's rhythm criterion COLLAPSES variety.**
  Requiring ≥3 durations + no minim left ~1 surviving candidate per seed, and the
  survivor was the *same* rhythm across seeds → the dozen collapsed to one subject.
- **Conclusion:** the ≥3-durations/no-minim signature is **not a property of the
  head or a filter to bolt on — it is the fingerprint of Fortspinnung
  development** (head-rhythm ⊕ spun-cell-rhythm ⊕ cadence-rhythm). Chase it by
  *modelling the spin*, never by filtering.

## The gestures inspiration (`serenda/gestures/`)

- That sub-project independently diagnosed the same bug:
  *"rhythm and contour are decided by independent machinery and meet by accident…
  nothing anywhere knows a GESTURE"* — and prescribes figure-driven generation.
- `vocab/{bach,handel,telemann,shared}_gestures.yaml` = **155 mined heads**
  (shape + real rhythm + reuse-count + mode/key habitat), **already wired** into
  the subject generator via `theory.gestures.gesture_seeds` (bias 0.5).
- BUT the mined heads are **heads-only** with mostly simple/uniform opening rhythms
  (69/155 uniform; only 35 have ≥3 durations). The whole-subject rhythmic variety
  is **not** in the vocab — it is a property of the *development*, which the mining
  deferred (tail/kadenz never mined).
- **Heads are a vocabulary; Fortspinnung is a process.** You cannot mine a process
  as a lookup — so "tail mining is intractable" is a *category error*, not a data
  gap. Mine heads; *model* the spin.

## How Bach did it (grounded in `gestures/corpus/bach.db`)

Note: bach.db `tNote` — `midiNote` (MIDI), `Offset`/`Duration` in **whole notes**
(0.25=quarter, 0.5=minim, 1.0=one 4/4 bar); subject = leading voice up to the 2nd
entry; **track==voice only for 2-part inventions + the 2-voice fugue**
(polyphonic fugue tracks are staves, not voices).

Dissected three inventions (the operator's stated target aesthetic):

- **BWV 784 (A minor) — the model.** A near-constant broken-chord figure **rides a
  cycling harmony**; the spin is *harmonic*, not melodic. Yields 3 durations,
  no minim, by construction.
- **BWV 775 (D minor).** Scale head restated transposed + canon — *imitation*.
- **BWV 779 (F major).** Wide broken-chord figure *sequenced down by step*.

The mechanism, and the resolution of our hardest worry:

> **Bach never fits a melody to a fixed harmony — he picks a harmonic sequence and
> rides a figure on it.** Strong-beat consonance is automatic; rhythmic variety
> falls out. There is no solve. This is the answer to "you didn't remove the
> solver, you renamed it" — the reconciliation of spun-figure vs strong-beat
> consonance is done by *making the harmony the engine*, not by a search.

Anatomy = **Fortspinnungstypus**: statement → spin → close (= our kopfmotiv →
fortspinnung → kadenz). The "3 zones" the operator wanted to *remove* are the
actual form; what's wrong is the rigid **proportions**, not the roles.

## The design conclusion

The eased subject generator = **free (musical-rules-only) generation driven by
Fortspinnung**: a mined head, its cell spun on a small library of harmonic
engines (imitation / descending-step+7-6 / descending-fifths), liquidated to a
cadence. And it is **not a subject generator — it is a period/prelude generator**
(it owns the harmony; a fugue subject is a truncated prefix; a prelude is chained
periods; figuration renders it). See the spec for the operator design and staging.

## The operator's easing table (ruled)

KEEP: strong-beat chord tones (now *automatic* via the engine); a hard compass
clamp (physical); the cadence close (gated for genres that mandate a closing
degree); rhythm grid-aligned + non-uniform head + ≥¼ cadence note.
REMOVE: rigid 3-zone proportions; running-rhythm surface; leap/span soft caps;
adjacent-repeat & k+2-oscillation bans; tonic cap; weak-beat budget; all objective
biases; the CP-SAT continuation itself.
DEFER (not remove): diatonic-only — chromaticism needs a representation change.
Opening degree: remove (the head decides), gate on for genres that mandate it.

## Open gaps carried forward

Chromatic heads (representation); the cell-extraction heuristic (which fragment to
spin); the cadence-formula library (must be authored); re-harmonisation friction
(a mined head re-lit by a new engine may fight its origin); coverage of only 3
engines; and "sounds good" is ear-gated — no oracle. See the spec's staging.

## Appendix: S1 reference prototype (the "pure Bach" probe)

Preserved verbatim (session scratch is not durable). This exact probe drew operator
"pure bach" on preludes 4-7 of its output (the 5-note heads); 1-3 (4-note heads)
only "passable". S2 productionizes THIS. Deps: PyYAML, mido.

```python
import math
from fractions import Fraction
from pathlib import Path
import yaml, mido

VOCAB = r"D:\projects\Barok\barok\source\serenda\gestures\vocab\bach_gestures.yaml"
OUT = Path(r"D:\Downloads\s1_low.mid")
TPQ = 480; WHOLE = TPQ * 4; QUARTER_BPM = 112; HARP = 6
CIRCLE = [1, 4, 7, 3, 6, 2, 5, 1]                 # descending-fifths diatonic circle
MAJOR = [0, 2, 4, 5, 7, 9, 11]; MINOR_H = [0, 2, 3, 5, 7, 8, 11]
BASS_BASE = 36; ANCHOR = 67; ARCH = 4; LAD = 15; GAP = Fraction(1)  # low register, calibrated width
NAME = {0:"C",1:"C#",2:"D",3:"D#",4:"E",5:"F",6:"F#",7:"G",8:"G#",9:"A",10:"A#",11:"B"}
KEYS = [(4,"minor"),(7,"minor"),(11,"minor"),(2,"minor"),(9,"minor"),(0,"major"),(5,"major")]

def scale(kp, mode): s = MAJOR if mode=="major" else MINOR_H; return [(kp+x)%12 for x in s]
def triad(kp, mode, d):
    sp = scale(kp, mode); i = d-1
    return {sp[i%7], sp[(i+2)%7], sp[(i+4)%7]}, sp[i%7]
def ladder(pcs, a): return [m for m in range(a-LAD, a+LAD+1) if m%12 in pcs]

def figure(head, pcs, anchor):                    # ride the head's contour on the chord tones
    rhy = [Fraction(s) for s in head["rhythm"]]
    lad = ladder(pcs, anchor)
    idx = min(range(len(lad)), key=lambda k: abs(lad[k]-anchor))
    mids = [lad[idx]]
    for iv in head["intervals_raw"]:
        mag = 2 if abs(iv) >= 7 else 1            # only genuine leaps reach further
        step = (1 if iv>0 else -1 if iv<0 else 0) * mag
        idx = max(0, min(len(lad)-1, idx+step)); mids.append(lad[idx])
    n = min(len(mids), len(rhy)); return mids[:n], rhy[:n]

def prelude(kp, mode, head, base):
    span = sum((Fraction(s) for s in head["rhythm"]), Fraction(0))
    ev = []; t = base
    for i, deg in enumerate(CIRCLE):
        anchor = ANCHOR + round(ARCH * math.sin(math.pi * i / (len(CIRCLE)-1)))  # register arch
        pcs, root = triad(kp, mode, deg)
        fm, fr = figure(head, pcs, anchor); ft = t
        for m, d in zip(fm, fr): ev.append((ft, d, m, 0)); ft += d
        ev.append((t, span, root+BASS_BASE, 1)); t += span
    pcs, root = triad(kp, mode, 1)
    top = min(ladder(pcs, ANCHOR), key=lambda m: abs(m-ANCHOR))
    ev.append((t, Fraction(1,2), top, 0)); ev.append((t, Fraction(1,2), root+BASS_BASE, 1))
    return ev, t + Fraction(1,2)

heads = yaml.safe_load(open(VOCAB, encoding="utf-8"))
fast = sorted([(n,h) for n,h in heads.items()
               if h.get("archetype")=="triadic" and 4 <= h.get("notes",0) <= 6
               and all(Fraction(s)==Fraction(1,16) for s in h["rhythm"])], key=lambda kv: kv[0])
picked = [fast[round(i*(len(fast)-1)/(len(KEYS)-1))] for i in range(len(KEYS))]

all_ev = []; t = Fraction(0)
for (kp, mode), (name, head) in zip(KEYS, picked):
    ev, end = prelude(kp, mode, head, t); all_ev += ev; t = end + GAP

mid = mido.MidiFile(type=1, ticks_per_beat=TPQ)
meta = mido.MidiTrack(); mid.tracks.append(meta)
meta.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(QUARTER_BPM), time=0))
for ch in (0,1):
    tr = mido.MidiTrack(); mid.tracks.append(tr)
    tr.append(mido.Message("program_change", channel=ch, program=HARP, time=0))
    evs=[]
    for onset,dur,m,c in all_ev:
        if c!=ch: continue
        evs.append((round(onset*WHOLE),1,m)); evs.append((round((onset+dur)*WHOLE),0,m))
    evs.sort(key=lambda e:(e[0],e[1])); prev=0
    for tick,kind,m in evs:
        dt=tick-prev; prev=tick
        tr.append(mido.Message("note_on" if kind else "note_off", channel=ch, note=m,
                               velocity=76 if kind else 0, time=dt))
mid.save(str(OUT))
```

Landed recipe: mined TRIADIC head, RUNNING 16ths, ODD note-count (5/7, crosses the
half-bar grid = the flow); descending-fifths circle (harmony = engine, consonance
free); minor; LOW register (soprano ~G4, bass C2-B2); width = single chord-tone
steps + 2-step only for genuine leaps + gentle +/-4 arch.
