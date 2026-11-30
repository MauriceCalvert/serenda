// Observed trace prefixes, indexed in docs/guides/trace_help_keys.md.
const TRACE_MESSAGES = [
  ["bar","Score checker finding","This line locates a score-checker finding. The named rule explains what the checker objected to. Use the detailed diagnostic to locate the finding in Piano roll."],
  ["Breath report (report, never gating): q=","Breath measurement","The figures give the tempo, the number of uninterrupted stretches and the longest stretch. The report also compares any planned breaths with those observed. This measurement does not block playback."],
  ["Chromatic hinge before bar","Chromatic transition","The chord before the arrow leads into the chord after it. The listed bar is where that chromatic turn takes effect."],
  ["Device:","Contrapuntal device planned","This placement comes from the composition plan. The entry or episode, part and bar locate it. Open Piano roll there to inspect the realized notes."],
  ["Devices:","Device placement count","This counts planned treatments beyond plain subject statements. The individual Device lines give their locations and parts."],
  ["Faults:","Score checker totals","This counts errors and warnings separately. Errors fail the score gate. Warnings point to passages worth checking in Piano roll."],
  ["Ground statement","Repeat of the ground","The statement number identifies this repeat of the recurring foundation. Its key and chord choices describe the harmony above that repeat."],
  ["Ground: part","Repeating ground part","This identifies the performing part and the number of repeats. Each group in the pattern gives a note's onset within the cycle, duration and MIDI pitch."],
  ["hard_fault_count:","Hard faults","This count is printed with decimal places alongside the other evaluation scores."],
  ["harmonic_quality:","Harmonic consonance","This score measures the consonance of sounding intervals, with weight given to their position in the metre."],
  ["Itinerary declamation:","Changes of delivery","Each group gives the starting bar, the type of figuration or delivery, and the key for that part of the piece."],
  ["key_correlation:","Key fit","This score compares the distribution of sounding pitch classes with the expected profile of the key."],
  ["L1 Canon: subject admitted at draw","Canon subject accepted","The subject passed the canon planner's compatibility check at the reported draw. The answer follows after the given distance and transposes by the given number of semitones."],
  ["L1 Development blocks=","Development sections","Each entry reads as a device, its length in bars, and its starting bar after the @ sign."],
  ["L1 Development: walk=","Development route","The walk lists the planned development devices in order. The remaining fields describe the selection attempts, rejection reasons and structural requirements reported by the planner."],
  ["L1 Exhibition:","Featured device planned","The listed device is assigned to the given location in the plan. Check realized entries or the score to see how it sounded."],
  ["L1 Frame draw:","Form chosen","The planner drew the named form with the given seed, mode and metre. The named sections and lengths describe how its total bar count was allocated."],
  ["L1 Frame keys:","Keys by section","Each stretch lists its scale degree relative to home, local key and range of bars."],
  ["L1 Frame passages:","Passage and bass plan","Each named span gives its bar range and the kind of bass support planned beneath its figure."],
  ["L1 Frame pedals:","Sustained harmonic support","Each span locates a pedal and names its harmonic degree. I is home and V is the dominant."],
  ["L1 Frame placed:","Form fitted to the instrument","The chosen candidate seats the frame in the key and register shown. T is the tonic anchor, D the dominant and apex the intended high point."],
  ["L1 Grips: RH row (stay","Planned chord grips","The two hands have separate grip-selection settings. The counts show grip attacks, passages and redraws for each hand."],
  ["L1 Head: the subject's Kopfmotiv, intervals","Opening motif","These intervals describe the subject's short opening idea. Zero repeats a pitch, positive values rise and negative values fall."],
  ["L1 Heads:","Opening motifs reused","Read the bars to the left of <- as the destination and the bar to the right as the motif source. The bracketed values give its interval shape."],
  ["L1 KeyJourney:","Keys visited","Each key is followed by @ and the bar where it starts."],
  ["L1 Phrase material:","Phrase material reused","The bars to the left of <- receive material from the earlier bar on the right."],
  ["L1 Phrases:","Interior phrase endings","Each item gives the bar, cadence type and key. HC stops on the dominant. IAC and PAC are imperfect and perfect authentic closes."],
  ["L1 Plan:","Composition plan summary","The total includes both the main body and closing bars. The counts in this line refer to planned entries, episodes and cadences."],
  ["L1 SeamGrades","Strength of key changes","Each destination key is followed by the arrival bar, the kind of approach and its role in the journey."],
  ["L1 SeamTable","Key-change approaches by role","This groups the available transition grades by their role in the journey, such as middle or return."],
  ["L1 SeedForm: bars=","Initial form settings","This records the initial bar budget, closing reserve, key journey and whether the planner could vary the layout."],
  ["L1 Spans:","Form mapped to bars","Each item gives a range of bars, its local key and the role of that section."],
  ["L1 Subject: composed on demand (no library row), sounding in","New subject generated","Composer created a subject for this run and placed it in the stated sounding key."],
  ["L1 Subject: gesture","Subject gesture","These terms describe the building blocks of the subject, such as a neighbour figure, broken chord or closing rhythm."],
  ["L1 Subject: library row","Library subject used","This gives the library ID, how the row was selected and the key in which it sounds. Use Subject to inspect the chosen material."],
  ["L1 Subject: the tune","Imported tune read","Composer read the named tune from its source and set it in the key shown."],
  ["L1 Subject: tune","Tune and pickup","This gives the selected tune and the number of notes before its first full bar."],
  ["L1 Surface:","Pitches by bar","Each bar number is followed by the pitch or collection of pitches reported for that bar."],
  ["L1 Two tunes:","Two-tune figures","Each item places a figure at a bar. An asterisk marks a fresh start and a ~ offset marks related material shifted by the indicated amount."],
  ["L1 Two-tune spans:","Two-tune spans","The ranges locate the passages in the plan. R marks a return of earlier material."],
  ["L1 Variation","Variation plan","This gives the variation number, which part carries the tune, the rhythmic treatment and the planned chord sequence."],
  ["L2 Cadence bar","Cadence planned","The bar and key locate the intended close. The cadence code describes its kind, and the bracket records its role and other plan annotations."],
  ["L2 Canon form D022: bar","Canon opening shape and answer","The first location gives the prolonged attack in the opening voice. The second gives where the answering voice echoes it and for how long."],
  ["L2 Cause bar","Reason for the development event","This connects a bar to the development block and its role in the key journey. The block number is the planner's index."],
  ["L2 Entry bar","Subject entry planned","The bar, key and voice locate a planned entry. The treatment says how the subject enters and the cause identifies the planner's reason."],
  ["L2 Episode bars","Episode planned","This links two points in the piece using the named device. The keys show where the episode starts and ends, and the voice bands give its register limits in MIDI pitches."],
  ["L2 Mark bar","Phrasing mark","This locates a planned gesture or break and gives the reason it was placed there."],
  ["L2a Fidelity BREACH","Execution differed from the plan","The reported part and bar identify where the finished notes departed from a specific plan constraint. Use Copy diagnostic to report this run with the detail below."],
  ["L2a Fidelity REPORT:","Plan fidelity observation","This reports something the plan or realization audit observed. Any bar, part and rule reference below identify what was checked."],
  ["L2d Entry bar","How an entry was assigned","The treatment and cause identify the entry type. When present, the delay is the overlap spacing in whole-note units and the octaves map voices to their registers."],
  ["L2e Episode bar","Episode figures","The trace assigns the named figures to the indicated voices at this bar."],
  ["L2g grips bars","Grips planned and sounded","Compare the planned and struck counts for each hand. The final numbers summarize target and register constraints for the span."],
  ["L2h Harmony bar","Harmony at a score position","The first field places the harmony at a bar or fraction into a bar. The key gives the local context, the Roman numeral gives the chord and the final code gives its function."],
  ["L2h Harmony:","Cadence preparation","The trace explains why the harmony planner skipped or used a preparation at the named cadence."],
  ["L2h Harmony: imitative seam bar","Key change in an imitative passage","This explains how the music reaches the new key. Depending on the line, the preceding cadence connects the keys or the episode figure carries the change without a cadence."],
  ["L2h Harmony: no episode bar before","Cadence preparation skipped","The planner skipped an extra dominant preparation because it had no suitable episode bar or because an existing harmonic arc already controlled it."],
  ["L2s Organ body phrase","Organ development phrase","The phrase name gives the treatment used in the organ's body section. The tuple records its harmonic degrees."],
  ["L2s Organ call from","Organ call derived from a subject","The line identifies the source subject, the chosen intervals and the durations of the call."],
  ["L2s Organ certified excursion bar","Organ excursion fitted","This identifies the excursion's bar and key, the order of the parts, any rhythmic lengthening and the location of the handover."],
  ["L2s Organ harmony phrases:","Organ harmonic phrases","Each pair gives a phrase's starting bar and its harmonic role."],
  ["L2s Organ opening handoff:","Leadership in the organ opening","The trace names the opening treatment, the next figure and the parts leading or accompanying each stage."],
  ["L2s Organ opening register targets:","Organ opening register shape","These are relative register targets used to shape the opening."],
  ["L2s Organ section lengths:","Organ section lengths and harmony","The first tuple gives the section lengths in bars. The named tuples give harmonic degrees for those sections in order."],
  ["L2s Organ sequence","Organ sequence plan","The name identifies the repeated figure. The unit length, step and roots say how it moves between repeats."],
  ["L2s surface bars","Texture planned for this span","The fields describe the register, rhythmic figures, how those figures are deployed, the accompaniment and the voicing rule."],
  ["L2v chordal bars","Chordal passage realized","The range locates the passage. The count gives the notes it contains and the last field reports suspensions."],
  ["L2w Home part","Voice register centre","Centre and window give the usual pitch and lower and upper bounds for this part as MIDI note numbers."],
  ["L2w Stretto bar","Overlapping subject entries","One voice starts the subject and the next voice begins after the indicated fraction of a whole note. That delay lets the entries overlap."],
  ["L2x bars","Dialogue figure in this strain","The range identifies this section of the exchange. Roots give the harmony and carriers identify the parts playing the figure."],
  ["L2x departure pause (","Pause before the dialogue","The performers break off at the stated point and leave the indicated number of sixteenth notes clear before the exchange."],
  ["L2x phrase exchange [","Call-and-response plan","The trace identifies the form, key, selected plan, number of strains, opening call and planned breaks in the dialogue."],
  ["L3 Cadence bar","Cadence notes realized","The bar identifies the scored cadence. The counts show how many notes were produced in each voice."],
  ["L3 Entry bar","Entry notes realized","The bar identifies the scored subject entry. The counts show how many notes were produced in each voice for the passage."],
  ["L3 Episode bars","Episode notes realized","This gives the scored episode's span and counts the notes produced in each voice."],
  ["L3 Figuration bars","Figuration notes realized","This gives the span of the scored figuration and counts the notes produced in each voice."],
  ["L3 Total:","Total notes realized","This counts the notes in the generated score."],
  ["mean_interval_st:","Average melodic step size","The score reports the average size of melodic intervals in semitones."],
  ["Optional ornament:","Ornament placed","The trace gives the ornament type, the part that plays it and its onset measured in whole notes from the start."],
  ["Optional ornaments:","Ornament setting and total","This records the selected ornament setting and the number the pass placed."],
  ["R1 Register frame [","Register plan overview","For each voice this gives a home, a window around it and an expected high point. The later fields summarize how the register is shaped and what the planner recorded."],
  ["R2 Register bar","Voice register at this bar","Read each voice's tuple as its centre, lower bound and upper bound in MIDI pitches."],
  ["REGISTER (S1, dark)","Register section","This heading introduces the first-stage register report below it."],
  ["Scores:","Evaluation scores","This heading introduces the measurements below it. Each named metric has its own scale."],
  ["smoothness:","Overall melodic smoothness","This measures how smoothly the voices move between successive notes."],
  ["smoothness_v","Melodic smoothness by voice","The number attached to v identifies the measured voice. The value is its individual melodic smoothness score."],
  ["tension_dtw:","Distance from the target tension shape","This compares the scored tension curve with a target using dynamic time warping, which allows corresponding events to occur slightly earlier or later."]
];

const TRACE_FIELDS = [
  [/^Breath report \(report, never gating\): q=(\S+); (\d+) stretches; longest (.+?); past (.+?); planned breaths (\d+), missed (.+)$/,
    ([tempo, stretches, longest, limit, planned, missed]) => "At " + tempo + " quarter notes per minute, the report found " +
      stretches + " uninterrupted stretches. The longest was " + longest + ". Past " + limit +
      ". Planned breaths: " + planned + ". Missed: " + missed + "."],
  [/^Ground statement (\d+): (\S+) (\S+) (\[[^\]]*\]) chords (.+)$/,
    ([repeat, key, role, chords, texture]) => "Repeat " + repeat + " of the ground is in " + key +
      " with function " + role + ". It uses the chord choices " + chords + " in a " + texture + " texture."],
  [/^L1 Variation (\d+): tune (\S+), (.+), ([^,]+)\)$/,
    ([number, part, rhythm, chords]) => "In variation " + number + ", the " + part + " part has the tune. " +
      "The rhythmic treatment is " + rhythm + " and the planned chords are " + chords + "."],
  [/^L2 Cause bar (\d+) (\S+) block=(\d+) (\S+) station=(\S+)$/,
    ([bar, event, block, device, station]) => "At bar " + bar + ", the planned " + event +
      " belongs to development block " + block + ", which uses " + device + " at the " + station + " stage."],
  [/^L2 Entry bar (\d+) (\S+) (\S+) voice=(\d+) cause=(\S+)$/,
    ([bar, key, treatment, voice, cause]) => "At bar " + bar + ", the plan gives voice " + voice +
      " a " + treatment.replaceAll("_", " ") + " entry in " + key + ". The planner labels its cause " + cause + "."],
  [/^L2 Episode bars ([\d-]+) (\S+) -> (\S+) device=(\S+)(?: band (.+))?$/,
    ([bars, from, to, device, bands]) => "The episode in bars " + bars + " moves from " + from +
      " to " + to + " using " + device.replaceAll("_", " ") + (bands ? ". The voice bands are " + bands : "") + "."],
  [/^L2w Home part (\d+): centre (\d+), window \((\d+), (\d+)\) \((.+)\)$/,
    ([part, centre, lower, upper, source]) => "Part " + part + " is centred on MIDI pitch " + centre +
      ", with a window from " + lower + " to " + upper + ". The trace marks this register as " + source + "."],
  [/^Optional ornament: ([^,]+), part (\d+), onset (\S+)$/,
    ([type, part, onset]) => "Part " + part + " plays a " + type + " at " + onset + " whole notes from the start."],
  [/^Optional ornaments: ([^,]+), (\d+) placed$/,
    ([setting, count]) => "With Ornament set to " + setting + ", the ornament pass placed " + count + " ornaments."],
  [/^Devices: (\d+) placed$/, ([total]) => "The composer planned " + total + " device placements."],
  [/^Device: ([^,]+), (entry|episode), parts? ([\d+]+), (bars? [\d-]+)(?:, (.+))?$/,
    ([device, section, parts, location, extra]) => "At " + location + ", the plan puts " +
        device.replaceAll("_", " ") + " in an " + section + " for " +
        (parts.includes("+") ? "parts " : "part ") + parts.split("+").join(" and ") +
        (extra ? " (" + extra + ")" : "") + "."],
  [/^Chromatic hinge before bar (\d+): (.+) -> (.+)$/, ([bar, before, after]) =>
    "Before bar " + bar + ", the harmony turns from " + before + " to " + after + "."],
  [/^Faults: (\d+) error\(s\), (\d+) warning\(s\)/, ([errors, warnings]) =>
    "The score checker counted " + errors + " errors and " + warnings + " warnings."],
  [/^L1 Plan: (\d+) bars \((\d+) body \+ (\d+) close\) \| (\d+) entries \| (\d+) episodes \| (\d+) cadences \| (\S+) \| tempo=(\S+)$/,
    ([bars, body, close, entries, episodes, cadences, metre, tempo]) =>
      "The plan has " + bars + " bars in " + metre + " at " + tempo + " beats per minute. " +
      body + " bars form the body and " + close + " are reserved for the close. The plan calls for " +
      entries + " entries, " + episodes + " episodes and " + cadences + " cadences."],
  [/^L1 Subject: tune (.+), pick-up of (\d+) note\(s\)$/, ([tune, notes]) =>
    tune + " has " + notes + " pickup notes before its first full bar."],
  [/^L1 KeyJourney: (.+)$/, ([route]) => {
    const stops = [...route.matchAll(/([A-G][#b]?m?)@(\d+)/g)];
    return stops.length ? stops.map(([,key, bar]) => key + " starts at bar " + bar).join(". ") + "." : "";
  }],
  [/^L2h Harmony bar (\S+) (\S+) (\S+) (T|PD|D)$/, ([bar, key, chord, role]) =>
    "At bar " + bar + ", the chord is " + chord + " in " + key + " and functions as " +
    {T:"tonic (home)", PD:"predominant (leading toward the dominant)", D:"dominant (leading toward a close)"}[role] + "."],
  [/^L2h Harmony: imitative seam bar (\d+) into (\S+) at bar (\d+): the (\S+) cadence in (\S+)/,
    ([before, destination, arrival, cadence, key]) => "The " + cadence + " cadence in " + key +
      " at bar " + before + " connects the music to " + destination + " at bar " + arrival + "."],
  [/^L2h Harmony: imitative seam bar (\d+) elides a pivot into (\S+) \((.+) at bar (\d+),/,
    ([before, key, chords, after]) => "The episode figure carries the change to " + key +
      " from bar " + before + " to bar " + after + " using " + chords + "."],
  [/^L2w Stretto bar (\d+): the subject sounded in (\w+) and, (\S+) later, in (\w+)$/,
    ([bar, first, delay, second]) => "At bar " + bar + ", " + first + " begins the subject. " +
      second + " enters " + delay + " of a whole note later, overlapping it."],
  [/^L3 Total: (\d+) notes$/, ([notes]) => "The finished score contains " + notes + " notes."],
  [/^L3 (?:Cadence bar|Entry bar|Episode bars|Figuration bars) (\S+) -> (.+)$/, ([bars, counts]) =>
    "At " + (bars.includes("-") ? "bars " : "bar ") + bars + ", Composer wrote " +
      counts.split(" | ").map(count => count.replace(/(\d+) notes (v\d+)/, "$1 notes in $2")).join(" and ") + "."],
];

const TRACE_PREFIXES = [...TRACE_MESSAGES].sort(([a], [b]) => b.length - a.length);

function explainTrace(line) {
  const text = line.trim().replace(/\s+/g, " ");
  const row = TRACE_PREFIXES.find(([prefix]) => text.startsWith(prefix) &&
    (prefix === "smoothness_v" || /[:=([ ]$/.test(prefix) || /^(?:\s|$)/.test(text.slice(prefix.length))));
  if (!row) return null;
  const [prefix, title, explanation] = row;
  for (const [pattern, describe] of TRACE_FIELDS) {
    const match = text.match(pattern);
    if (match) {
      const detail = describe(match.slice(1));
      if (detail) return {code:"trace-message", title, next:detail + " " + explanation};
    }
  }
  const values = text.slice(prefix.length).trim();
  return {code:"trace-message", title, next:explanation + (values ? "\n\nRecorded values: " + values : "")};
}

"use strict";

// Workers also run from the CLI and in older checkouts. Translate their existing
// messages at the Composer boundary, keeping the original output for support.
const COMPOSER_DIAGNOSTICS = [
  [/sets a GIVEN tune|Choose the tune to vary\.|Choose a tune from the MIDI source library/i, "tune-required",
    (match, {action, brief}) => {
      const tune = brief?.tune;
      if (action === "Publish" && tune) return [
        "Publish could not recover the tune selected for this piece.",
        "Select " + tune + " again in Tune, then click Compose and Publish. If the same error returns, copy the diagnostic so the saved brief can be repaired."
      ];
      return ["This piece needs a tune to vary.",
        "Select a melody in Tune, then click Compose" + (action === "Publish" ? " and Publish" : "") +
        ". If your tune is missing from the list, put its MIDI file with a key signature in data\\counterpoint\\imported\\_sources and reopen Composer."];
    }],
  [/runner v\d+ bar (\d+) w\d+: every path breaks/i, "figure-cannot-continue",
    ([, bar]) => ["The composer could not continue the running notes at bar " + bar + ".",
      "Copy the diagnostic if you want this seed fixed. To make a different piece with the same settings, change Seed by one and click Compose."]],
  [/Episode bar (\d+) \(rep \d+\): no rhythm transform yields/i, "subject-cannot-develop",
    ([, bar]) => ["The composer could not fit a second voice against the developed subject at bar " + bar + ".",
      "Choose a different subject on the Subject tab, then click Compose. If Composer chose the subject automatically, change Seed before composing."]],
  [/no free\.bass line solves against the fixed lines/i, "canon-bass-cannot-fit",
    () => ["The composer could not write a bass that fits the other parts of this canon.",
      "Change Seed by one and click Compose for a different canon. To keep this exact seed, copy the diagnostic so the bass-writing failure can be investigated."]],
  [/the grid's slot at bar (\d+) is rooted on pitch class (\d+), not a natural degree/i, "borrowed-chord",
    ([, bar]) => ["The canon writer could not use a borrowed chord at bar " + bar + ".",
      "Try a new Seed and click Compose. If you need this exact canon, copy the diagnostic so the chord handling at that bar can be fixed."]],
  [/64 draws of the inventions walk over/i, "development-plan-rejected",
    () => ["The composer could not lay out the middle of the invention within its musical rules.",
      "Clear Duration if you set a target, change Seed by one, and click Compose. Copy the diagnostic to report the original settings."]],
  [/a carried interior needs one of .* for metre (\d+\/\d+).*templates declare none/i, "missing-cadence-metre",
    ([, metre]) => ["This form has no phrase-ending pattern for " + metre + " time.",
      "Choose a different Time signature offered for this genre and click Compose. If you need " + metre + ", copy the diagnostic so support can add that pattern."]],
  [/the itinerary uses a minor key in 4\/4/i, "minor-itinerary",
    () => ["This version of the form expects a minor key in 4/4.",
      "Set Mode to minor and Time signature to 4/4, then click Compose. If both already match, copy the diagnostic so the planned key changes can be checked."]],
  [/bar (\d+) beat ([\d.]+):\s*(?:\[(?:warning|error)\]\s*)?range \(([^)]+)\) -- (.+?) is outside this voice's range ([^\r\n]+)/i, "instrument-range",
    ([, bar, beat, voice, pitch, range]) =>
      ["The " + voice + " part asks for " + pitch + " at bar " + bar + ", beat " + beat +
       ". Its playable range is " + range + ".",
       "To use this consort, change Seed and click Compose for a new piece. Copy the diagnostic if you want the out-of-range note fixed for this seed."]],
  [/bar (\d+) beat ([\d.]+):\s*(?:\[(?:warning|error)\]\s*)?unwarranted_chromatic \(([^)]+)\)/i, "unresolved-chromatic-note",
    ([, bar, beat, voice]) => ["The checker found an unexpected note in the " + voice +
      " part at bar " + bar + ", beat " + beat + ".",
      "Change Seed and click Compose for another piece. Copy the diagnostic to report the note and its chord if you want this seed fixed."]],
  [/raw note calibration is stale/i, "sampler-calibration-stale",
    (_, {log}) => {
      const trumpet = /trumpet[^\r\n]*raw note calibration is stale/i.test(log);
      return [trumpet ? "The trumpet samples changed after their loudness was measured." :
        "An instrument patch changed after its loudness was measured.",
      "Copy the diagnostic for the maintainer. They need to remeasure the tuned patch named in Technical details and update data\\tuning\\raw_note_loudness.yaml. To continue now, choose a different Consort and click Compose."];
    }],
  [/score's first onset is at quarter|score rests until quarter .*first notes already sound|performance first sounds .*cursor would run ahead/i, "score-video-timing",
    () => ["Publish could not line up the first note in the score video with the audio.",
      "Copy the diagnostic to report the timing mismatch. To hear the piece in Composer, use Play. If you need a video now, change Seed, compose another piece and publish it."]],
  [/Compose a piece first\.|Choose a completed run\./i, "compose-first",
    (_, {action}) => ["Composer needs a finished piece before " + action + ".",
      "Click Compose and wait for it to finish, then click " + action + "."]],
  [/Compose with Humanise enabled|Render requires Humanise/i, "humanise-required",
    (_, {action}) => ["This action needs a performance version of the piece.",
      "Tick Humanise and click Compose" + (action === "Publish" ? ", then click Publish." : ".")]],
  [/already has a publish job/i, "publish-already-started",
    () => ["This piece already has a Publish job.", "Wait for the job to finish and check Messages for its result."]],
  [/Enter a positive duration/i, "duration-format",
    () => ["Composer could not read the duration.", "Enter a time like 2:30 in Duration, or clear the field and click Compose."]],
  [/this form composes in (\d+\/\d+)/i, "unsupported-time-signature",
    ([, metre]) => ["This form uses " + metre + " time.", "Choose " + metre + " in Time signature, then click Compose."]],
  [/Choose an enabled genre|uses an unavailable genre/i, "genre-unavailable",
    () => ["This brief uses a genre the current Composer does not offer.",
      "Reload Composer, then choose a genre from the Genre dropdown. If you loaded an old brief, check the Consort and Time signature after selecting the new genre."]],
  [/seed must be between 1000 and 9999/i, "seed-out-of-bounds",
    () => ["The Seed is outside the allowed range.", "Enter a whole number from 1000 to 9999 in Seed, then click Compose."]],
  [/Choose a custom MIDI again|Choose the custom MIDI again/i, "custom-midi-missing",
    () => ["Composer cannot find the previously selected subject file.",
      "Open Subject, select Custom, and choose the original MIDI file again. Then return to Compose."]],
  [/handoff_marks.*(?:is a mapping|must name marks)|an entry share plans a rest/i, "formation-handoff-invalid",
    () => ["The selected instrument formation has incomplete instructions for passing the music between parts.",
      "Choose a different Consort to continue. If you manage this formation, open the formation YAML named in Technical details. For a blank handoff_marks value, remove the line or set handoff_marks to {}. For invalid marks or shares, follow the allowed values shown in the original message."]],
  [/A cached sample is missing or damaged|samples could not be read|samples are unavailable \(HTTP/i,
    "preview-samples-unavailable",
    () => ["Composer could not load an instrument sample.",
      "Check your connection and click Retry samples in the Brief pane. When it says the samples are ready, click Play. If the same sample still fails, copy the diagnostic."]],
  [/sample archive index changed|failed integrity verification|samples disagree with their calibration/i,
    "sample-integrity-failed",
    () => ["The downloaded samples do not match the version Sérenda expects.",
      "Click Retry samples once. If it reports the same error, choose a different Consort to continue and copy the diagnostic so the sample pack can be checked."]],
  [/REAPER not found at/i, "reaper-missing",
    () => ["Sérenda could not find REAPER at the configured location.",
      "Run setup.cmd from the Sérenda folder to install REAPER. If you already use a portable copy, set executable in reaper.yaml to the full path of reaper.exe, then retry."]],
  [/LilyPond not found/i, "lilypond-missing",
    () => ["Sérenda could not find LilyPond to engrave the score.",
      "Run setup.cmd from the Sérenda folder and retry. If you only want to listen, untick Score and click Compose, then Play."]],
  [/LilyPond compile failed|cannot compile a PDF/i, "engraving-failed",
    () => ["The score could not be turned into a PDF.",
      "Open Technical details for the LilyPond error and copy the diagnostic. To listen while the engraving problem is investigated, untick Score, click Compose, then Play."]],
  [/temperament certificate is stale|has no temperament certificate/i, "instrument-tuning-unverified",
    () => ["Sérenda has no current tuning measurement for this instrument setup.",
      "Copy the diagnostic and use the certification command shown in Technical details if you maintain the instrument setup. For immediate playback, choose a different Consort and click Compose, then Play."]],
  [/performance does not play the score's notes|score video needs the staged/i, "publish-files-mismatch",
    () => ["The score and performance files cannot be used together for this video.",
      "Open the original brief, tick Humanise, click Compose, then publish that fresh run. Copy the diagnostic if a newly composed run fails the same way."]],
  [/is digital silence|effectively silent/i, "render-silent",
    () => ["REAPER produced a file without usable sound.",
      "Choose a different Consort and click Compose, then Play. Copy the diagnostic for the silent instrument so support can check the patch and whether the performance MIDI contains sounding notes."]],
  [/ModuleNotFoundError: No module named ['"]psutil['"]/i, "runtime-psutil-missing",
    () => ["The Python environment Composer is using is missing psutil.",
      "Close the Composer server. In the Sérenda folder, run setup.cmd again so it installs the missing package and opens Composer. Then repeat the action that failed."]],
  [/REAPER did not save an audio device/i, "reaper-device-not-saved",
    () => ["REAPER closed before saving an audio device.",
      "Run setup.cmd again. In REAPER click Yes, choose WaveOut and Microsoft Sound Mapper in Windows Sandbox, click OK, and close REAPER. On a regular PC choose your speakers or headphones."]],
  [/MODAL DIALOG.*(?:was killed|during the render)|(?:was killed|was stopped).*MODAL DIALOG/i, "reaper-render-timeout",
    () => ["REAPER did not finish before the render time limit.",
      "Check the REAPER window for a missing file or plug-in prompt. Open Technical details for the render command and project path. If you cannot see a prompt, copy the diagnostic for support."]],
  [/The REAPER preview audio is unavailable/i, "audio-file-unavailable",
    () => ["Composer could not load the performance audio.", "Click Compose again to create a fresh run, then click Play. If it fails again, copy the diagnostic."]]
];

function progressWithoutTraceback(log) {
  return log.split(/^(?:Traceback \(most recent call last\):|ERROR .*full exception follows)/m, 1)[0];
}

const MUSICAL_REMEDIES = [
  [["range"], "A note is outside its instrument's range.",
    "If you can change instruments, select a Consort whose part can play the pitch shown in Technical details, then click Compose. To keep these instruments, change Seed for a new piece. Use Copy diagnostic if you need this run fixed."],
  [["unwarranted_chromatic"], "An altered note does not fit the chord as written.",
    "Use Copy diagnostic to report the original run, including the chord and note. For a different piece in the same key, change Seed and click Compose."],
  [["chord_not_stated","unrooted_arrival","final_sonority"],
    "The written notes do not clearly state the intended chord.",
    "Listen to the marked arrival with Play if available. If it sounds weak and the warning is in a generated piece you want to keep, use Copy diagnostic. To try a different harmonic plan, change Seed and click Compose."],
  [["cross_relation"],
    "A natural and an altered version of the same note occur close together in different parts.",
    "For example, F natural in the bass followed closely by F sharp in the upper part can sound like an abrupt key change. Click Play and listen through the marked bar. If the change of colour works, keep the run. If it jars, change Seed and click Compose. Use Copy diagnostic to report the original run if you need that version fixed."],
  [["parallel_seconds","unprepared_dissonance","unresolved_struck_second","masked_resolution"],
    "A clash between parts is not prepared or resolved clearly.",
    "If Ornament is set to Moderate or Ornate, try Plain and click Compose with the same Seed. Listen again at the marked place. If it still clashes, change Seed for another piece or use Copy diagnostic to report the original run."],
  [["bar_shape_repeat","monotone_pitch_field","unseated_repeat","dead_repeat","literal_repeat"],
    "The checker found too much repetition in this passage.",
    "Listen through the marked phrase if Play is available. If a subject was pinned and you can change it, clear Subject and click Compose to let Sérenda choose one. Otherwise change Seed and click Compose to try a different piece with the current settings. Use Copy diagnostic if you need the repeated passage fixed in this run."],
  [["part_collision","part_fusion"],
    "Two parts crowd each other in register or rhythm.",
    "Click Play and listen for a part disappearing into the other. If it does, try a different Layout if offered, or a Consort with more distinct instruments if the instrumentation can change. Click Compose again and listen for both parts. If the instruments and Layout need to stay, change Seed and click Compose to try a new piece with the same scoring."],
  [["hand_reach"],
    "The notes assigned to a hand are too far apart.",
    "If the Consort offers another Layout, choose it and click Compose. If the instrument and layout need to stay, change Seed for another piece. Use Copy diagnostic if you need this run made playable."],
  [["part_never_leads","unmarked_handoff"],
    "The lead is uneven or changes hands without a clear handoff.",
    "Click Play and listen to which part leads the phrase. If you intended two audible leads but hear only one, try another Layout if offered and click Compose. If Layout must stay, change Seed and click Compose. Use Copy diagnostic if you need to keep the original run."],
  [["ground_mismatch"],
    "The recurring bass no longer matches its ground at this point.",
    "Use Copy diagnostic to report the mismatch in this run. If you can use a different variation, change Seed and click Compose. Keep the same tune selection if the piece is based on a chosen tune."],
  [["source_copy","span_boundary"],
    "This passage breaks a structural rule.",
    "Open Technical details for the passage and rule, then use Copy diagnostic if you need this exact run. To generate a fresh passage, clear a pinned Subject if one is set and can change, then change Seed and click Compose."]
];

function namedMidi(pitch) {
  const [, name, accidental, octave] = pitch.match(/^([A-G])([#b♯♭]?)(-?\d+)$/) || [];
  if (!name) return undefined;
  const natural = {C:0,D:2,E:4,F:5,G:7,A:9,B:11};
  const shift = {"":0,"#":1,"b":-1,"♯":1,"♭":-1};
  return 12 * (Number(octave) + 1) + natural[name] + shift[accidental];
}

function heldSecondEvidence(notes, pitches, bar, beat) {
  if (!notes?.length || !pitches) return "";
  const wanted = pitches.slice(1).map(namedMidi);
  const struck = notes.filter(note => note.bar === Number(bar) && note.beat === Number(beat) && wanted.includes(note.midi));
  if (struck.length !== 1) return "";
  const moving = struck[0], heldMidi = wanted.find(midi => midi !== moving.midi);
  const held = notes.filter(note => note.midi === heldMidi && note.track !== moving.track &&
    note.offset < moving.offset && note.offset + note.duration >= moving.offset + moving.duration);
  if (held.length !== 1) return "";
  return " In the current score, " + pitches.find(pitch => namedMidi(pitch) === moving.midi) +
    " is the note that enters against the held " + pitches.find(pitch => namedMidi(pitch) === heldMidi) +
    ". Start by checking the note immediately after that entrance.";
}

const PARALLEL_WORKAROUND = " If this is the current piece, click Play and listen for the voices blending together. A warning alone does not block Play or Publish. If it sounds fine, keep the run. If it bothers you, change Seed and click Compose for a different piece. To request a fix for this exact run, use Copy diagnostic.";

const PERFECT_INTERVAL_CASES = [
  ["beat_octaves", "Octaves or unisons on consecutive beats", "Both parts sound an octave or unison on two successive beats, and at least one part changes pitch. Notes between the beats can disguise the pattern. The parts can move together, move apart, or have one part stay on its note."],
  ["metric_parallels", "Repeated perfect intervals on the beat grid", "The checker compares successive beats or subdivisions. Both parts change pitch class, forming another fifth, octave, or unison in similar motion, or another octave in contrary motion."],
  ["parallel_perfect", "Repeated fifths or octaves", "Both parts move in the same direction between sounding pairs and form another fifth, octave, or unison."],
];

function parallelRepair(detail, where) {
  const pair = detail.match(/([A-G][#b♯♭]?-?\d+)\s*[/,]\s*([A-G][#b♯♭]?-?\d+)\s*(?:->|→)\s*([A-G][#b♯♭]?-?\d+)\s*[/,]\s*([A-G][#b♯♭]?-?\d+)/);
  if (!pair) return "At " + where + ", find the two parts named in Technical details. Compare what the two parts play at that spot and just before it." + PARALLEL_WORKAROUND;
  const [, firstA, firstB, nextA, nextB] = pair;
  return "The two parts move from " + firstA + " with " + firstB + " to " + nextA + " with " + nextB +
    " at " + where + ". Repeated perfect intervals can make the two lines sound like one." + PARALLEL_WORKAROUND;
}

function musicalDiagnostic(log, action, notes) {
  const fault = log.match(/bar (\d+)(?: beat ([\d.]+))?:\s*(?:\[(warning|error)\]\s*)?([a-z][a-z_]+)\s*(?:\(([^)]+)\))?\s*--\s*([^\r\n]+)/i);
  if (!fault) return null;
  const [, bar, beat, severity, kind, voice, detail] = fault;
  const where = "bar " + bar + (beat ? ", beat " + beat : "");
  const pitches = detail.match(/([A-G][#b♯♭]?-?\d+) against ([A-G][#b♯♭]?-?\d+)/);
  const pair = pitches ? " (" + pitches[1] + " against " + pitches[2] + ")" : "";
  const warning = severity === "warning" || /^.*(?:WARNING checker\.|\[warning\])/im.test(fault.input);
  const listen = "Open Piano roll, find " + where + " in the score, and listen through it. ";
  const newPiece = " To try a different version in Sérenda, change Seed and click Compose. Use Copy diagnostic if you need this exact run fixed.";
  if (/^exposed_second(?:_over_sustain)?$/.test(kind)) {
    const held = /held 2nd|over a sustain/i.test(detail);
    const evidence = held ? heldSecondEvidence(notes, pitches, bar, beat) : "";
    return {action, code:"exposed-second",
      title:"Two notes clash at " + where + pair + ".",
      next:listen + (held
        ? "One part starts a note while the other holds. The moving part would normally settle on a nearby note without a gap, but here it does not."
        : "One part leaps both into and away from the clash, so the ear never hears it settle.") +
        evidence + (warning ? " If the second sounds intentional to you, you can keep it." : "") +
        " If Ornament is Moderate or Ornate, try Plain and click Compose with the same Seed first." + newPiece};
  }
  const perfect = PERFECT_INTERVAL_CASES.find(([code]) => code === kind);
  if (perfect) return {action, code:"musical-" + kind, title:perfect[1] + " at " + where + ".",
    next:perfect[2] + " " + parallelRepair(detail, where)};
  if (kind === "voice_crossing" || kind === "crossing") return {action, code:"crossing-parts",
    title:"The upper and lower parts change register order at " + where + ".",
    next:listen + " If the crossing obscures the parts, select a different Layout or Consort if your scoring allows it, then click Compose." + newPiece};
  if (kind === "voice_unison") return {action, code:"parts-merge",
    title:"Two parts sound the same note at " + where + ".",
    next:listen + " If the parts should stay distinct there, try a different Layout if offered. With a fixed Layout, change Seed and click Compose." + newPiece};
  for (const [kinds, title, next] of MUSICAL_REMEDIES) {
    if (kinds.includes(kind)) return {action, code:"musical-" + kind, title:title + " See " + where + ".",
      next};
  }
  if (warning || severity === "error") return {action, code:"musical-warning",
    title:"The checker flagged a possible musical problem at " + where + (voice ? " in the " + voice + " part." : "."),
    next:listen + (warning ? "If it sounds right, you can keep it. " : "This error blocks Play and Publish. ") +
      "To report the exact spot, use Copy diagnostic. To try a different version, change Seed and click Compose."};
  return null;
}

function problemAction(log) {
  if (/publish_folder\.py|Publish exited|score video|video starts at/i.test(log)) return "publish";
  if (/audition\.log|preview audio|REAPER could not prepare the preview/i.test(log)) return "audition";
  if (/seed \d+ raised during compose|ERROR checker|every path breaks|no rhythm transform yields|bar \d+(?: beat [\d.]+)?:\s*\[(?:warning|error)\]/i.test(log)) return "compose";
  if (/setup\.cmd|REAPER did not save an audio device/i.test(log)) return "setup";
  return "";
}

function composerDiagnostic(kind, error, progress, brief, stage, pasted = false) {
  const action = {compose:"Compose", audition:"Play", publish:"Publish", setup:"Windows setup"}[kind] || "This action";
  const log = [progress.log, error?.message].filter(Boolean).join("\n");
  const specific = log.split(/\r?\n/).filter(line =>
    /(?:^|\s)(?:[A-Z]\w*Error:|ERROR checker\.)/.test(line)).join("\n");
  for (const [pattern, code, describe] of COMPOSER_DIAGNOSTICS) {
    const match = (specific || log).match(pattern) || error?.message?.match(pattern);
    if (match) {
      const [title, next] = describe(match, {action, brief, log});
      return {action, code, title, next};
    }
  }
  const musical = (pasted || progress.checkerFailed) && musicalDiagnostic(log, action, progress.notes);
  if (musical) return musical;
  if (pasted) return {action, code:"unclassified",
    title:"The pasted message does not identify the cause.",
    next:"Open Messages. If you see Technical details, expand it. Copy from the first ERROR or Traceback through the last line. Come back here, replace the pasted text, choose the action you were running, and click Find a solution. If this is already the full log, use Copy diagnostic to report it."};
  if (progress.checkerFailed) return {action, code:"score-check-failed",
    title:"The score checker found a problem. Play and Publish are unavailable for this piece.",
    next:"Open Technical details for the first line marked ERROR. Copy the diagnostic to report it, or change Seed and click Compose to make another piece."};
  return {action, code:"unclassified",
    title:action + " stopped" + (stage ? " while " + stage.toLowerCase() : "") + ".",
    next:"Click Copy diagnostic and include it when reporting the problem. Technical details shows the original message."};
}

const SEARCH_CASES = [
  ["tune-required","Partite needs a tune","melody missing tune dropdown scarborough file","Choose the tune to vary.","compose"],
  ["sampler-calibration-stale","Instrument loudness calibration is out of date","trumpet patch samples changed silent quiet loudness","raw note calibration is stale","audition"],
  ["score-video-timing","Score video and audio are out of sync","opening silent pickup rest publish cursor delay","the score rests until quarter 1, but its first notes already sound","publish"],
  ["preview-samples-unavailable","Instrument samples will not load","download damaged samples error connection retry","A cached sample is missing or damaged","audition"],
  ["reaper-missing","REAPER is missing","install locate executable audio windows setup","REAPER not found at configured path","audition"],
  ["reaper-device-not-saved","REAPER audio device setup","speakers audio device WaveOut Windows sandbox sound mapper","REAPER did not save an audio device","setup"],
  ["lilypond-missing","LilyPond is missing","engrave score export pdf install executable","LilyPond not found","compose"],
  ["render-silent","REAPER output is silent","play no sound blank audio FLAC","render is digital silence","audition"],
  ["figure-cannot-continue","The running notes cannot continue","runner every path breaks restatement shift figure","runner v0 bar 7 w0: every path breaks","compose"],
  ["subject-cannot-develop","The subject cannot support a second part","episode rhythm transform subject counterpoint duetto","Episode bar 24 (rep 0): no rhythm transform yields","compose"],
  ["canon-bass-cannot-fit","The canon bass does not fit","no free bass line solves fixed lines","no free.bass line solves against the fixed lines","compose"],
  ["borrowed-chord","The canon writer cannot use a borrowed chord","pitch class natural degree grid slot harmony","the grid's slot at bar 6 is rooted on pitch class 6, not a natural degree","compose"],
  ["development-plan-rejected","The invention's middle section cannot be planned","64 draws inventions walk duration development key areas","64 draws of the inventions walk over","compose"],
  ["missing-cadence-metre","No phrase ending for this time signature","cadence carried interior templates metre time signature","a carried interior needs one of the templates for metre 6/8, and the templates declare none","compose"],
  ["minor-itinerary","This form expects a minor key in 4/4","itinerary mode major metre chromatic fantasia","the itinerary uses a minor key in 4/4","compose"],
  ["compose-first","A finished composition is required","choose completed run compose first play publish","Compose a piece first.","audition"],
  ["humanise-required","Humanise must be on","render publish performance checkbox humanize mechanical","Compose with Humanise enabled","publish"],
  ["publish-already-started","Publishing already started","publish twice duplicate job already has","already has a publish job","publish"],
  ["duration-format","Composer could not read the duration","time length minutes seconds format","Enter a positive duration","compose"],
  ["unsupported-time-signature","The chosen time signature is unsupported","form composes metre meter time signature unsupported","this form composes in 4/4","compose"],
  ["genre-unavailable","The genre is unavailable","retired brief form missing old dropdown","Choose an enabled genre","compose"],
  ["seed-out-of-bounds","The seed is out of range","invalid seed minimum maximum number","seed must be between 1000 and 9999","compose"],
  ["custom-midi-missing","The custom subject MIDI is missing","upload file custom subject MIDI browse","Choose the custom MIDI again","compose"],
  ["formation-handoff-invalid","The instrument formation has invalid handoffs","handoff_marks mapping entry yield echo share YAML","handoff_marks is a mapping","compose"],
  ["sample-integrity-failed","The sample download does not match","asset hash archive index VPO VCSL integrity","sample archive index changed","audition"],
  ["engraving-failed","The PDF could not be engraved","LilyPond compile failed cannot create PDF","LilyPond compile failed","publish"],
  ["instrument-tuning-unverified","The instrument needs a fresh tuning measurement","temperament certificate stale calibration probe","temperament certificate is stale","audition"],
  ["publish-files-mismatch","The score and performance files disagree","MIDI staged notes score video mismatch","performance does not play the score's notes","publish"],
  ["runtime-psutil-missing","Python cannot find psutil","module missing import installation setup","ModuleNotFoundError: No module named 'psutil'","setup"],
  ["reaper-render-timeout","REAPER did not finish rendering","render stuck hidden dialog hung waiting timeout","was stopped after a MODAL DIALOG during the render","audition"],
  ["audio-file-unavailable","The performance audio could not be loaded","preview audio unavailable audition FLAC","The REAPER preview audio is unavailable","audition"],
  ["exposed-second","Two notes clash over a held note","dissonance minor second major second step resolve leap",null,"compose"],
  ["crossing-parts","The parts cross","crossing upper voice below bass registers",null,"compose"],
  ["parts-merge","Two parts sound the same note","unison same pitch voices merge",null,"compose"],
];

function searchDiagnostics(query, panel) {
  const words = value => new Set((value.toLowerCase().match(/[a-z0-9]+/g) || [])
    .map(word => word.length > 4 ? word.replace(/(?:ing|s)$/, "") : word));
  const ignore = words("a an the to of on for at my it is are was how why what can i do composer");
  const queryWords = [...words(query)].filter(word => !ignore.has(word));
  const normalize = value => (value.toLowerCase().match(/[a-z0-9]+/g) || []).join(" ");
  const exact = normalize(query);
  if (!exact) return false;
  const entries = [
    ...PERFECT_INTERVAL_CASES.map(([key,title,meaning]) => ({code:"musical-" + key, title, keys:key, aliases:[key],
      next:meaning + PARALLEL_WORKAROUND + " Paste the full warning to see the reported notes and location."})),
    ...SEARCH_CASES.map(([code,title,keys,sample,kind]) => ({code,title,keys,sample,kind})),
    ...MUSICAL_REMEDIES.map(([kinds,title,next]) => ({code:"musical-" + kinds[0],title,keys:kinds.join(" "),next,aliases:kinds})),
    ...TRACE_MESSAGES.map(([prefix,title,next]) => ({code:"trace-message",title,keys:prefix,next,aliases:[prefix]})),
  ];
  entries.push(...(typeof COMPOSER_GUIDE === "undefined" ? [] : COMPOSER_GUIDE).map(
    ([title, key, next, guide, body]) => ({code:"music-guide", title, keys:key, next, guide, body, aliases:[title,key]})));
  const aliases = {
    "exposed-second":["exposed_second","exposed_second_over_sustain"],
    "crossing-parts":["voice_crossing"],
    "parts-merge":["voice_unison"],
  };
  const exactEntry = entries.find(entry => [entry.code, entry.title, ...(entry.aliases || aliases[entry.code] || [])]
    .some(alias => normalize(alias) === exact));
  if (exactEntry) {
    showSearchCase(panel, exactEntry, query);
    return true;
  }
  const matches = entries.map(entry => {
    const index = words(entry.title + " " + entry.keys);
    const body = words(entry.body || "");
    const named = queryWords.filter(word => index.has(word)).length;
    const covered = named + queryWords.filter(word => !index.has(word) && body.has(word)).length;
    return {entry, covered, named};
  }).filter(({covered, named}) => covered >= Math.min(2, queryWords.length) &&
    (queryWords.length > 0 && (named > 0 || covered === queryWords.length)))
    .sort((a,b) => b.covered - a.covered || b.named - a.named).slice(0, 4);
  if (!matches.length) return false;
  if (matches.length === 1) {
    showSearchCase(panel, matches[0].entry, query);
    return true;
  }
  const list = document.createElement("ul"), heading = document.createElement("p");
  heading.textContent = "Related problems. Choose the one that fits.";
  for (const {entry} of matches) {
    const item = document.createElement("li"), button = document.createElement("button");
    button.type = "button";
    button.textContent = entry.title;
    button.onclick = () => {
      showSearchCase(panel, entry, query);
      panel.append(heading, list);
    };
    item.append(button);
    list.append(item);
  }
  panel.replaceChildren(heading,list);
  return true;
}

function showSearchCase(panel, entry, query) {
  const result = entry.sample ? composerDiagnostic(entry.kind, null, {log:entry.sample}) :
    {...entry, next:entry.next || generalMusicalAdvice(entry.code)};
  const sampleContext = new Set(["figure-cannot-continue","subject-cannot-develop","borrowed-chord",
    "missing-cadence-metre","unsupported-time-signature"]);
  const example = sampleContext.has(entry.code);
  renderDiagnostic(panel, example ? {...result, title:entry.title, next:"Example from this type of warning. " +
    result.title + " " + result.next + " Paste the full message for the values from your run."} : result, "", query);
}

function generalMusicalAdvice(code) {
  return {
    "exposed-second":"Listen for a note entering against a held note and then jumping away or stopping. If Ornament is Moderate or Ornate, try Plain and click Compose with the same Seed. Paste the full warning to see the exact bar and notes.",
    "crossing-parts":"If you hear the two parts lose their identity, choose a different Layout or Consort if the scoring allows it, then click Compose.",
    "parts-merge":"If the parts should stay distinct there, try another Layout if offered. With a fixed Layout, change Seed and click Compose.",
  }[code];
}

function showDiagnostic(kind, error, progress, {runId = run, brief = diagnosticBrief} = {}) {
  const stage = JOB_STAGES[progress.render?.stage || activeJobs.get(kind)?.stage];
  const entry = composerDiagnostic(kind, error, progress, brief, stage);
  const context = [entry.action, stage, runId && "Run " + runId,
    brief?.seed && "Seed " + brief.seed].filter(Boolean).join(" · ");
  const raw = [progress.log, error?.message, error?.traceback || error?.stack,
    Number.isInteger(progress.status) && "Worker exit status " + progress.status].filter(Boolean).join("\n");
  renderDiagnostic($("messages-panel"), entry, context, raw, brief);
  activate("messages");
  return entry.title;
}

const DIAGNOSTIC_CONTROLS = {
  "tune-required":["tune","Go to Tune"],
  "exposed-second":["piano-tab","Open Piano roll"],
  "crossing-parts":["piano-tab","Open Piano roll"],
  "parts-merge":["piano-tab","Open Piano roll"],
  "musical-warning":["piano-tab","Open Piano roll"],
  "genre-unavailable":["genre","Go to Genre"],
  "seed-out-of-bounds":["seed","Go to Seed"],
  "custom-midi-missing":["subject-tab","Open Subject"],
  "preview-samples-unavailable":["retry-packs","Go to Retry samples"],
  "instrument-tuning-unverified":["consort","Go to Consort"],
  "figure-cannot-continue":["seed","Go to Seed"],
  "subject-cannot-develop":["subject-tab","Open Subject"],
  "canon-bass-cannot-fit":["seed","Go to Seed"],
  "borrowed-chord":["seed","Go to Seed"],
  "instrument-range":["seed","Go to Seed"],
  "unresolved-chromatic-note":["seed","Go to Seed"],
  "development-plan-rejected":["duration","Go to Duration"],
  "missing-cadence-metre":["metre","Go to Time signature"],
  "minor-itinerary":["mode","Go to Mode"],
  "unsupported-time-signature":["metre","Go to Time signature"],
  "sampler-calibration-stale":["consort","Go to Consort"],
  "duration-format":["duration","Go to Duration"],
  "humanise-required":["humanise","Go to Humanise"]
};

function renderDiagnostic(panel, entry, context, raw, brief) {
  const card = document.createElement("section");
  card.className = "diagnostic-card";
  const title = document.createElement("strong"), next = document.createElement("p");
  const label = document.createElement("p"), copy = document.createElement("button");
  const details = document.createElement("details"), summary = document.createElement("summary");
  const technical = document.createElement("pre"), feedback = document.createElement("span");
  title.textContent = entry.title;
  next.textContent = entry.next;
  label.className = "diagnostic-context";
  label.textContent = context;
  copy.textContent = "Copy diagnostic";
  summary.textContent = "Technical details";
  technical.textContent = [entry.code, context, raw].filter(Boolean).join("\n\n");
  const savedBrief = brief && {...brief};
  // A custom MIDI upload may be large and is already saved in the run folder.
  if (savedBrief) for (const key of Object.keys(savedBrief)) {
    if (typeof savedBrief[key] === "string" && savedBrief[key].length > 1024) delete savedBrief[key];
  }
  const report = [entry.title, entry.next, technical.textContent,
    savedBrief && "Compose settings\n" + JSON.stringify(savedBrief, null, 2)].filter(Boolean).join("\n\n");
  copy.onclick = async () => {
    try {
      await navigator.clipboard.writeText(report);
      feedback.textContent = " Copied.";
    } catch {
      details.open = true;
      technical.textContent = report;
      feedback.textContent = " Select and copy the text in Technical details.";
    }
  };
  details.append(summary, technical);
  label.hidden = !context;
  feedback.setAttribute("role", "status");
  card.append(title, next, label);
  if (entry.guide) {
    const link = document.createElement("a");
    link.href = entry.guide;
    link.target = "_blank";
    link.rel = "noopener";
    link.textContent = "Read in Music for Dummies";
    card.append(link);
  }
  const shortcut = DIAGNOSTIC_CONTROLS[entry.code] ||
    (entry.code.startsWith("musical-") ? ["piano-tab","Open Piano roll"] : null);
  if (shortcut) {
    const [id, text] = shortcut;
    const control = $(id);
    if (control && control.getClientRects().length) {
      const go = document.createElement("button");
      go.type = "button";
      go.className = "diagnostic-shortcut";
      go.textContent = text;
      go.onclick = () => {
        if (id.endsWith("-tab")) activate(id.slice(0, -4));
        control.focus();
      };
      card.append(go);
    }
  }
  card.append(copy, feedback, details);
  panel.replaceChildren(card);
}
