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
    "Read the pitch and playable range in Technical details. In a score editor, move the note into that range if the new pitch still fits the chord and its neighbours. Otherwise choose a nearby chord tone or report the generated passage."],
  [["unwarranted_chromatic"], "An altered note does not fit the chord as written.",
    "Check the chord and next note named in Technical details. If the alteration is unintended, use the corresponding scale note. If it is a passing note or neighbour, make its stepwise resolution clear."],
  [["chord_not_stated","unrooted_arrival","final_sonority"],
    "The written notes do not clearly state the intended chord.",
    "Read the expected chord in Technical details. In a score editor, check the bass first. At a structural arrival, give the bass the intended root if the cadence calls for it, then check that the upper part supplies the missing chord tone."],
  [["cross_relation"],
    "Two parts use different versions of the same note close together.",
    "For example, if the bass plays F natural just before the upper part plays F sharp, listen through that handover. If the music has moved to D major, try keeping F sharp in the upper part and replacing the earlier bass F with a note of its own chord. If the change of colour is intentional, keep it. A pasted warning identifies the actual notes and location."],
  [["parallel_seconds","unprepared_dissonance","unresolved_struck_second","masked_resolution"],
    "A clash between parts is not prepared or resolved clearly.",
    "Check the notes immediately before and after the marked clash in both parts. Have the moving part enter or leave by step where the harmony allows, and keep the resolution audible. If the other part masks that note, stagger its entry or choose another chord tone."],
  [["bar_shape_repeat","monotone_pitch_field","unseated_repeat","dead_repeat","literal_repeat"],
    "The checker found too much repetition in this passage.",
    "Compare the bars around the marked beat. Keep the recognizable motif, then vary one thing in the later repeat, such as its final interval, rhythm, or register. Check that the new ending still leads into the next bar."],
  [["part_collision","part_fusion"],
    "Two parts crowd each other in register or rhythm.",
    "Listen to each part alone, then together. If they blend into one line, separate their registers with a nearby chord tone or stagger one entry. For a keyboard piece, check that each hand can still play its part."],
  [["hand_reach"],
    "The notes assigned to a hand are too far apart.",
    "Check the notes named in Technical details. In a score editor, move an outer chord tone inward, or reassign it to the other hand if that hand is free. Recheck the full chord and nearby notes."],
  [["part_never_leads","unmarked_handoff"],
    "The lead is uneven or changes hands without a clear handoff.",
    "Listen through the marked phrase. If a part should take over, give it a recognizable entry and let the outgoing part finish its phrase or drop back. Check nearby entrances so the exchange is audible."],
  [["ground_mismatch"],
    "The recurring bass no longer matches its ground at this point.",
    "Compare the marked bar with the first full statement of the ground. Restore the bass pitch and timing shown by that statement, or report the mismatch if Composer generated it."],
  [["source_copy","span_boundary"],
    "This passage breaks a structural rule.",
    "Open Technical details for the named passage and rule. Report the run if you need this exact piece. To generate a fresh passage, clear a pinned Subject if one is set, then change Seed and click Compose."]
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

const PARALLEL_WORKAROUND = " In Composer, a warning alone does not block Play or Publish. Listen first. If you want a different generated piece, change Seed and click Compose. To keep this piece and change a note, open its MusicXML in a score editor.";

function parallelRepair(detail, where) {
  const pair = detail.match(/([A-G][#b♯♭]?-?\d+)\s*[/,]\s*([A-G][#b♯♭]?-?\d+)\s*(?:->|→)\s*([A-G][#b♯♭]?-?\d+)\s*[/,]\s*([A-G][#b♯♭]?-?\d+)/);
  if (!pair) return "At " + where + ", find the two parts named in Technical details. Compare their notes at that spot and just before it. Try changing just one of the later notes to another note of the chord, then listen through both parts." + PARALLEL_WORKAROUND;
  const [, firstA, firstB, nextA, nextB] = pair;
  const arrival = [nextA, nextB].sort((a,b) => namedMidi(a) - namedMidi(b));
  return "The two parts move from " + firstA + " with " + firstB + " to " + nextA + " with " + nextB +
    " at " + where + ". If it sounds like the parts are locked together, keep the lower note " + arrival[0] +
    " and try a different chord tone in place of the upper " + arrival[1] +
    ". Play the note before and after the edit to check that the upper melody still makes sense." + PARALLEL_WORKAROUND;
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
  const newPiece = " In Composer, change Seed and click Compose to generate a different version, or use Copy diagnostic to report this exact spot.";
  if (/^exposed_second(?:_over_sustain)?$/.test(kind)) {
    const held = /held 2nd|over a sustain/i.test(detail);
    const evidence = held ? heldSecondEvidence(notes, pitches, bar, beat) : "";
    return {action, code:"exposed-second",
      title:"Two notes clash at " + where + pair + ".",
      next:listen + (held
        ? "In a score editor, find the part that strikes while the other part holds. Give the moving part an immediate step up or down to a note that fits the harmony, with no rest in between."
        : "In a score editor, find the part that leaps both into and out of the clash. Change it so it approaches and leaves by step, or replace the clashing note with one that fits the harmony.") +
        evidence + (warning ? " If the second sounds intentional to you, you can keep it." : "") + newPiece};
  }
  if (/^(?:parallel_perfect|metric_parallels|beat_octaves)$/.test(kind)) return {action, code:"repeated-perfect-interval",
    title:"Two parts repeat a fifth, octave, or unison around " + where + ".",
    next:parallelRepair(detail, where)};
  if (kind === "voice_crossing" || kind === "crossing") return {action, code:"crossing-parts",
    title:"The upper and lower parts change register order at " + where + ".",
    next:listen + " If the crossing obscures the parts, move one note to a nearby chord tone that keeps the upper part above the lower part and stays within the instrument's range." + newPiece};
  if (kind === "voice_unison") return {action, code:"parts-merge",
    title:"Two parts sound the same note at " + where + ".",
    next:listen + " If the parts should remain distinct there, move one to a nearby chord tone and check that it still connects smoothly to the adjacent notes." + newPiece};
  for (const [kinds, title, edit] of MUSICAL_REMEDIES) {
    if (kinds.includes(kind)) return {action, code:"musical-" + kind, title:title + " See " + where + ".",
      next:listen + edit + newPiece};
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
  ["repeated-perfect-interval","Repeated fifths or octaves","parallel consecutive perfect fifth octave unison",null,"compose"],
  ["crossing-parts","The parts cross","crossing upper voice below bass registers",null,"compose"],
  ["parts-merge","Two parts sound the same note","unison same pitch voices merge",null,"compose"],
];

function searchDiagnostics(query, panel) {
  const words = value => new Set((value.toLowerCase().match(/[a-z0-9]+/g) || [])
    .map(word => word.length > 4 ? word.replace(/(?:ing|s)$/, "") : word));
  const ignore = words("a an the to of on for at my it is are was how why what can i do composer");
  const queryWords = [...words(query)].filter(word => !ignore.has(word));
  const normalize = value => value.toLowerCase().trim().replace(/[_\s-]+/g, " ");
  const exact = normalize(query);
  if (exact === "parallel perfect") {
    const code = "repeated-perfect-interval";
    renderDiagnostic(panel, {code, title:"Repeated fifths or octaves", next:generalMusicalAdvice(code) +
      " Paste the full warning to see guidance for the reported bar and beat."}, "", query);
    return true;
  }
  const entries = [
    ...SEARCH_CASES.map(([code,title,keys,sample,kind]) => ({code,title,keys,sample,kind})),
    ...MUSICAL_REMEDIES.map(([kinds,title,next]) => ({code:"musical-" + kinds[0],title,keys:kinds.join(" "),next,aliases:kinds})),
  ];
  const aliases = {
    "exposed-second":["exposed_second","exposed_second_over_sustain"],
    "repeated-perfect-interval":["parallel_perfect","metric_parallels","beat_octaves"],
    "crossing-parts":["voice_crossing"],
    "parts-merge":["voice_unison"],
  };
  const exactEntry = entries.find(entry => [entry.code, ...entry.aliases || aliases[entry.code] || []]
    .some(alias => normalize(alias) === exact));
  if (exactEntry) {
    showSearchCase(panel, exactEntry, query);
    return true;
  }
  const matches = entries.map(entry => {
    const index = words(entry.title + " " + entry.keys);
    return {entry, score:queryWords.filter(word => index.has(word)).length};
  }).filter(({score}) => score > 0 && score >= Math.ceil(queryWords.length / 3))
    .sort((a,b) => b.score - a.score).slice(0, 4);
  if (!matches.length) return false;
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
    "exposed-second":"Find the note that begins while the other part still holds. Give the moving part an immediate step to a note that fits the harmony. Paste the checker warning to get the exact bar and notes.",
    "repeated-perfect-interval":"Imagine the bass plays C, then D, while the upper part plays G, then A. Both notes move up together and stay a fifth apart, so the two melodies can sound like one. If the second chord is D minor, keep the bass D and try F in place of A. D and F form a third, which breaks the parallel. Listen through the next note to check that the edit still fits." + PARALLEL_WORKAROUND,
    "crossing-parts":"If the crossing makes the parts hard to hear separately, move one note to a nearby chord tone that restores their order and stays in range.",
    "parts-merge":"If the parts should stay distinct, move one to a nearby chord tone and check how it connects to the notes on either side.",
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
  "repeated-perfect-interval":["piano-tab","Open Piano roll"],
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
