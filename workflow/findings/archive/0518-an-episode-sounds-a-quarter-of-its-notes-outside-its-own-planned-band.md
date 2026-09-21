---
id: 518
slug: an-episode-sounds-a-quarter-of-its-notes-outside-its-own-planned-band
severity: medium
disposition: implemented
scope: episode.render_certified_arpeggio (_register_frame / _interpolated_centre), driver_pipeline (the seam pitches it is handed), register_authority.md S3 and S7 item 5
rules: [L025]
blocked_by: []
---

# An episode's carrier takes its register from REALISED notes, which is the one seating the register design rejects by name

## What this finding first said, and why it was wrong

Filed as *"27% of an episode's notes fall outside the register band its own planner handed it"*,
calling that an overflow. **The premise is wrong: the carrier is not handed that band.**

`render_certified_arpeggio._register_frame` says so in place, and it is a deliberate decision with
an ear behind it:

> It is the voice's register at the episode's boundaries, interpolated across the episode by the
> rep's position: from the ARRIVAL pitch (the voice's own last note before the episode) to the
> DEPARTURE pitch (its own first note in the next stamp) ... **And not the episode's own register
> centre alone: that is one number per episode, predecessor-blind, and pinning every episode to it
> flattens the register's travel and opens cliffs where the surrounding entries sit high** (Bob,
> 2026-09-02).

`EpisodeSpec.register` is only the FALLBACK, for a voice absent from both seams. The band the
carrier actually voices its chords in is `_interpolated_centre(arrival, departure, ...)` plus or
minus `_BAND_REACH_SEMITONES = 6`, held inside the voice's COMPASS -- not inside the band.

So the 26% is not an overflow. It is the carrier correctly doing what it was built to do.

## The real defect

`driver_pipeline` builds those endpoints from **`all_notes`**:

```python
arrival=_voice_pitches_before(notes=all_notes, boundary=ep_start),
departure=_voice_pitches_within(notes=all_notes, start=next_stamp.start, end=next_stamp.end),
```

They are REALISED pitches, read back out of the rendered stream. That is
`register_authority.md` S7's rejected alternative **5, "Realized-feedback seating"**, verbatim:

> *(renderer reads the predecessor's notes and adapts its seat). Harm: re-imports render-time
> decision-making (R2/A005 breach), and it is `_thread_bar_octave` again -- the deleted repair
> whose tombstone names the pattern. The plan must own the octave (L025); the renderer proves,
> never chooses.*

That rejection was registered 2026-08-27; this seating landed 2026-09-02, five days later, on its
own ear evidence, and nothing noticed the two met. The code's own L028 justification calls them
"two **planned** seam pitches" -- they are not planned, and that word is corrected in this commit.

**The ear is not the thing in dispute.** Bob's 2026-09-02 verdict was about the RESULT -- a
register that travels with the music instead of sitting on one number per episode -- and that
result is right. What is wrong is the MECHANISM: the same interpolation can be stated from the
PLAN's own seats, which the register DP's span chain already holds, and then the octave is
authored rather than read back (L025).

## Measured

Twelve pieces, `invention` x C, G, Am, Dm x seeds 1000-1002 on master `23761dcc`; each episode bar
attributed to the realiser the trace names for its reps, against the episode's own planned band:

| realiser | bar-voices | notes outside the episode's own band |
|---|---|---|
| **certified arpeggio** | 330 | **29%** |
| transform rep | 26 | 10% |
| all episode bar-voices | 440 | **26%** (84 of them in mixed-realiser bars) |

The arpeggio is 330 of the 356 apportioned bar-voices and carries the whole effect, exactly as its
own docstring predicts. The transform reps' 10% is a separate, much smaller question.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key C --seed 1000 --out output\f0518 --no-pdf --mechanical
```

The `.trace`'s `L2 Episode` lines now carry the planned band (`band v0=(62,74) v1=(48,58)`) --
added in this commit, because the one register bound the episode planner produces was written
nowhere a reader could hold it against the notes, which is half of why this went unmeasured. The
`L2e Episode bar N (rep R, ...): realised by ...` lines name each rep's realiser.

## What this changes about S3

`register_authority.md` S3 says the episode's register is "planned per-span from the script". This
measurement says what that has to mean, and it is not what this finding first assumed:

- **Not "place the band better".** The band is not what the carrier follows, so a better-placed
  band would move the fallback and nothing else.
- **State the INTERPOLATION in the plan.** The carrier's band should run from the previous span's
  planned seat to the next span's, by the rep's position -- the same shape it has today, with the
  endpoints taken from the DP's chain instead of from `all_notes`. That removes the S7 breach,
  keeps the behaviour the ear approved, and makes an episode's window statable at plan time, which
  is what #0515's remaining half needs.
- **The plan-time window then follows for free**, and the residual against it is the honest measure
  of the carrier's own spread rather than of a bound nobody was using.

## Why its own session

It changes where every episode's register comes from, so it moves notes in every imitative genre
and goes to Bob and then the ear. And it needs one design decision first: the DP's window is
per-candidate while an interpolated band is per-TRANSITION (it depends on both neighbours' seats),
so either the window becomes transition-dependent or the episode takes the union of its endpoints'
bands. That is a real choice with a measurement behind it, not a detail.

## BUILT, MEASURED AND REFUSED BY THE EAR (2026-09-21) -- the design decision is now ANSWERED

The fix this finding proposes was built end to end on `s/f0518-epcert2`, measured over twelve
inventions, taken to a blind Bob read, and **REVERTED**: he named a fault it caused. Everything
below is the evidence the next session needs; none of it has to be re-measured.

### What was built

`driver_spans._planned_entry_seam`: the endpoints read off the PLAN -- the last pitch the
adjacent entry's plan gives the voice, and the first pitch the next entry's plan gives it
(`EntrySpec.octaves` + `entry_material_line.entry_line`, resolved through `_degree_octave_midi`
in the entry's own `local_key`). `driver_pipeline` called it instead of `_voice_pitches_before` /
`_voice_pitches_within`, and those two `all_notes` readers -- whose only caller it was -- were
deleted. `_interpolated_centre`, `_BAND_REACH_SEMITONES` and the compass hold were untouched:
only the provenance moved.

### Fact 1 -- the plan states every ENTRY-adjacent seam pitch EXACTLY. Do not re-measure this.

Twelve inventions, `invention` x C, G, Am, Dm x seeds 1000-1002: the planned pitch equals the
realised one in **184 of 184** closing seams and **112 of 112** opening seams. Zero delta, every
row. The entry half of this fix is therefore free and byte-inert, and the 2026-09-02 seating the
ear approved is reproduced exactly wherever an entry is the neighbour.

### Fact 2 -- it CANNOT come from the DP chain, which is what this finding proposed

Two things this finding did not know when it named that source:

- The register script covers only genres that declare a `register_slice` -- invention and the
  preludes. **Duetto and sinfonia declare none** (`register_driver_step.run_register_plan`
  returns None), and the duetto renders the same certified arpeggio. A script-sourced
  interpolation leaves its carrier with NO endpoints at all, collapsing it to the
  one-band-per-episode seating Bob refused on 2026-09-02.
- The DP chain holds entry and episode spans and **no cadence span at all**
  (`register_script_costs.build_dp_spans`), while **36 of 92** episodes over the census run
  straight into a cadence -- 39%, and `assemble_script` leaves a cadence bar TACET.

The entries' own planned lines answer both: every imitative genre owns them, and Fact 1 says they
are exact.

### Fact 3 -- THE ANSWER TO THE OPEN DESIGN QUESTION: an episode running into a CADENCE must still be given a planned departure

This is what the build got wrong, and the ear caught it. The plan states no register for a
cadence in any form the episode can read -- a template stamp's pitches live behind its template
load and its suspension/raise geometry, a RETRIEVED final's seat is chosen at render time from
the frame's gather target -- so the build gave those 36 episodes NO departure and let the carrier
hold its arrival register, which is the rule `_interpolated_centre` already states for a voice
absent from one seam. Measured cost before the listen: the last rep's band centre moves a median
of **4** semitones (max 20) over the 72 cadence-adjacent rows.

**Blind Bob, on the error-clean invention C/1000 (0 errors, 4 warnings), returned NOT FIT and
named it at HIGH confidence:** *"Bar 28 finally moves, descending A5 to D5 -- except it gets its
A5 by a jump of twenty-one semitones from the C4 that ended bar 27. The peak is not reached. It
is teleported to."*

He is describing the built surface note for note. Bar 27 voice 0 ends on **C4 (60) only in the
built version**; on master it ends C5 (72). The seam measures:

| seam (invention C/1000, voice 0) | master | built |
|---|---|---|
| bar 27 -> 28 (episode 22-27 into a TEMPLATE cadence) | **+9** | **+21** |
| bar 19 -> 20 (episode 17-19 into a TEMPLATE cadence) | +5 | **+2** |

And Bob PRAISED the second one in the same read -- *"Bars 17-20 -- GOES SOMEWHERE, and this is
the best writing in the piece"* -- which sharpens the root past "the glide is lost": **with no
planned departure the episode lands wherever the previous entry happened to leave it, so the
cadence seam is a coin flip.** One of the two came up heads. That is the coupled-space signal,
and it is why the cheap version of this fix is refused.

**So the design choice this finding delegated to the session is settled, and against the option
the build took.** The cadence seam needs a PLANNED target, which means the plan must state a
cadence's opening register -- cadence spans in the DP chain, or `CadenceSpec` stating a band the
way `EntrySpec` does. That is planner work. Letting the episode read the stamp's realised
opening pitch for those 36 seams is the breach this finding is about, and keeping it for 39% of
episodes while calling the rest fixed would hide it rather than close it.

### Fact 4 -- REFUTED, so it is not re-run: the provenance fix does NOT move the 24%

Over the same twelve pieces the share of episode notes outside the episode's own planned band is
**24% before and 24% after** (certified arpeggio 29% -> 30%, transform 6% -> 5%;
`tools/probe_episode_band_overflow.py`). The chase up to a cadence's opening flourish is simply
replaced by a hold at the previous entry's close, and both sit outside a band neither was ever
following. This finding's own body says as much -- *"the 26% is not an overflow"* -- and the
measurement now proves it. **That share is #0515's target, not this one's. Do not re-open #0518
on it, and do not tune the absent-seam rule to move it: that is the knob-reflex the method
forbids.**

### Census of the built version, for the record

12 inventions composed, **8 of 12 error-clean** -- the identical set to master (Am/1002, C/1001,
Dm/1002, G/1000 carry one pre-existing error each). Warnings 103 -> 100. Targeted tests green
(84). Note-level diff: **0 bars moved outside a cadence-followed episode**, all twelve pieces --
the prediction held exactly, which is why the attribution of Bob's bar-28 fault is certain.

### What the next session should build

1. Give the CADENCE a planned opening register (the planner side), then
2. `_planned_entry_seam` as built, extended to read it, and
3. one blind Bob read on invention C/1000 -- bar 27 -> 28 is the falsifiable seam, and `+9` is
   the number to beat, not `+21`.

Bob's other refusals in that read are pre-existing and belong elsewhere: the episode lower voice
being chord figuration rather than a line (and the parallel octaves that follow from it), the
subject returning note-for-note identical at every entry (#0497 / #0513's class), and the
bars 22-28 stall from a sequence restating one figure at unchanged pitch. None of them is this
finding.

## Re-confirmed and not re-attempted (2026-09-21, `s/f0439-ep3`)

Checked for reachability and left alone, so the next session does not re-derive it. Fact 3's
conclusion holds against the code: a planned cadence register would have to come from
`CadenceSpec` (`src/common/domain_cadence.py`) or from cadence spans in the DP chain
(`src/planner/register_script_costs.build_dp_spans`), and `_planned_entry_seam` would sit in
`src/driver_spans.py`. The remaining work is PLANNER work exactly as Fact 3 says, and it is not
reachable from the episode renderer.

Fact 4's insensitivity also survives an unrelated change to the episode surface. #0439's class-1
repair fills every fragmented repetition's follower to the end of its span -- more episode notes,
on the transform path -- and over five inventions the share of episode notes outside the episode's
own planned band moves **21% -> 22%** (transform realiser 4% -> 4%; the certified arpeggio's 27% ->
29% is bar RE-ATTRIBUTION, its bar-voice count rising 90 -> 96 as mixed-realiser bars fall 44 ->
42). The share does not track the episode's notes because the band is not what the carrier
follows, which is this finding's own body. It remains #0515's target, not this one's.

## Resolution

**IMPLEMENTED 2026-09-21 on `s/f0518-plan`. The S7 breach is closed and NOT ONE NOTE MOVED.**

The owed half was "the cadence must state its own opening register", and it does -- but not from
where this finding's Fact 3 guessed. The source is each adjacent span's OWN authority, and both
are pure functions of the plan (A005: no RNG, no read of anything sounded), so an episode's
window is statable before a note exists:

* the ENTRIES through `composition_model.imitative_sounding.entries_sounding` -- already "the one
  statement of what an imitative plan's entries sound" (#0462), the exposition through the
  exordium's own recipe and each later entry through `entry_raw`, R016-truncated exactly as it
  will be rendered;
* each CADENCE through the stamp `render_cadence` makes of its own spec -- template close and
  retrieved Bach final alike. A `CadenceSpec` field was not needed and would have been a second
  home for the stamp's geometry (L017): the template's suspension split and the grid's spelling
  live behind the renderer, which is exactly why `CadenceSpec.octaves` alone could not state the
  opening pitch.

`driver_spans.planned_stamp_pitches` builds that statement; `planned_pitches_before` /
`planned_pitches_within` replace `_voice_pitches_before` / `_voice_pitches_within`, which are
deleted. `driver_pipeline._render_episodes` now takes `pair` and reads the seam from the
statement. Episode notes are structurally absent from it -- an episode is the one adaptive
renderer, and its notes are the render-time state this read must not depend on.

### Three things measured first, which is why the build was byte-inert

`tools/probe_planned_seam.py`, over 5 inventions and 3 duetti:

| | inventions | duetti |
|---|---|---|
| episode CLOSING borders | 37 entry, 0 cadence, 0 episode | 35 entry |
| episode OPENING borders | 22 entry, **15 cadence** | 32 entry, 3 cadence |
| voice-seams the plan states exactly | **236 of 236** | **140 of 140** |

1. **Every episode seam borders a stamp** -- no episode borders another episode in either genre,
   so nothing is lost by refusing to read episode notes.
2. **The cadence half is exact**, retrieved final included: 15 of 37 invention episode openings
   are cadence-bordered (39%, this finding's own census figure) and all 36 voice-seams agree.
3. **`EntrySpec.octaves` + `entry_line` is NOT exact, and this finding's Fact 1 did not see it
   because inventions do not exhibit it.** Three duetto closing seams disagree, every one a
   STRETTO FOLLOWER whose line is cut at its entry bar (#0500): the full line's last degree is not
   the note it ends on (planned 52 against a sounded 60). `entries_sounding` reads the renderer's
   own R016 truncation and gets all three right, which is why it is the source and the octaves
   are not.

### The confirming compose

Six pieces -- invention C/1000, C/1002, G/1001, Am/1000, Dm/1001 and duetto C/1014 -- recomposed
and diffed against the same seeds on master: **all six `.note` files BYTE-IDENTICAL**. The
2026-09-02 interpolation the ear approved is reproduced note for note; only the provenance moved.
So blind Bob's bar-27 -> 28 seam on invention C/1000 stays at **+9**, and the `+21` teleport the
reverted build produced cannot recur: a cadence-adjacent episode now has a departure by
construction. Prelude C/1000 and sinfonia C/1000 recompose error-clean (the figuration and woven
paths ask the plan for no seam at all).

### What this does NOT do, deliberately

The share of episode notes outside the episode's own planned band is **21% before and 21% after**
(`tools/probe_episode_band_overflow.py`, the same six pieces; certified arpeggio 31% both sides).
Fact 4 already refuted any link, and the measurement holds a third time. That share is **#0515's**
-- the band is not what the carrier follows -- and this finding must not be re-opened on it.

Docs corrected in the same commit: `register_authority.md` S3 and S7 item 5,
`register_authority_specs.md` S3, `algorithmic_fingerprints.md` W5, and
`render_certified_arpeggio._register_frame` / `_interpolated_centre`'s L028 justification, all of
which said the endpoints were realised. #0414's `blocked_by: [518]` is cleared by this.
