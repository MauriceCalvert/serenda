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
