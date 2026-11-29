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
  [/bar (\d+) beat ([\d.]+): range \(([^)]+)\) -- (.+?) is outside this voice's range ([^\r\n]+)/i, "instrument-range",
    ([, bar, beat, voice, pitch, range]) =>
      ["The " + voice + " part asks for " + pitch + " at bar " + bar + ", beat " + beat +
       ". Its playable range is " + range + ".",
       "To use this consort, change Seed and click Compose for a new piece. Copy the diagnostic if you want the out-of-range note fixed for this seed."]],
  [/bar (\d+) beat ([\d.]+): unwarranted_chromatic \(([^)]+)\)/i, "unresolved-chromatic-note",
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

function problemAction(log) {
  if (/publish_folder\.py|Publish exited|score video|video starts at/i.test(log)) return "publish";
  if (/audition\.log|preview audio|REAPER could not prepare the preview/i.test(log)) return "audition";
  if (/seed \d+ raised during compose|ERROR checker|every path breaks|no rhythm transform yields/i.test(log)) return "compose";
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
  const shortcut = DIAGNOSTIC_CONTROLS[entry.code];
  if (shortcut) {
    const [id, text] = shortcut;
    const control = $(id);
    if (control && control.getClientRects().length) {
      const go = document.createElement("button");
      go.type = "button";
      go.className = "diagnostic-shortcut";
      go.textContent = text;
      go.onclick = () => {
        if (id === "subject-tab") activate("subject");
        control.focus();
      };
      card.append(go);
    }
  }
  card.append(copy, feedback, details);
  panel.replaceChildren(card);
}
