"use strict";
const $ = id => document.getElementById(id);
$("problem-form").addEventListener("submit", event => {
  event.preventDefault();
  const panel = $("problem-result");
  const log = $("problem-text").value.trim();
  if (!log) {
    panel.textContent = "Enter a term or paste a message first.";
    $("problem-text").focus();
    return;
  }
  panel.textContent = "Searching...";
  try {
    const kind = $("problem-action").value || problemAction(log);
    const notes = $("problem-current-score").checked ? state.notes : [];
    const entry = composerDiagnostic(kind, null, {log, notes}, undefined, undefined, true);
    if (entry.code !== "unclassified") {
      renderDiagnostic(panel, entry, kind && "Action: " + entry.action, log);
      return;
    }
    const trace = log.includes("\n") ? null : explainTrace(log);
    if (trace) {
      renderDiagnostic(panel, trace, "Composition trace", log);
      return;
    }
    if (searchDiagnostics(log, panel)) return;
    renderDiagnostic(panel, {...entry, title:"No matching message or guide entry."}, "", log);
  } catch (error) {
    console.error("Composer Problems search failed", error);
    panel.textContent = "Search could not finish. Reload Composer and try again. If it still fails, close Composer and reopen it with launch_composer.cmd.";
  }
});
const controls = {};
const settingsKey = "serenda.composer.settings";
const widthKey = "serenda.composer.width";
const helpPreference = "serenda.composer.hideHelpOnStartup";
const minimumSeed = 1000, maximumSeed = 9999;
let subjectDraft = false, subjectEditVersion = 0;
let run, previewVersion = 0, checkingMetre = false, busy = false, ready = false, defaults, options;
const tabs = {messages:"Messages",subject:"Subject",piano:"Piano roll",score:"Score",musicxml:"MusicXML",brief:"Brief",note:"Note",trace:"Trace",help:"Help",problems:"Problems"};

const helpHoverDelayMs = 900;

function help(element, description) {
  element.tabIndex = element.tabIndex < 0 ? 0 : element.tabIndex;
  element.setAttribute("aria-describedby","tooltip");
  const tooltip = $("tooltip");
  let hoverTimer;
  function show() {
    clearTimeout(hoverTimer);
    tooltip.textContent = description;
    tooltip.hidden = false;
    const r = element.getBoundingClientRect();
    tooltip.style.left = Math.max(4, Math.min(r.left, innerWidth - tooltip.offsetWidth - 8)) + "px";
    tooltip.style.top = Math.max(4, Math.min(r.bottom + 5, innerHeight - tooltip.offsetHeight - 8)) + "px";
  }
  function hide() {
    clearTimeout(hoverTimer);
    tooltip.hidden = true;
  }
  element.addEventListener("mouseenter", () => { hoverTimer = setTimeout(show, helpHoverDelayMs); });
  element.addEventListener("mouseleave", hide);
  element.addEventListener("focusin", show);
  element.addEventListener("focusout", hide);
  element.addEventListener("keydown", event => { if (event.key === "Escape") hide(); });
}
function field(group, id, label, type, description) {
  const row = document.createElement("div");
  row.className = "field";
  const name = document.createElement("label");
  name.htmlFor = id; name.textContent = label;
  const input = document.createElement(type === "select" ? "select" : "input");
  input.id = id; input.disabled = id !== "genre";
  if (type !== "select") input.type = type;
  row.append(name,input); $(group+"-fields").append(row);
  help(row, description);
  controls[id] = input;
  return input;
}
const brief = (...args) => field("brief", ...args);
const tweak = (...args) => field("tweak", ...args);
brief("genre","Genre","select","Choose an enabled genre. This loads its form, compatible consorts and seed-dependent defaults.");
brief("variant","Variant","select","Choose a treatment within the selected genre.");
brief("consort","Consort","select","Choose the instruments and parts. A blank value uses the genre's default binding.");
brief("affect","Affekt","select","Choose the musical affect. It shapes the mode, tempo, key choices, and phrasing.");
brief("seed","Seed","number","Use an integer from 1000 through 9999 to reproduce the composition. Changing a Brief selection draws a fresh value.");
brief("tune","Tune","select","Choose the named MIDI tune to vary.");
const subject = brief("subject","Subject","text","Paste a library subject name and press Enter to validate it. Clear the field to return to automatic selection. The written Brief names the subject that was used.");
tweak("voices","Voices","select","Choose the number of musical parts the genre supports. One keyboard player can play several voices.");
tweak("consort_layout","Layout","select","Choose a hand, manual or player assignment for this keyboard and voice count.");
tweak("key","Key","select","Auto lets an imitative form plan in an eligible key. Selecting a tonic pins it in the chosen mode.");
tweak("mode","Mode","select","Choose major or minor for an explicitly selected tonic.");
tweak("title","Title","text","Name the piece on the score and in the published bundle.");
tweak("intricacy","Intricacy","select","Solo generates a fresh subject line from the seed, without a certified countersubject. The voice count stays the same. Ordinary and higher levels draw from the subject library. Selecting a specific subject overrides this setting.");
tweak("tempo","Tempo","number","Set the playback tempo in quarter-note beats per minute. This also affects the duration estimate.");
tweak("metre","Time signature","select","Choose a supported composing metre. The composer validates it against this form, consort and mode.");
const duration = tweak("duration","Duration","text","Enter minutes:seconds, for example 2:30. The form can finish earlier or later to complete its musical units. Blank uses the natural length.");
duration.placeholder = "m:ss";
tweak("ornament","Ornament","select","Plain adds no optional ornaments. Moderate and ornate allow progressively more embellishment where the score supports it.");
for (const [id,label,tip] of [
  ["humanise","Humanise","Apply performance timing and dynamics. The written score remains mechanical."],
  ["render","Render","Render the performance as audio in the run directory. Requires Humanise. The piano roll reuses this audio when available."],
  ["score","Score","Engrave a PDF and display it in Score."],
  ["annotate","Annotate","Add analysis marks to the engraved score. Enable Score to display them in the PDF."]
]) {
  const text = document.createElement("label"), box = document.createElement("input");
  box.type = "checkbox"; box.id = id; box.checked = ["humanise", "score"].includes(id); box.disabled = true;
  text.append(box,label); $("checks").append(text); controls[id] = box; help(text,tip);
}
const settingsFields = Object.keys(controls).filter(id => id !== "subject");
const briefFields = ["genre", "consort", "seed"];
const resolvedBindingFields = new Set(["consort","voices","consort_layout"]);

function readSetting(key) {
  try { return JSON.parse(localStorage.getItem(key)); }
  catch { return null; }
}
function writeSetting(key, value) {
  try { localStorage.setItem(key, JSON.stringify(value)); }
  catch { /* The Composer remains usable with browser storage disabled. */ }
}
function saveSettings() {
  const values = {};
  for (const id of settingsFields) {
    const input = controls[id];
    if (input.type === "checkbox") values[id] = input.checked;
    else if (defaults || briefFields.includes(id)) values[id] = input.value;
  }
  writeSetting(settingsKey, {...values, custom:options});
}
function updateModeKeys(mode, preferred) {
  const available = defaults?.keys_by_mode?.[mode];
  if (!available) return;
  const keys = defaults.form === "imitative" ? ["auto", ...available] : available;
  choices("key", keys, keys.includes(preferred) ? preferred : keys[0]);
  if ($("key").options[0]?.value === "") $("key").options[0].remove();
  labelAutoKey(defaults);
}
function restoreSettings(saved) {
  if (defaults?.modes.includes(saved.mode)) updateModeKeys(saved.mode, saved.key);
  for (const id of settingsFields) {
    const input = controls[id], value = saved[id];
    if (input.type === "checkbox") {
      if (typeof value === "boolean") input.checked = value;
    } else if (typeof value === "string" && id !== "genre" && !resolvedBindingFields.has(id)) {
      if (input.tagName !== "SELECT" || [...input.options].some(option => option.value === value))
        input.value = value;
    }
  }
}
const commandPane = document.querySelector("aside");
commandPane.addEventListener("change", event => {
  if (settingsFields.includes(event.target.id)) saveSettings();
});
commandPane.addEventListener("input", event => {
  if (["number", "text"].includes(event.target.type) && settingsFields.includes(event.target.id)) saveSettings();
});

function action(id,label,tip,handler) {
  const wrap = document.createElement("span"), button = document.createElement("button");
  button.id = id; button.textContent = label; button.disabled = true; button.onclick = handler;
  wrap.append(button); $("actions").append(wrap); controls[id] = button; help(wrap,tip);
}
for (const [id,label] of Object.entries(tabs)) {
  const button = document.createElement("button");
  button.id = id+"-tab"; button.textContent = label; button.setAttribute("role","tab");
  button.setAttribute("aria-controls",id+"-panel");
  button.onclick = () => activate(id);
  document.querySelector("nav").append(button);
  help(button, id === "help" ? "Open the Composer guide." : "Show "+label.toLowerCase()+" for the current composition.");
}
function activate(tab) {
  for (const id of Object.keys(tabs)) {
    $(id+"-panel").hidden = id !== tab;
    $(id+"-tab").setAttribute("aria-selected",String(id === tab));
  }
  if ($("render-download")) $("render-download").hidden = tab !== "messages";
  $("pack-progress").hidden = tab !== "messages" || !$("pack-progress").textContent;
  if (tab === "subject") { stopPlayback(); subjectBrowser.open(subject); }
  else subjectBrowser.stop();
  if (tab === "piano") drawRoll(currentPosition());
}
const messageClock = new Intl.DateTimeFormat("en-GB", {
  hour:"2-digit", minute:"2-digit", second:"2-digit", hourCycle:"h23"
});
function timestampedLines() {
  let previous = [], times = [];
  return text => {
    const lines = text.split(/\r?\n/);
    const now = messageClock.format(new Date());
    let unchanged = true;
    times = lines.map((line, index) => {
      unchanged = unchanged && line === previous[index];
      return unchanged ? times[index] : now;
    });
    previous = lines;
    return lines.map((line, index) => line.trim() ? times[index] + " " + line : line).join("\n");
  };
}
const stampMessages = timestampedLines();
function message(text, show = true) {
  const log = document.createElement("pre");
  log.textContent = stampMessages(text);
  $("messages-panel").replaceChildren(log);
  if (show) activate("messages");
}
async function api(path,data,signal) {
  const reply = await fetch(path,data === undefined ? {} : {
    signal, method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(data)
  });
  const payload = await reply.json();
  if (!reply.ok) throw Object.assign(new Error(payload.error), {traceback:payload.traceback});
  return payload;
}
function choices(id, values, selected = "") {
  const select = $(id);
  const sorted = [...new Set(values)].sort((a,b) => a.localeCompare(b,undefined,{numeric:true}));
  select.replaceChildren(new Option("",""), ...sorted.map(value => new Option(value,value)));
  select.value = selected;
}
const JOB_STAGES = {
  composing:"Composing and checking score",
  preparing:"Preparing instruments",
  certifying:"Checking instrument tuning",
  rendering:"Rendering audio in REAPER",
  finalising:"Finalising audio",
  engraving:"Engraving score",
  video:"Creating score video",
  bundling:"Saving publication",
  loading:"Loading audio",
  samples:"Preparing preview samples"
};
const activeJobs = new Map();
function showJobProgress(kind, update) {
  if (update === null) activeJobs.delete(kind);
  else {
    const job = activeJobs.get(kind) || {startedAt:performance.now()};
    if (update) Object.assign(job, {stage:update.stage, percent:update.percent});
    activeJobs.set(kind, job);
  }
  const visible = ["compose", "publish", "audition"].find(name => activeJobs.has(name));
  const job = activeJobs.get(visible);
  const status = $("job-status"), meter = $("job-progress");
  status.hidden = meter.hidden = !job;
  if (!job) {
    status.textContent = "";
    return;
  }
  const elapsed = formatTime((performance.now() - job.startedAt) / 1000);
  if (job.percent == null) meter.removeAttribute("value");
  else meter.value = job.percent;
  const label = visible === "publish" ? "Publish · " : "";
  const text = label + JOB_STAGES[job.stage] + (job.percent == null ? "…" : " · " + job.percent + "%") + " · " + elapsed;
  if (status.textContent !== text) status.textContent = text;
}
function updatePlaybackControls() {
  $("play").disabled = busy || !ready || state.preparing;
  $("roll-play").disabled = !ready || state.preparing;
  $("seek").disabled = !ready || state.preparing;
}
function update() {
  for (const [id,node] of Object.entries(controls)) node.disabled = busy || (id !== "genre" && !defaults);
  $("variant").closest(".field").hidden = (defaults?.variants?.length ?? 0) < 2;
  $("tune").closest(".field").hidden = defaults?.form !== "cantus_variation";
  $("compose").disabled = busy || subjectDraft || checkingMetre || !defaults || (defaults.form !== "assembly" && !$("metre").value) || (defaults.form === "cantus_variation" && !$("tune").value);
  $("consort").disabled ||= !defaults?.consorts.length;
  $("mode").disabled ||= defaults?.modes.length === 1;
  const assembly = defaults?.form === "assembly";
  for (const id of ["affect","tempo","duration","metre"]) {
    $(id).disabled ||= assembly;
    $(id).closest(".field").hidden = assembly;
  }
  const unavailableTweaks = {
    consort_layout:(defaults?.consort_layouts?.[$("consort").value]?.length ?? 0) < 2,
    mode:$("key").value === "auto",
    intricacy:defaults?.form !== "imitative" || !!options
  };
  for (const [id, unavailable] of Object.entries(unavailableTweaks)) {
    $(id).disabled ||= unavailable;
    if (defaults) $(id).closest(".field").hidden = unavailable;
  }
  subject.disabled ||= checkingMetre || (!["imitative", "manual_pedal"].includes(defaults?.form) && !defaults?.subject_reference_model);
  // A pinned subject fixes the time signature: clear the subject to change it.
  $("metre").disabled ||= !!options;
  subjectBrowser.update();
  $("render").disabled ||= !$("humanise").checked;
  $("publish").disabled = busy || !ready || state.noteMeta.humanised === false;
  updatePlaybackControls();
}
const selected = () => ({genre:$("genre").value,variant:$("variant").value,consort:$("consort").value,affect:$("affect").value,seed:Number($("seed").value)});
const drawSeed = () => minimumSeed + Math.floor(Math.random() * (maximumSeed - minimumSeed + 1));
const validSeed = seed => Number.isInteger(seed) && seed >= minimumSeed && seed <= maximumSeed;
function keyName(tonic, mode) {
  return tonic + (mode === "minor" ? "m" : "");
}
function homeKey() {
  return $("key").value === "auto" ? "auto" : keyName($("key").value, $("mode").value);
}
function labelAutoKey(data) {
  const option = [...$("key").options].find(option => option.value === "auto");
  if (option) option.textContent = "Auto (starts at " + data.key + " " + data.mode + ")";
}

function applyPreview(data, tune) {
  const consort = data.consort || "";
  defaults = data;
  preparePreview(data.instruments);
  const variants = data.variants ?? ["standard"];
  choices("variant",variants.length > 1 ? ["auto", ...variants] : variants,data.variant ?? "standard");
  $("variant").options[0].remove();
  const variantLabel = value => value.replaceAll("_", " ").replace(/^./, letter => letter.toUpperCase());
  for (const option of $("variant").options) {
    option.textContent = option.value === "auto" && data.variant === "auto"
      ? "Auto (" + variantLabel(data.selected_variant) + ")" : variantLabel(option.value);
  }
  choices("consort",data.consorts,consort);
  choices("affect",Object.keys(data.affekts ?? {}),data.affekt ?? "");
  if (data.affekts) {
    $("affect").options[0].remove();
    for (const option of $("affect").options) option.textContent = data.affekts[option.value];
  }
  choices("tune",data.tunes || [],tune);
  choices("voices",data.voice_counts.map(String),String(data.voice_count));
  $("voices").options[0].remove();
  choices("consort_layout", data.consort_layouts?.[consort] || [], data.consort_layout || "");
  const names = {four_hands:"One harpsichordist, flexible hands", four_duo:"Two harpsichordists",
    three_fixed:"Fixed hands", four_fixed:"Fixed hands", two_hands:"Two hands", toccata:"Two manuals and pedal"};
  for (const option of $("consort_layout").options)
    option.textContent = names[option.value] || option.value.replaceAll("_", " ").replace(/^./, letter => letter.toUpperCase());
  const automaticKey = data.form === "imitative";
  choices("key",automaticKey ? ["auto",...data.keys] : data.keys,automaticKey ? "auto" : data.key);
  if ($("key").options[0]?.value === "") $("key").options[0].remove();
  labelAutoKey(data);
  choices("mode",data.modes,data.mode);
  $("mode").options[0].remove();
  choices("metre",[data.metre],data.metre);
  choices("intricacy",data.intricacy_choices,data.intricacy);
  $("intricacy").options[0].remove();
  choices("ornament",["plain","moderate","ornate"],data.ornament);
  $("title").value = data.title; $("tempo").value = data.tempo ?? ""; $("duration").value = "";
  showSubjectInTextbox(options, data);
}
async function refresh(reroll, saved = null, selection = {}) {
  const version = ++previewVersion;
  checkingMetre = false;
  subject.placeholder = "";
  if (reroll) $("seed").value = drawSeed();
  options = saved?.custom;
  preparePreview([]);
  defaults = undefined;
  showSubjectInTextbox();
  update();
  if (!$("genre").value) return;
  const input = {...selected(), tune:$("tune").value, ...selection};
  if (saved) {
    input.variant = saved.variant || "";
    input.affect = saved.affect || "";
    input.consort = saved.consort || "";
    input.tune = saved.tune || "";
    if (saved.voices) input.voice_count = Number(saved.voices);
    if (saved.consort_layout) input.consort_layout = saved.consort_layout;
    if (!validSeed(input.seed)) input.seed = minimumSeed;
  }
  try {
    const data = await api("/preview-controls",input);
    if (version !== previewVersion) return;
    applyPreview(data, input.tune);
    if (saved) restoreSettings(saved);
    if (saved && data.consort_reset) {
      message(data.warning);
      saveSettings();
    }
    if (!saved && data.warning) message(data.warning);
    if (data.form === "assembly") {
      update();
      saveSettings();
    } else await refreshSubject({keepCustom:!!saved, preferredMetre:saved?.metre || data.metre});
  } catch (error) { if (version === previewVersion) message(error.message); }
}
$("load-brief").onclick = async () => {
  const button = $("load-brief");
  button.disabled = true;
  try {
    const data = await api("/choose-brief", {});
    if (!data) return;
    if (![...$("genre").options].some(option => option.value === data.genre))
      throw new Error("This brief uses an unavailable genre.");
    const key = data.home_key || "";
    const seconds = data.duration_seconds;
    const saved = {
      variant:data.variant, consort:data.consort, affect:data.affect, tune:data.tune,
      voices:String(data.voice_count ?? ""), consort_layout:data.consort_layout,
      key:key.replace(/m$/, ""), mode:key.endsWith("m") ? "minor" : "major",
      title:data.title, intricacy:data.intricacy, tempo:String(data.playback_tempo_bpm ?? ""),
      metre:data.metre?.join("/"), ornament:data.ornamentation,
      duration:Number.isInteger(seconds) && seconds > 0
        ? Math.floor(seconds / 60) + ":" + String(seconds % 60).padStart(2, "0") : ""
    };
    if (!key || key === "auto") delete saved.mode;
    if (!data.playback_tempo_bpm) delete saved.tempo;
    $("genre").value = data.genre;
    $("seed").value = data.seed;
    await refresh(false, saved);
    if (!defaults || defaults.form === "assembly" || !$("metre").value) return;
    if (data.subject_stem) {
      subject.value = data.subject_stem;
      await validateSubjectName();
    }
  } catch (error) { message(error.message); }
  finally { button.disabled = false; }
};
$("genre").onchange = () => { choices("variant",[]); choices("consort",[]); choices("affect",[]); choices("tune",[]); refresh(true); };
$("variant").onchange = () => refresh(false, null, {consort:"", affect:""});
$("affect").onchange = () => refresh(false, null, bindingSelection());
$("consort").onchange = () => {
  const counts = defaults?.consort_voice_counts?.[$("consort").value] || [];
  const current = Number($("voices").value);
  refresh($("variant").value !== "auto", null, {voice_count:counts.includes(current) ? current : counts[0]});
};
$("voices").onchange = () => refresh(false, null, {voice_count:Number($("voices").value)});
$("consort_layout").onchange = () => refresh(false, null, bindingSelection());
function bindingSelection() {
  return {voice_count:Number($("voices").value) || undefined, consort_layout:$("consort_layout").value};
}
$("tune").onchange = () => refresh(false, null, bindingSelection());
// A new seed redraws the seed-dependent defaults but never the tweaks: the current settings are restored over them.
// An auto variant still redraws its consort from the seed. The pin is cleared as before.
$("seed").onchange = () => {
  const saved = Object.fromEntries(settingsFields.map(id => [id, controls[id].type === "checkbox" ? controls[id].checked : controls[id].value]));
  if ($("variant").value === "auto") saved.consort = "";
  return refresh(false, saved);
};
async function refreshSubject({keepCustom = false, preferredMetre = $("metre").value, followTempo = true} = {}) {
  const version = ++previewVersion;
  const data = {...selected(),...bindingSelection(),tune:$("tune").value,home_key:homeKey(),
    intricacy:$("intricacy").value};
  checkingMetre = true;
  if (!keepCustom) options = undefined;
  showSubjectInTextbox(options);
  try {
    subject.placeholder = defaults?.form === "imitative" ? "Checking subject and metre…" : "";
    update();
    const result = await api("/preview-subject",
      {...data, preferred_metre:preferredMetre}, AbortSignal.timeout(30000));
    if (version !== previewVersion) return;
    const metre = result.metres.includes(result.metre) ? result.metre : "";
    choices("metre",result.metres,metre);
    if (defaults?.variable_bar_metre) $("metre").add(new Option("Other…","custom"));
    if (homeKey() === "auto") {
      labelAutoKey(result);
      $("mode").value = result.mode;
      defaults = {...defaults, key:result.key, mode:result.mode};
    }
    if (defaults && followTempo && Number($("tempo").value) === defaults.tempo) $("tempo").value = result.tempo;
    if (defaults) defaults = {...defaults, tempo:result.tempo, metre};
    showSubjectInTextbox(options, result);
    if (preferredMetre && metre && metre !== preferredMetre) message("Time signature " + preferredMetre + " is unavailable for these settings. Switched to " + metre + ".");
    else if (result.warning && !options) message(result.warning);
    update();
    saveSettings();
  } catch (error) {
    if (version === previewVersion) {
      choices("metre",[]);
      message(error.message);
    }
  } finally {
    if (version === previewVersion) {
      checkingMetre = false;
      subject.placeholder = "";
      update();
    }
  }
}
for (const id of ["key","mode","intricacy"]) $(id).onchange = () => {
  if (id === "mode") updateModeKeys($("mode").value, $("key").value);
  if (defaults?.form === "assembly") saveSettings();
  else refreshSubject();
};
$("metre").onchange = () => {
  const field = $("metre");
  if (field.value !== "custom") return refreshSubject();
  const entered = window.prompt("Enter a time signature such as 5/8.");
  return refreshSubject({preferredMetre:entered?.trim() || defaults.metre});
};
$("humanise").onchange = () => { if (!$("humanise").checked) $("render").checked = false; update(); };
function request() {
  if (defaults?.form === "assembly") return {
    genre:$("genre").value, seed:Number($("seed").value), home_key:homeKey(),
    title:$("title").value, ornamentation:$("ornament").value,
    ...Object.fromEntries(["humanise","render","score","annotate"].map(id => [id,$(id).checked]))
  };
  const raw = $("duration").value.trim();
  const match = /^(\d+):([0-5]\d)$/.exec(raw);
  if (raw && (!match || Number(match[1])*60 + Number(match[2]) === 0))
    throw new Error("Enter a positive duration in minutes:seconds, such as 2:30.");
  return {...selected(), ...bindingSelection(), tune:$("tune").value, home_key:homeKey(),
    title:$("title").value, intricacy:$("intricacy").disabled ? "" : $("intricacy").value,
    playback_tempo_bpm:Number($("tempo").value), metre:$("metre").value.split("/").map(Number),
    ornamentation:$("ornament").value, ...options,
    duration_seconds:match ? Number(match[1])*60+Number(match[2]) : null,
    ...Object.fromEntries(["humanise","render","score","annotate"].map(id => [id,$(id).checked]))};
}
function showSubjectInTextbox(selection, preview) {
  subjectDraft = false;
  subject.setCustomValidity("");
  const choice = selection || (preview?.subject_choice
    ? {subject_choice:preview.subject_choice, filename:preview.subject}
    : null);
  subject.value = choice?.filename || "";
  if (choice) subject.dataset.selection = JSON.stringify(choice);
  else delete subject.dataset.selection;
}
subject.addEventListener("input", () => {
  subjectDraft = true;
  ++subjectEditVersion;
  delete subject.dataset.selection;
  subject.setCustomValidity("");
  update();
});
async function validateSubjectName() {
  if (subject.disabled) return;
  const name = subject.value.trim();
  if (!name) { await refreshSubject({followTempo:false}); return; }
  const edit = ++subjectEditVersion, briefVersion = previewVersion;
  subjectDraft = true;
  update();
  try {
    const result = await api("/subject",{action:"select_name", ...subjectBrief(), name});
    if (edit === subjectEditVersion && briefVersion === previewVersion) applySubjectSelection(result);
  } catch (error) {
    if (edit !== subjectEditVersion || briefVersion !== previewVersion) return;
    subject.setCustomValidity(error.message);
    subject.reportValidity();
  }
}
subject.addEventListener("change", validateSubjectName);
subject.addEventListener("keydown", event => {
  if (event.key === "Enter") { event.preventDefault(); validateSubjectName(); }
});
function subjectBrief() {
  const auto = homeKey() === "auto";
  return {...selected(), ...bindingSelection(), home_key:auto ? keyName(defaults.key, defaults.mode) : homeKey(),
    metre:$("metre").value.split("/").map(Number)};
}
function applySubjectSelection({home_key, metre, ...selection}) {
  if (metre) {
    const label = metre.join("/");
    if (![...$("metre").options].some(option => option.value === label)) $("metre").add(new Option(label, label));
    $("metre").value = label;
  }
  // A subject never changes the Key or Mode tweaks (the library list shows only subjects in the Brief's mode); only an
  // automatic key takes the subject's.
  if (homeKey() === "auto") {
    $("key").value = home_key.replace(/m$/, "");
    $("mode").value = home_key.endsWith("m") ? "minor" : "major";
  }
  options = selection;
  showSubjectInTextbox(selection);
  saveSettings();
  update();
}
async function results(files) {
  await Promise.all(["musicxml","brief","note","trace"].map(async id => {
    const panel = $(id+"-panel");
    const artifact = id === "musicxml" ? "mxl" : id;
    if (!files.includes(artifact)) {
      panel.textContent = "No "+id+" file for this run.";
      return;
    }
    try {
      const response = await fetch("/"+run+"/"+artifact);
      if (!response.ok) throw new Error(response.status);
      panel.textContent = await response.text();
    } catch {
      panel.textContent = "Could not load the "+id+" file for this run.";
    }
  }));
  $("score-panel").textContent = "No PDF for this run.";
  if (files.includes("flac")) {
    const audio = document.createElement("a");
    audio.href = "/"+run+"/flac"; audio.download = "";
    audio.textContent = "Download rendered audio";
    audio.hidden = $("messages-panel").hidden;
    $("messages-panel").insertAdjacentElement("afterend",audio);
    audio.id = "render-download";
  }
  if (files.includes("pdf")) {
    const frame = document.createElement("iframe");
    frame.title = "Engraved score"; frame.src = "/"+run+"/pdf";
    $("score-panel").replaceChildren(frame);
  }
}
function showMovementScores(movements) {
  if (!movements?.some(movement => movement.score)) return;
  const list = document.createElement("ol");
  movements.forEach((movement, index) => {
    if (!movement.score) return;
    const item = document.createElement("li"), link = document.createElement("a");
    link.href = "/" + run + "/movement/" + (index + 1) + "/pdf";
    link.target = "_blank"; link.rel = "noopener";
    link.textContent = movementTitle(movement.genre);
    item.append(link); list.append(item);
  });
  $("score-panel").replaceChildren(list);
}
let diagnosticBrief;
async function compose() {
  let payload;
  try { payload = request(); }
  catch (error) { showDiagnostic("compose", error, {}, {runId:null, brief:null}); return; }
  diagnosticBrief = payload;
  busy = true;
  ready = false; run = undefined; setRoll(); $("render-download")?.remove();
  for (const id of ["score","musicxml","brief","note","trace"]) $(id+"-panel").textContent = "";
  showJobProgress("compose", {stage:"composing"});
  update(); message("Starting compose\u2026");
  try {
    ({run} = await api("/compose",payload));
    let previous;
    for (;;) {
      const progress = await api("/"+run+"/compose");
      showJobProgress("compose", progress.render || undefined);
      if (progress.status === null && progress.log !== previous && progress.log) {
        message(progressWithoutTraceback(progress.log), false); previous = progress.log;
      }
      if (progress.status !== null) {
        if (progress.status === 0) await results(progress.files);
        if (progress.status === 0 && progress.files.some(file => ["note","assembly"].includes(file))) {
          const written = await api("/"+run+"/roll");
          ready = written.errors === 0;
          if (ready) setRoll(written);
          showMovementScores(written.movements);
          if (!ready) showDiagnostic("compose", null, {...progress, checkerFailed:true});
          else message(progress.log+"\nWritten duration: "+formatTime(written.seconds)
            +(payload.duration_seconds ? " (target "+formatTime(payload.duration_seconds)+")" : ""), false);
        }
        if (progress.status !== 0) showDiagnostic("compose", null, progress);
        else if (!progress.files.some(file => ["note","assembly"].includes(file)))
          showDiagnostic("compose", new Error("The worker finished without writing a score."), progress);
        break;
      }
      await new Promise(resolve => setTimeout(resolve,350));
    }
  } catch (error) { showDiagnostic("compose", error, {}); }
  finally { showJobProgress("compose", null); busy = false; update(); }
}
async function publish() {
  busy = true;
  update();
  showJobProgress("publish", {stage:"composing"});
  message("Starting standalone publisher...");
  try {
    const job = await api("/publish", {run});
    let previous;
    for (;;) {
      const progress = await api("/"+job.run+"/publish");
      showJobProgress("publish", progress.render || undefined);
      if ((progress.status === null || progress.status === 0) && progress.log !== previous && progress.log) {
        message(progressWithoutTraceback(progress.log), false);
        previous = progress.log;
      }
      if (progress.status !== null) {
        if (progress.status !== 0)
          showDiagnostic("publish", null, progress);
        break;
      }
      await new Promise(resolve => setTimeout(resolve,350));
    }
  } catch (error) { showDiagnostic("publish", error, {}); }
  finally { showJobProgress("publish", null); busy = false; update(); }
}
async function openAudition(id) {
  const progress = await api("/" + id + "/compose");
  if (progress.status !== 0 || !progress.files.some(file => ["note","assembly"].includes(file))) throw new Error("This audition is unavailable. Compose a piece to start a new audition.");
  const written = await api("/" + id + "/roll");
  if (written.errors) throw new Error("This audition has checker errors. Compose a checker-clean piece to audition it.");
  run = id;
  diagnosticBrief = undefined;
  await results(progress.files);
  ready = true;
  setRoll(written);
  showMovementScores(written.movements);
  message(progress.log, false);
  preparePreview(written.instruments);
  activate("piano");
  update();
}
let packStatusVersion = 0;
async function preparePreview(instruments) {
  const version = ++packStatusVersion;
  const status = $("pack-status"), retry = $("retry-packs");
  const supported = [...new Set(instruments)];
  retry.hidden = true;
  status.hidden = !supported.length;
  $("pack-progress").textContent = "";
  $("pack-progress").hidden = true;
  if (!supported.length) return;
  status.textContent = "Preparing " + supported.map(previewLabel).join(" and ") + " samples\u2026";
  let visible = false, settled = false;
  const stampProgress = timestampedLines();
  const report = text => {
    const progress = $("pack-progress");
    progress.textContent = stampProgress(text);
    progress.hidden = $("messages-panel").hidden;
  };
  const timer = setInterval(async () => {
    const checks = await Promise.all(supported.map(stem =>
      api("/preview-progress/" + stem).catch(() => ({}))));
    if (version !== packStatusVersion) return;
    if (settled) return;
    const active = checks.filter(check => check.active).map(check => check.text);
    if (!active.length) return;
    report([...new Set(active)].join("\n"));
    if (!visible && $("help-panel").hidden && !state.preparing && !state.playing) activate("messages");
    visible = true;
  }, 250);
  try {
    await Promise.all(supported.map(loadPreviewPack));
    if (version === packStatusVersion) {
      status.textContent = "Preview samples ready";
      if (visible) report(status.textContent);
    }
  } catch (error) {
    if (version !== packStatusVersion) return;
    status.textContent = error.message;
    retry.hidden = false;
    retry.onclick = () => preparePreview(instruments);
    if (visible) report(error.message + " Use Retry samples in the Brief pane.");
  } finally {
    settled = true;
    clearInterval(timer);
  }
}
function formatTime(seconds) {
  const rounded = Math.round(seconds);
  return Math.floor(rounded/60)+":"+String(rounded%60).padStart(2,"0");
}
action("compose","Compose","Run the production composer with the current brief and show its progress in Messages.",compose);
action("play","Play","Open the piano roll and play the completed composition.",() => { activate("piano"); playRoll(0); });
action("publish","Publish","Publish this run through the standalone publisher, with PDF and video.",publish);
help($("roll-play"),"Play or pause the preview.");
help($("seek"),"Move the playback position within the piece.");
const divider = $("divider");
help(divider,"Drag or use Left and Right arrow keys to resize the command pane.");
function resize(width, remember = false) {
  const applied = Math.max(245, Math.min(innerWidth - 220, width));
  document.documentElement.style.setProperty("--width", applied + "px");
  if (remember) writeSetting(widthKey, applied);
}
divider.onpointerdown = event => divider.setPointerCapture(event.pointerId);
divider.onpointermove = event => { if (divider.hasPointerCapture(event.pointerId)) resize(event.clientX, true); };
divider.onkeydown = event => {
  if (!["ArrowLeft","ArrowRight"].includes(event.key)) return;
  event.preventDefault(); resize(divider.offsetLeft+(event.key === "ArrowLeft" ? -15 : 15), true);
};
new ResizeObserver(() => { if (!$("piano-panel").hidden) drawRoll(currentPosition()); }).observe($("roll"));
activate(readSetting(helpPreference) === true ? "messages" : "help");
update();
const savedWidth = readSetting(widthKey);
if (Number.isFinite(savedWidth)) resize(savedWidth);
api("/genres").then(values => {
  const saved = readSetting(settingsKey);
  choices("genre", values, values.includes(saved?.genre) ? saved.genre : "");
  if (!saved) return;
  $("seed").value = saved.seed ?? "";
  restoreSettings(saved);
  if ($("genre").value) return refresh(false, saved);
}).then(() => {
  const id = new URLSearchParams(location.hash.slice(1)).get("audition");
  if (id && /^[0-9a-f]{32}$/.test(id)) return openAudition(id);
}).catch(error => message(error.message));
