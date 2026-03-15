Now let me read the POC files:Now let me read the session state and then analyse:I have all the files. Here is my analysis.

---

## Bob's Assessment

*Bob reads freude2.note as a score. He does not see code.*

---

**What is this piece?**

A 24-bar two-voice C-major invention. Exposition bars 1–4 (subject then tonal answer), development bars 5–20 with alternating episodes and entries moving through G and A minor back to C, peroration bars 21–22, cadence bars 23–24. The structure is correct. The harmonic journey is coherent. The subject itself is a recognisable descending semiquaver figure (G–F–E–D in the soprano, bars 1–2), inverted in the development, recapitulated at the close.

---

**What do the voices do?**

They are mostly independent, occasionally locking into parallel unisons.

*Bar 8, beats 1–3:* The soprano and bass arrive simultaneously on E above E, then C above C, then E above E again — three consecutive beats in locked octaves, both voices moving by the same third in the same direction. The voices are not in counterpoint here; they are doubling each other at the octave. The musical consequence is that the passage sounds like a single voice.

*Bar 16, beats 2–3:* Both voices descend a third together, landing on A above A (beat 2) and then F above F (beat 3). Parallel octaves across both beats — clearer and more damaging because the motion is by similar direction into a perfect interval twice in succession.

In the episodes, the bass imitates the soprano one bar later. In bars 5–6 this works: bar 5 has only the soprano running D–E–C–D (the subject head, sequential), bar 6 adds the bass a bar behind. The result is thin in bar 5 but the imitation is audible when it enters. In bars 9–10 (the A-minor episode) a specific note sounds wrong: beat 3 of bar 9 in the soprano lands on G# — the raised leading tone of A minor as a strong-beat arrival. This is not a passing tone approaching A; it falls to F on beat 4. G# down to F is a diminished third, and the effect is of a chromatic intrusion with nowhere to go. The same figure appears in the bass in bar 10.

---

**Where is the tension, and where does it go?**

The piece should build toward the stretto at bars 15–16 (both voices entering with the subject half a bar apart, which is musically the climax), relax through the long episode at bars 17–20, then settle into the peroration and cadence. That is the intended arc.

What actually happens in terms of register: the soprano reaches E5 (bar 15) at the stretto — but the episode at bars 17–20 rises to G5 at bar 19. The music goes higher after the climax than at it. The peak arrives four bars too late. The stretto sounds like a preparation for something that never quite lands. Bar 19 is louder (higher, more intense) than the climax entry at bar 15.

There is a second problem at the stretto itself. The subject head in the soprano at bar 15 goes G4–F4–E5–D5 — the descending four-semiquaver figure that opens every entry suddenly has a major seventh leap between its second and third notes (F4 up to E5). The subject's character, which in every previous entry has been a smooth descending stepwise run, is broken at the moment it should be most recognisable and most forceful. The stretto does not land with the authority the rhetoric requires.

---

**What is wrong with the voices elsewhere?**

*Tonal answer (bars 3–4 and 21–22):* The subject head in the tonal answer starts F–F rather than G–F. Two consecutive semiquavers of the same pitch open both the second exposition entry and the peroration entry. The downward motion of the subject head is neutralised at both appearances of the tonal answer.

*A-minor episode bass (bar 10):* The lowest note in the piece, E2 (MIDI 40), appears on beat 2. This is below any plausible bass register in a two-voice invention and gives that bar a subterranean quality that nothing around it calls for.

*CS repeated notes (bars 22 particularly):* The countersubject contains pairs of identical pitches at quaver duration — A4–A4 and A4–A4 again within the same bar. These appear as a tremolo figure without the tremolo's energy: two distinct articulated quavers on the same pitch, static in both melody and rhythm.

*Cadence, bar 24 beat 3:* The soprano moves from D4 to C5 — a leap upward of a major seventh — to land on the final tonic. A cadence should converge to the tonic by step or by falling third; a major-seventh ascent to the final note is unconventional and sounds effortful rather than settled.

---

**Summary**

The piece has a coherent structure, a recognisable subject, and a usable harmonic journey. It fails in three perceptual dimensions. First, the register arc peaks in the wrong place: the post-climax episode is higher than the climax. Second, the stretto — the dramatic centre of the piece — disfigures the subject head with a large leap, so the climax sounds clumsy. Third, two passages of parallel octaves (bars 8 and 16) remove the sense of two independent voices for six beats in total. The Am episode's G# strong-beat arrivals add a chromatic disturbance that has no resolution.

The piece can be played. It has moments — the inversion entry at bars 7–8 is clear and purposeful. But the rhetorical arc fails at its peak, and the voices lose their independence at the wrong moments.

---

## Conductor's Analysis of planner_design.md

Bob has given us a precise list of faults. Cross-referencing with the design document shows which it addresses, which it leaves open, and one gap that is not documented anywhere.

---

### What the design correctly addresses

**Register arc / climax mismatch (Bob's primary fault)**

The POC hardcodes `CLIMAX_BAR = 18` in the register interpolation, but the skeleton places `is_climax = True` on bars 15–16. These two facts are disconnected. The register target therefore peaks at bar 18, which falls inside the 4-bar episode that follows the stretto — and the episode's sequential transposition keeps pushing the soprano upward through bar 19.

The design document fixes this correctly: *"The climax bar is a consequence of this choice [the climax slot], not a formula applied to total_bars."* Once the skeleton builder sets the climax slot, register targets for all sections are derived from that slot's bar, not from a constant. The episode at bars 17–20 would then receive a register target that is declining (post-climax), not still rising.

**Stretto subject head disfigurement**

The leap F4→E5 at bar 15 happens because the register has risen far enough that E4 falls below the lower bound. If the register peaks at bars 15–16 rather than bar 18, E4 will be within bounds at bar 15 and the octave displacement will not occur. This fault is a downstream consequence of the climax mismatch and will resolve when the register arc is corrected.

**Seam pitch threading**

The design specifies threading the last strong-beat pitch of each section into the first note of the next. This is a genuine improvement over the POC, where each section's octaves are computed independently. Some of the awkward entries (e.g. the bass in bar 3 starting on F2 before jumping to F3) are caused by independent octave assignment rather than by the section content itself. Threading would constrain first-note octave choices to approach smoothly from the preceding section.

**Treatment sequence**

The design requires the skeleton to assign treatments globally before any section is filled. The POC's development sequence (statement, inversion, inversion, stretto, statement) is reasonable for a 24-bar piece, and the design's normative arc would enforce at least this level of variety.

---

### What the design does not address

**Parallel octaves (bars 8 and 16)**

These are counterpoint faults inside sections. The skeleton planner does not see individual notes. The design document explicitly defers this to the Counterpoint checker, which is in the roadmap but not yet specced:

> *"Until this module is specced and implemented, `trace_faults([])` is called after `validate_render`."*

This is the right architectural location. The parallel octaves will not be caught by anything in the current design until the checker is specced.

**G# as a structural sequential note in minor-key episodes**

The cs_tail fragment contains degrees [3, 7] (E and B in C major, or equivalently any two consecutive degrees at the end of the CS). When transposed into A minor, degree 7 becomes G# raised — the harmonic leading tone. The episode renderer places this on a metrically strong beat as the top note of the sequential figure, which is wrong. In baroque practice, the raised 7th in a minor key is a cadential leading tone; it does not function as a structural sequential target.

The planner_design.md says the episode planner "derives fragment, transposition interval, and imitation offset from the declared key pair and bar count." It does not specify how the episode planner should handle fragments containing harmonically unstable degrees in the target key. This is a gap in the episode_planner spec, not in the skeleton design. **The fragment selection algorithm needs a rule: if any fragment degree, when evaluated in the target key, is the raised 7th of a minor key, reject that fragment and fall back to subject_head.** This belongs in the episode planner spec.

**Repeated notes in the countersubject**

The cs_degrees list for subject09 contains two adjacent 3s, two adjacent 6s, and two more adjacent 6s. When the CS is rendered, these become two consecutive semiquavers or quavers of the same pitch — not a tie, but distinct repeated notes that sound as a stutter. This is a property of the subject data and is outside the planner's scope. However, the entry renderer could detect immediately adjacent identical pitches in the rendered CS output and raise a warning. As it stands, the system generates the stutter silently. This belongs in a subject validation rule.

**Tonal answer repeated note**

`apply_tonal_mutations` shifts the first note from G (degree 5) to F (degree 4) for the tonal answer, making the first two semiquavers of the answer both F. This is a consequence of how the mutation is applied to an already pitch-assigned list rather than to the degree list before rendering. The design does not address this; it is an entry_renderer concern.

**Cadence soprano leap**

D4→C5 (major 7th up) at bar 24 beat 3 is a template rendering issue. The `assign_octaves` function placed D4 because D3 was below the register floor. The final note C5 is then a natural choice for register. The leap arises because the template assumes a descending soprano line (4–3–2–1) but the register floor pushes the penultimate note up and the final note further. The design does not address this; it would require the cadence renderer to check that final-approach intervals are within melodic bounds.

---

### One undocumented gap

**Episode sizing for same-key passages**

The design says: *"Sizes episodes from the key distance they must bridge: the number of bars is derived from the transposition steps required."*

The 4-bar C→C episode at bars 17–20 has no key distance to bridge. Its transposition is 1 diatonic step per bar (the minimum), and four bars of sequential transposition at trans=1 creates a continuously ascending line that reaches G5. A same-key episode has no principled derivation for its bar count under the current rule. The skeleton builder, as designed, would need a specific rule for this case — something like: a same-key episode defaults to 2 bars. Without this, the skeleton builder could produce the same 4-bar same-key episode the POC produces, and the register issue would persist even after the climax bar fix.

**This gap needs to be added to the planner_design.md.** Same-key episodes are a structural case that the "key distance → bar count" rule does not cover, and a wrong bar count here is the proximate cause of the post-climax register peak.

---

### Summary table

| Bob's fault | Planner design addresses it? | Where the fix lives |
|---|---|---|
| Register peak after climax (bars 17–20) | Yes — climax from skeleton slot | skeleton_planner + register_target |
| Stretto subject head disfigured (bar 15) | Yes — downstream of above | Same |
| Parallel octaves (bars 8, 16) | No | Counterpoint checker (roadmap) |
| G# strong-beat in Am episode | No | episode_planner spec — fragment selection in minor keys |
| CS repeated notes | No | Subject validation or entry_renderer warning |
| Tonal answer repeated note | No | entry_renderer — apply mutations to degrees before rendering |
| Cadence soprano leap | No | cadence_renderer — melodic interval check on approach |
| Same-key episode bar count unspecified | Gap not documented | planner_design.md needs a same-key episode rule |

The design is sound as far as it goes. Implementing it will fix the two most audible problems (register arc, stretto disfigurement). The remaining faults require separate action: two in specs that do not yet exist (counterpoint checker, episode fragment selection in minor), two in renderers (tonal answer, cadence leap), and one gap that needs adding to planner_design.md before the skeleton builder is specced.