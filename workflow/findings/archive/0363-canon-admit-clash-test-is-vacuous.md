---
id: 363
slug: canon-admit-clash-test-is-vacuous
severity: medium
disposition: wontfix
scope: canon.canon_admit
rules: [D010, L031]
blocked_by: []
---

## Correction 2026-09-14 -- the finding's original root was false

This finding was filed as *canon-subjects-drawn-from-an-invention-library*: that a canon draws its
subject from the DCP library, admitted on double-counterpoint invertibility, and therefore sees
~3.5% of the population that would actually serve a canon. **That root does not survive contact
with the code.** It is recorded here in full rather than quietly replaced, so it is not re-raised.

**1. No `canon_engine` genre reads the DCP library at all.** All seven declare `intricacy: solo`
(`canon_engine.yaml:28`, `canon_fifth.yaml:24`, `canon_fifth_accompanied.yaml:28`,
`canon_third.yaml:40`, `canon_third_accompanied.yaml:27`, `canon_contrary.yaml:30`,
`canon_contrary_accompanied.yaml:27`) -- including every inverting preset and the whole audition
set. `subject_source_dcp.py:136` short-circuits on exactly that:

```python
if brief.intricacy == INTRICACY_SOLO and brief.subject_stem is None:
    return _pair_from_subject(self.generate_subject(brief=brief))
```

A solo brief never opens a manifest. The subject is COMPOSED on demand -- gesture-first product A,
its rhythm from the canon mine (`subject_rhythm_source: canon`). Invertibility is not the entry
ticket because there is no gate at that door.

**2. The quotation the root rested on says the opposite of what it was read to say.** *"read ONLY
the subject line"* is the docstring of `subject_source_dcp._pair_from_subject` -- the SOLO wrapper.
In context it explains why a bare composed subject is wrapped as a pair for the canon family. It is
evidence that the canon does not take a library pair, not that it discards one.

**3. The measured table was the wrong frame.** Those numbers (79,659 / 57,391 / 3,138 / 14,118 /
982 / 500) are `4-4_1bar_bar_2v` -- the ONE-bar invention frame. Every canon preset declares
`subject_length_bars: 2`, and `subject_dcp_frame.frame_dirname` names `4-4_2bar_bar_2v`, whose
header reads 398,762 pairs / 262,875 invertible / 1,082 self-stretto / 11,071 mirror-stretto / 161
prizes / 500 listed. The frame measured is one no canon draws.

The single genre that does read the library is the legacy `data/genres/canon.yaml` (`form: canon`,
`CanonModel`), which declares no `intricacy` and so takes `INTRICACY_DEFAULT = ordinary`
(`constants_figuration.py:202`). It is non-inverting (`interval_semitones: -12`), so the
"inverting presets see 3.5%" argument applies to no genre that exists.

What survives is the one paragraph that was about the DELAY rather than the library -- and it is
sharper than it was written, because the gap is not in the pool. It is below.

## Problem

`canon_admit.refusal` is the draw's only canon-specific musical gate: *does this subject sound
clean against its own images at this preset's `(delay, interval, inversion)`?* **Its clash half
cannot fail at any shipped preset.**

`refusal` mints each image voice over `span=subject.total` (`canon_admit.py:45-46`) and hands the
lot to `gate_faults` (`:47`). `canon_map.image_time` places every note at `m.delay + m.scale *
source` (`canon_map.py:27`), so the images land in their preset's real time windows. Every shipped
preset sets `delay: 2` against `subject_length_bars: 2` -- the delay EQUALS the subject span. The
leader's image occupies `[0, 2)`, the follower's `[2, 4)`. **They do not overlap**, so there is no
simultaneity for `gate_faults` to judge.

Precisely: `gate_faults` filters `check_piece` to `PAIR_GATE_HARD_KINDS` =
`{parallel_perfect, range, literal_repeat, masked_resolution, exposed_second_over_sustain,
unprepared_dissonance}`. Four of the six -- `parallel_perfect`, `unprepared_dissonance`,
`masked_resolution`, `exposed_second_over_sustain` -- need two voices sounding AT THE SAME TIME and
so cannot fire at `delay >= span`. The two that survive are per-VOICE: `range`, which
`image_seatable` + `image_seat_octave` have already guaranteed two lines above, and
`literal_repeat`, a cell tripled inside one 2-bar line. Neither is a clash.

So the second half of the defect: when one of those two per-voice faults does fire, `refusal`
reports it as *"images clash -- the subject is not consonant with its own image at this preset's
(delay, interval, inversion)"* (`canon_admit.py:49-50`). That is a false label, and #0354 put that
message there precisely so a refusal would name WHICH gate refused it.

`canon_admit`'s own docstring states the condition:

> *"For a wide delay (the subject shorter than the lag, the shipped octave canon) the images do not
> overlap, so a subject admits trivially ... For a stretto lag (delay < span) this is the true
> filter"*

It was written when that described one genre. It now describes all of them. The seat half
(`image_seatable` / `image_seat_octave`) still bites and is not in question.

## Repro

Static, no compose needed:

1. `data/canon/presets/fifth_accompanied.yaml` -- `voices[0].time.delay: 2`; `voices[1]` delay 0.
2. `data/genres/canon_fifth_accompanied.yaml` -- `subject_length_bars: 2`, metre `[4, 4]`, so
   `subject.total == 2` whole notes.
3. `canon_admit.refusal` mints both images at `span=subject.total` and calls `gate_faults` on the
   union. With windows `[0,2)` and `[2,4)` no pair of notes is simultaneous, so none of the four
   vertical kinds in `PAIR_GATE_HARD_KINDS` can be raised.
4. Every other preset in `data/canon/presets/` carries `delay: 2` against the same 2-bar subject.

The falsifying fixture the fix must ship: a subject whose images genuinely clash under a preset
map, which `refusal` currently admits.

## Impact

This is L031's D003 corollary one step further on: a guard that can be disabled must report its
effective setting, or it is invisible in the artefacts as well as the code. A guard that is vacuous
*by construction* is invisible in the same way, and worse -- nothing anywhere records that it is
off. It presents as a passing gate.

Consequence for the draw (`canon_engine.draw_engine_pair`, the 40-attempt loop at
`canon_engine.py:188`): breathing filter -> `refusal` (seat only, in practice) -> solve, first
success wins. So the subject is chosen for *solvability*, never for how WELL it works as this
canon. That is the true version of the original finding's charge, and it makes the earlier
measurement legible: `refusal` accepting 48 of 48 draws was read as "toothless since #0354 widened
the compass", but its clash half was never able to refuse anything at these presets at all.

It also bears on **#0355** (implemented, `85e00576`), whose ear gate was ambiguous: fixing the seat
probe made the register measurably correct while the ear preferred the accident. A correct seat
cannot rescue a subject nothing selected for this canon.

## Fix sketch -- NOT settled, do not build from this

The gate must test the subject against the line it actually sounds with. At the canon's real
operation the dux does not stop at its subject: the solver spins it on cell by cell, and the
follower's subject-statement overlaps the dux's CONTINUATION, not the dux's subject. `refusal`
compares subject-image to subject-image and therefore asks a question the piece never poses.

Two shapes, neither measured yet:

* **Wrap the subject against itself** -- judge the follower's statement against the leader's
  material at `delay mod span`, i.e. the perpetual-canon reading (a canon at delay == span IS a
  round). Cheap, and it is the musical situation. Whether the clash it would report matches the
  one the solver later resolves is unverified.
* **Rank rather than veto** -- keep the gate as it is and make the draw select the BEST of its 40
  rather than the first that solves, on a criterion derived from the corpus.

Open questions, none of them cheap to assume:

* **What does Bach's canon subject have that a composed one does not?** The criterion must come
  from the corpus (`data/mined/canon2v`, `data/mined/_corpus/canon_rhythm.yaml`), not from
  judgement. Until that measurement exists there is nothing to rank on.
* **Is a vacuous gate worse than no gate?** If the solver is the real authority on feasibility --
  and it is -- then the honest options are to make `refusal` bite or to delete its clash half and
  say so. A gate that always passes is the one thing that must not stay.
* **Does the legacy `canon.yaml` still earn its keep?** It is the only genre reading the DCP
  library, it is superseded by `canon_engine`, and its delay is 4 bars against a 2-bar subject.
  An operator question, not folded in here.

## Relation

- **#0355** (implemented) -- the register symptom; its ambiguous ear gate is evidence a correct
  seat cannot rescue an unselected subject.
- **`canon_contrary` specifically**: its preset is a pure mirror at `level: 0` while its
  `violin_cello` consort separates the voices by 20 semitones, so map and consort disagree about
  how far apart the voices sit. It scored worst on every register measure on IDENTICAL subjects
  (all presets draw the same subject at the same seed -- consistent with the on-demand composer,
  which sees only seed / archetype / metre / key / subject length).  Whether `contrary` should
  carry a level offset for that consort is a musical question for the operator.
- Operator observation 2026-09-14, unfiled: *"the subject, with a rest, is strange"* -- the
  breathing work (`55af8e76`) gives subjects holds and rests, and it affects every canon
  independently of this. Recorded so it is not lost; it needs its own repro.

**2026-09-16:** the 2-bar frame `4-4_2bar_bar_2v` was REMOVED by the operator (library cleanup), so the legacy
`data/genres/canon.yaml` now has no frame to draw from and refuses. The numbers above stay as the record.


## Resolution — WONTFIX: the canon genre is closed (operator, 2026-09-21)

No code. `wontfix` is terminal-by-decision, and the decision is the genre's.

The operator closed canons on **2026-09-14** -- *"approved, reluctantly, we've gone as far as
we can on canons"* -- after the Bob/Chaz checkpoint refused both sides of the subject-selection
A/B for reasons no canon lever reaches: no chromaticism, image and free bass entering together,
the appended close, the circling bass. Subject selection was not the binding constraint, and the
remaining constraints are the scope ruling's own deliberate cuts.

Open canon findings were kept in the queue after that ruling. On **2026-09-21** the operator
ruled they go to `wontfix`: with the genre closed they are not work any session will take, and
listing them told every session to act on a genre that is not being worked. Reopen only if the
operator reopens canons -- the defect each describes is still in the tree, and this file, kept
verbatim in archive/, is the record of it.

Scope note: this closes the canon GENRE findings only. The `corpus.canonical` findings (#0390,
#0405, #0471, #0473) are the canonical DB and are untouched, as is #0351 -- its scope is
`checker.repetition`, a false positive on any ground-bass opening, which every genre shares.
