# Musical gesture library

Tier 4 specification and implementation plan · 18 November 2026

Scope ruling: dances and canons are shelved. Exclude both from implementation, calibration and audition selection. Use an active prelude or imitative Form for the second integration.

## 1. Purpose

Give Sérenda reusable ways to depart from an expectation the music has created. A listener should recognise the material or pulse that sets up the gesture and hear how the piece continues afterward. The library specifies reusable musical actions. A Form supplies the musical opportunities, protected material and continuation constraints. A genre or idiom may enable an action where listening and corpus evidence warrant it.

`GestureSeed` already names thematic material in the code. Retain that meaning. The catalogue below describes actions on planned material and will use the engine's existing device and plan types wherever they express the action.

## 2. Catalogue

| Action | Opportunity and planned change | Protected material and continuation |
|---|---|---|
| Interruption | A heard figure returns over stable support. Release its carrier on a planned rhythmic boundary and keep the support audible. | Keep the figure recognisable before the release. Plan the next entrance. Use `PresenceRest`. |
| Turn | A returning head has a note that can accommodate a short neighbouring figure. Allocate the subdivision within that note's time. | Keep the thematic pitch and arrival, spell the neighbours against the grid and check reach. |
| Pedal flourish | A held part supports a line with time to take a longer route to a destination. Plan a run or broken-chord cell. | Keep the pedal and landing. Give this action the most selective eligibility. The operator liked the gesture and asked for sparse use. |
| False ending | A prepared arrival offers a plausible alternative harmony and there is room for another phrase. Plan the diversion and the later arrival together. | Use the cadence and harmonic planner. Protect obligatory structural closes. The existing deceptive cadence is one way to achieve this. |
| Echo | A recognisable call can move to another part. Assign the answer and its accompaniment together. | Preserve the relevant contour and rhythm. Respect the receiving part's compass, the formation's crossing rules and the scope of complete subject statements. |
| Metric feint | A pulse is established and a window can sustain a conflicting grouping. Plan the alternative group starts and the return to the prevailing pulse. | Preserve the notated metre, duration and harmonic obligations. The 3/8 audition used 3+3 quavers against 2+2+2 across two bars. This received the strongest positive feedback. |
| Stubborn repeat | A short cell can recur while the supporting harmony or part changes. Plan the extra statement and an exit. | Keep the melodic identity and apply the existing literal-repeat rule at its own scope. |
| Thinning | A comparatively busy texture can give way to one clear carrier. Plan which part rests and how it re-enters. | The remaining part must make musical sense through the gap. Use `PresenceRest` where a part is silent. |
| Delayed resolution | A prepared note can survive a harmony change and resolve after the other part moves. Plan the preparation, hold and resolution together. | Use the cadence or suspension authority. Validate the actual sounding preparation, dissonance and resolution. |
| Bigger return | A recognisable return has room for a heavier attack or chordal texture. Plan octave support or a chordal restatement. | Keep the tune audible and check actual hand span, held keys and collisions. A keyboard can use the grip machinery where its contract fits. |

The first eight actions have explicit listening feedback. Both endings were liked, and the ordinary treatment remains a valid choice. Delayed resolution and bigger return have audition clips and await an explicit verdict. E-flat Essercizio 217 is the untouched reference for regression checks and listening.

## 3. Planning contract

1. **Identify opportunities in the owning Form.** Supply a time window, involved parts, the musical fact that establishes expectation, protected notes or obligations, and the required continuation. In a periodic Form that fact might be a returning figure. In imitation it might be a repeated episode cell while a complete subject remains protected. A continuous prelude can supply pulse, pedal or register context without a literal return.
2. **Prove feasibility before selection.** Compute admissible choices from the actual rhythm, harmonic grid, part geometry and boundary state. Check the approach and exit along with the window. Use existing checker predicates where they are the authority. A failed candidate leaves the ordinary plan available. The planner can choose another admissible site. The executor emits the selected plan without retries.
3. **Store the decision in the existing plan owner.** A rest is a `PresenceRest`. A changed cadence belongs to the cadence plan. A change of owner belongs in the owner schedule. For the first metric-feint cut, add a typed grouping record only where the existing cadence tell cannot express a mid-phrase window. Record its start and end, the group starts in notated time, the carriers, and the restoration point. The score and performance paths read that same record according to what each supports.
4. **Resolve overlaps at planning time.** Check ownership before applying two changes to one span. A protected structural cadence or complete subject keeps its obligation. For the first pass, allow one selected intervention per window. Establish combinations by a separate listening comparison.
5. **Make placement traceable.** Log the musical setup, chosen span and parts, planned change and exit, and any rejected candidate needed to explain the selection. Keep parameters in genre or idiom data once measured. The first audition uses a pinned opportunity for comparison only. A production rate needs evidence from the relevant corpus slice and a listening gate. Different Forms can use different policies.

No global note-processing pass is needed. Shared actions specify a common musical contract, while the planner and executor that own the affected material carry the decision through normal composition.

## 4. User controls

Provide a brief-level ornamentation setting with plain, moderate and ornate presets. It changes how often the planner takes an eligible ornament opportunity, using the form's measured placement policy and the seed. It does not alter the notes or duration of a chosen ornament, or enable a gesture without a suitable musical context. The plain preset disables optional embellishment; a genre can still require a characteristic composed or cadential ornament. A pedal flourish remains selective even at the ornate preset. A separate gesture rate can govern interruptions, echoes and deceptive arrivals.

Both signed and written-out ornaments count toward optional ornamentation. Written-out notes belong to the checked score, and dedicated producers may use its 1/64 engraving grid. A sign is engraved on its host and goes through shared, deterministic expansion before the mechanical and humanised MIDI paths split. Relative accentuation in a metric feint is performance data; a metric displacement written into the rhythm belongs to the score. See [Notation output](notation_output.md#8-ornaments-articulations-slurs).

The opt-in brief field ornamentation now accepts plain, moderate and ornate. The first consumer is the periodic return-turn policy. It takes zero, at most one, or at most three eligible return openings respectively, preferring the latest. Each site requires a returning two-tune topic, an ungripped opening, and no overlapping metric feint. These audition limits are provisional. The option does not affect required cadential ornaments. Two-part block-path imitation uses the same budget for signed turns in developed episodes. It takes at most one turn per episode, on an interior weak-beat chord tone with stable lower support, safe auxiliaries and room to resolve inside the host. Complete subject entries and cadence material are protected. The A-major Duetto at seed 12241 preserves all written pitches, timing and subject entries with the ornate preset, adding three signs in episodes. Exclude Scarborough Fair and Korobeiniki from the project audition set.

The solo passage Form can write a short upper appoggiatura on a weak-beat chord tone above a pin. It divides the host sixteenth into two 32nds, starting on the upper neighbour and resolving to the original pitch. Four 64ths on a single host were refused on cello playability. The planner checks compass and the harmonic slot and avoids metric feints, the pin itself, the lower attacks, and the passage's first and last bars. Plain takes none, moderate takes up to one, and ornate takes up to three in score order, with at most one per bar. These are audition limits.

### Instrument playability

Calibrate every instrument for a skilled, non-virtuoso player. A realisation qualifies when such a player can execute it reliably at the planned tempo, in the specified register and articulation, with its actual approach and exit. Use that standard when setting and validating capability limits.

The short upper appoggiatura requires an actuator declaration `appoggiatura_min_attack_ms`. For cello, 127 ms is a provisional planning floor for this figure, based on the accepted 59 BPM audition. Compare the interval between planned attacks at the resolved brief tempo. An instrument without a declared floor leaves this optional figure out. Playback tempo overrides and humanisation occur after planning.

The Form supplies the ornament opportunity and musical constraints. The instrument capability determines which realisations the assigned player can execute. Evaluate the actual attack sequence at the resolved tempo, including the approach and exit. Reuse the instrument's reach, simultaneity and breath constraints. For strings, distinguish a figure that fits one string and hand position from one that needs a crossing or shift. Extend the instrument capability with measured limits for the relevant transitions and articulations as evidence becomes available. Humanisation and sample playback settings describe the render and do not establish physical capability.

The rollout covers every supported instrument and its relevant registers. The operator's starting guidance is that 64th-note ornaments are usable on harpsichord, more restricted on organ and violin, and out of bounds in the low register of bowed strings. Use this to choose contrasting audition cases. The denominator describes the figure at an audition tempo. Encode the eventual limits in elapsed attack spacing and the technique involved, with register and transition conditions wherever they affect playability. Check each instrument's applicable ornament realisations before enabling them in a Form.

For calibration, distinguish what the player can execute from what the instrument makes audible. For bowed strings, compare fingered changes under one bow with fresh bow attacks, string crossings and shifts. Bow acceleration, force and contact point affect the attack transient; register matters, but pitch period alone cannot provide a timing limit. For harpsichord, measure alternating keys separately from repeating a key, which requires the jack to reset. For organ, test the rank or registration and its attack and release, separately from key motion. For winds, distinguish fingered slurs from rearticulated notes and include breath and fingering transitions. Record instrument or setup, sounding pitches, articulation, attack spacing, and whether the intended pitches remain distinct. A sample render can demonstrate audibility for its patch; performer or instrument evidence is needed to calibrate physical limits.

[lampis-2024-bowed-string-transients](../Tier6_Reference/bibliography.md#lampis-2024-bowed-string-transients) · [chadefaux-2013-harpsichord-plectrum](../Tier6_Reference/bibliography.md#chadefaux-2013-harpsichord-plectrum) · [fletcher-1976-organ-flue-transients](../Tier6_Reference/bibliography.md#fletcher-1976-organ-flue-transients)

The episode-turn planner requires `turn_min_attack_ms` on the assigned actuator. The harpsichord uses a provisional 40 ms floor for the alternating-note turn, based on the operator's guidance and the Duetto audition at 93 BPM (about 40.3 ms). The organ render was only just audible in its patch and room. Leave its episode turns unlicensed pending calibration for a skilled player. Periodic return turns and required cadential ornaments have separate planning paths.

The F-minor cello prelude at 59 quarter-note BPM is the first calibration case. The operator rejected the four-attack turn at approximately 64 ms between attacks and accepted the two-attack upper appoggiatura at approximately 127 ms as subtle but audible. This case applies to the auditioned figure and its context. It supplies neither a universal cello attack-rate limit nor a limit for another instrument.

## 5. Implementation sequence

| Step | Build | Gate |
|---|---|---|
| 0. Catalogue and baseline | Save the audition comparisons, verdicts and exact briefs. Catalogue which actions already have live implementations and which exist only as sketches. Record the E-flat 217 score hash. | Every audition variant is identifiable and can be compared against its own baseline. |
| 1. Metric feint on the periodic surface | Treat the existing cadential hemiola as precedent. Add a two-bar, mid-phrase grouping plan that preserves notated time and specifies the articulation needed to make the grouping audible on harpsichord. Start with the auditioned C-minor passage. | The plan marks the intended accents and restores the base pulse. No new hard faults. The listener hears the regrouping in a short blind A/B. |
| 2. Prove reuse in another Form | Use the same grouping record and articulation realisation in a triple-metre passage of a different Form, selected from the live roster. Its planner supplies its own setup and exit. Separately exercise an interruption through the shared presence-rest contract in a context where another part carries the music. | A second Form consumes each shared contract without copying the Essercizio placement rule. Compare both on their own musical grounds. |
| 3. Add turn, echo and thinning | Integrate the written-out turn through the existing ornament and spelling authorities. Use the owner schedule for echo where the Form has one, and presence rests for thinning. Land each action separately. | One heard case, one rejected case and one unchanged comparison per action. Check physical reach and preserve protected statements. |
| 4. Integrate existing harmonic and textural devices | Audit when the current cadence planner already supplies deceptive arrivals or suspensions. Add only the missing phrase-level setup or continuation. Evaluate stubborn repetition and larger returns through the figure and grip planners. | The shared checker and owner still agree. The operator confirms delayed resolution and bigger return before production placement. |
| 5. Calibrate and enable | Measure qualified opportunities and actual use in the relevant corpus slices, then audition a small cross-Form set. Enable by genre or idiom as evidence accumulates. Leave the pedal flourish sparse. | Frozen no-gesture controls are score-identical. Protected material remains intact. Auditions show contrast that still serves the phrase. |

## 6. Verification

Implementation checkpoint: `metric_feint: true` is an opt-in brief field as of this worktree. The periodic Form identifies a two-bar returning topic over held bass. The solo passage engine identifies two interior bars of a pinned figure with attacks on the group boundaries and room to restore the pulse. Both write the same grouping record and use the same performance-sidecar replay. Essercizio C minor 917 and cello prelude F minor 1006 produced byte-identical mechanical scores with the switch off and on. The lighter cello articulation was approved. The returning turn was approved in C minor 917 with the sign engraved in LilyPond and MusicXML. The existing Duetto exchange was approved as an engine-realised echo. The periodic thinning trial schedules one full-bar bass PresenceRest immediately after an eligible return and removes that bar from bass and grip planning. The resumed bass gets a new entry seat. C-minor 917 thins in bar 79 and resumes in bar 80 with zero checker errors. Grouping notation and corpus-calibrated placement remain separate steps.

For each action, first predict audible movement and which score or performance events may change. Test the enabling case and the closest ineligible case. Confirm against whole-piece checker verdicts and span constraints, then audition a short excerpt with enough preceding music to hear the setup. A follow-on fault sends the design back to its cause. Checker counts establish eligibility, while the listening comparison establishes musical value.

For metric feint specifically, compare the new planned 2+2+2 grouping with the 3+3 control at matched tempo and loudness. Inspect the MIDI articulation and notated groups separately. A harpsichord render must communicate the feint through note lengths, attacks or texture, since velocity alone is unreliable there.

## Sources and auditions

- [Genre axes](../Tier1_Normative/axes.md)
- [Surprises](../Tier1_Normative/definitions.md:1166)
- [Plan and execute](../Tier3_Design/plan_execute.md:27)
- [Presence rest](../../src/common/domain_presence.py) · [Cadence tells](../../src/planner/cadence_planner.py:96) · [Ornament devices](../../src/planner/ornament_devices.py)
- [Interruption and turn](C:/Users/Momo/.codex/visualizations/2026/11/17/01a1eb5c-ab0e-76c0-afa3-36bb94ec00a2/return-audition/listening-verdict.md)
- [Gesture audio folder](C:/Users/Momo/.codex/visualizations/2026/11/17/01a1eb5c-ab0e-76c0-afa3-36bb94ec00a2/gesture-auditions)
- [E-flat 217 reference](C:/Users/Momo/.codex/visualizations/2026/11/17/01a1eb5c-ab0e-76c0-afa3-36bb94ec00a2/wild-essercizio/Essercizio-E-flat-major.flac)
