"use strict";
const $ = id => document.getElementById(id);
const controls = {};
let run, previewVersion = 0, busy = false, ready = false, defaults, options;
const tabs = {messages:"Messages",piano:"Piano roll",score:"Score",brief:"Brief",note:"Note",trace:"Trace"};

function help(element, description) {
  element.tabIndex = element.tabIndex < 0 ? 0 : element.tabIndex;
  element.setAttribute("aria-describedby","tooltip");
  const tooltip = $("tooltip");
  function show() {
    tooltip.textContent = description;
    tooltip.hidden = false;
    const r = element.getBoundingClientRect();
    tooltip.style.left = Math.max(4, Math.min(r.left, innerWidth - tooltip.offsetWidth - 8)) + "px";
    tooltip.style.top = Math.max(4, Math.min(r.bottom + 5, innerHeight - tooltip.offsetHeight - 8)) + "px";
  }
  function hide() { tooltip.hidden = true; }
  element.addEventListener("mouseenter", show);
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
brief("consort","Consort","select","Choose the instruments and parts. A blank value uses the genre's default binding.");
brief("seed","Seed","number","Use an integer from 1000 through 9999 to reproduce the composition. Changing a Brief selection draws a fresh value.");
const subject = brief("subject","Subject","text","Shows the selected subject. Custom accepts a validated monophonic MIDI for forms that compose with a subject pin.");
subject.readOnly = true;
const custom = document.createElement("button");
custom.textContent = "Custom"; custom.disabled = true;
const picker = document.createElement("input");
picker.type = "file"; picker.accept = ".mid,.midi"; picker.hidden = true;
const subjectBox = document.createElement("div");
subjectBox.className = "inline"; subject.replaceWith(subjectBox); subjectBox.append(subject,custom,picker);
custom.onclick = () => picker.click();
help(custom, "Choose a monophonic MIDI file. The composer checks its metre, subject frame and usable counterpoint before pinning it.");
tweak("key","Key","select","Choose the tonic. Mode sets whether this tonic is treated as major or minor.");
tweak("mode","Mode","select","Choose major or minor. This changes the key sent to the resolver.");
tweak("title","Title","text","Name the piece on the score and in the published bundle.");
tweak("intricacy","Intricacy","select","Filter an automatic imitative subject draw by its counterpoint capabilities. A pinned subject already identifies one row; other forms choose their material independently.");
tweak("tempo","Tempo","number","Set the playback tempo in quarter-note beats per minute. This also affects the duration estimate.");
tweak("metre","Time signature","select","Choose a supported composing metre. The composer validates it against this form, consort and mode.");
const duration = tweak("duration","Duration","text","Enter minutes:seconds, for example 2:30. The form can finish earlier or later to complete its musical units. Blank uses the natural length.");
duration.placeholder = "m:ss";
tweak("ornament","Ornament","select","Plain adds no optional ornaments. Moderate and ornate allow progressively more embellishment where the score supports it.");
for (const [id,label,tip] of [
  ["humanise","Humanise","Apply performance timing and dynamics. The written score remains mechanical."],
  ["render","Render","Render the performance as audio in the run directory. Requires Humanise. MIDI preview works independently."],
  ["video","Video","Request a scrolling score video when publishing the run."],
  ["score","Score","Engrave a PDF and display it in Score."],
  ["annotate","Annotate","Add analysis marks to the engraved score. Enable Score to display them in the PDF."]
]) {
  const text = document.createElement("label"), box = document.createElement("input");
  box.type = "checkbox"; box.id = id; box.checked = id === "humanise"; box.disabled = true;
  text.append(box,label); $("checks").append(text); controls[id] = box; help(text,tip);
}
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
  help(button, "Show "+label.toLowerCase()+" for the current composition.");
}
function activate(tab) {
  for (const id of Object.keys(tabs)) {
    $(id+"-panel").hidden = id !== tab;
    $(id+"-tab").setAttribute("aria-selected",String(id === tab));
  }
  if ($("render-download")) $("render-download").hidden = tab !== "messages";
  if (tab === "piano") drawRoll(currentPosition());
}
function message(text) { $("messages-panel").textContent = text; activate("messages"); }
async function api(path,data) {
  const reply = await fetch(path,data === undefined ? {} : {
    method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(data)
  });
  const payload = await reply.json();
  if (!reply.ok) throw new Error(payload.error);
  return payload;
}
function choices(id, values, selected = "") {
  const select = $(id);
  const sorted = [...new Set(values)].sort((a,b) => a.localeCompare(b,undefined,{numeric:true}));
  select.replaceChildren(new Option("",""), ...sorted.map(value => new Option(value,value)));
  select.value = selected;
}
function update() {
  for (const [id,node] of Object.entries(controls)) node.disabled = busy || (id !== "genre" && !defaults);
  $("consort").disabled ||= !defaults?.consorts.length;
  $("intricacy").disabled ||= defaults?.form !== "imitative" || !!options?.import_token;
  custom.disabled = busy || defaults?.form !== "imitative";
  $("render").disabled ||= !$("humanise").checked;
  $("play").disabled = busy || !ready;
  $("roll-play").disabled = busy || !ready;
  $("seek").disabled = busy || !ready;
  $("publish").disabled = busy || !ready;
}
const selected = () => ({genre:$("genre").value,consort:$("consort").value,seed:Number($("seed").value)});
const reseed = () => { $("seed").value = 1000 + Math.floor(Math.random()*9000); };
function applyPreview(data) {
  defaults = data;
  choices("consort",data.consorts,selected().consort);
  choices("key",data.keys,data.key); choices("mode",["major","minor"],data.mode);
  choices("metre",data.metres,data.metre);
  choices("intricacy",["solo","ordinary","rich","tour_de_force","grail"],data.intricacy);
  choices("ornament",["plain","moderate","ornate"],data.ornament);
  $("title").value = data.title; $("tempo").value = data.tempo; $("duration").value = "";
  $("subject").value = options?.filename || data.subject || "";
  if (data.warning) message(data.warning);
  update();
}
async function refresh(reroll) {
  const version = ++previewVersion;
  if (reroll) reseed();
  options = undefined;
  defaults = undefined;
  update();
  if (!$("genre").value) return;
  try {
    const data = await api("/preview",selected());
    if (version === previewVersion) applyPreview(data);
  } catch (error) { if (version === previewVersion) message(error.message); }
}
$("genre").onchange = () => { choices("consort",[]); refresh(true); };
$("consort").onchange = () => refresh(true);
$("seed").onchange = () => refresh(false);
async function refreshSubject() {
  const version = ++previewVersion;
  const previousMetre = $("metre").value;
  const data = {...selected(),home_key:$("key").value + ($("mode").value === "minor" ? "m" : ""),
    intricacy:$("intricacy").value};
  options = undefined; subject.value = ""; update();
  try {
    const first = await api("/preview",data);
    if (version !== previewVersion) return;
    const metre = first.metres.includes(previousMetre) ? previousMetre : first.metre;
    choices("metre",first.metres,metre);
    const result = metre === first.metre ? first : await api("/preview",{
      ...data,metre:metre.split("/").map(Number)
    });
    if (version !== previewVersion) return;
    subject.value = result.subject || "";
    if (result.warning) message(result.warning);
  } catch (error) { if (version === previewVersion) message(error.message); }
}
for (const id of ["key","mode","intricacy","metre"]) $(id).onchange = refreshSubject;
$("humanise").onchange = () => { if (!$("humanise").checked) $("render").checked = false; update(); };
function request() {
  const raw = $("duration").value.trim();
  const match = /^(\d+):([0-5]\d)$/.exec(raw);
  if (raw && (!match || Number(match[1])*60 + Number(match[2]) === 0))
    throw new Error("Enter a positive duration in minutes:seconds, such as 2:30.");
  return {...selected(), home_key:$("key").value + ($("mode").value === "minor" ? "m" : ""),
    title:$("title").value, intricacy:$("intricacy").disabled ? "" : $("intricacy").value,
    playback_tempo_bpm:Number($("tempo").value), metre:$("metre").value.split("/").map(Number),
    ornamentation:$("ornament").value, ...options,
    duration_seconds:match ? Number(match[1])*60+Number(match[2]) : null,
    ...Object.fromEntries(["humanise","render","video","score","annotate"].map(id => [id,$(id).checked]))};
}
picker.onchange = async () => {
  const file = picker.files[0]; picker.value = "";
  if (!file) return;
  try {
    if (file.size > 131072) throw new Error("Choose a MIDI file up to 128 KiB.");
    const brief = request();
    busy = true; update(); message("Validating "+file.name+"…");
    const midi = Array.from(new Uint8Array(await file.arrayBuffer()));
    const seed = 1000 + Math.floor(Math.random()*9000);
    options = await api("/subject",{...brief,midi,filename:file.name,seed});
    $("seed").value = seed; subject.value = options.filename;
    message("Accepted "+options.filename);
  } catch (error) { message(error.message); }
  finally { busy = false; update(); }
};
async function results(files) {
  for (const id of ["brief","note","trace"]) {
    $(id+"-panel").textContent = files.includes(id)
      ? await (await fetch("/"+run+"/"+id)).text() : "No "+id+" file for this run.";
  }
  $("score-panel").textContent = "No PDF for this run.";
  if (files.includes("flac")) {
    const audio = document.createElement("a");
    audio.href = "/"+run+"/flac"; audio.download = "";
    audio.textContent = "Download rendered audio";
    $("messages-panel").insertAdjacentElement("afterend",audio);
    audio.id = "render-download";
  }
  if (files.includes("pdf")) {
    const frame = document.createElement("iframe");
    frame.title = "Engraved score"; frame.src = "/"+run+"/pdf";
    $("score-panel").replaceChildren(frame);
  }
}
async function job(kind) {
  let payload;
  try { payload = kind === "compose" ? request() : {run}; }
  catch (error) { message(error.message); return; }
  busy = true;
  if (kind === "compose") {
    ready = false; stopPlayback(); $("render-download")?.remove();
    for (const id of ["score","brief","note","trace"]) $(id+"-panel").textContent = "";
  }
  update(); message(kind === "compose" ? "Starting compose…" : "Starting publish…");
  try {
    ({run} = await api("/"+kind,payload));
    let previous;
    for (;;) {
      const progress = await api("/"+run+"/"+kind);
      if (progress.log !== previous && progress.log) { message(progress.log); previous = progress.log; }
      if (progress.status !== null) {
        if (kind === "compose") {
          await results(progress.files);
          if (progress.status === 0 && progress.files.includes("note")) {
            const written = await api("/"+run+"/roll");
            ready = written.errors === 0;
            if (ready) setRoll(written);
            message(progress.log+(ready ? "" : "\nPlayback and publishing are unavailable because the checker reported errors.\n")+"\nWritten duration: "+formatTime(written.seconds)
              +(payload.duration_seconds ? " (target "+formatTime(payload.duration_seconds)+")" : ""));
          }
        }
        if (progress.status !== 0) message((progress.log || "")+"\nProcess exited with status "+progress.status+".");
        break;
      }
      await new Promise(resolve => setTimeout(resolve,350));
    }
  } catch (error) { message(error.message); }
  finally { busy = false; update(); }
}
function formatTime(seconds) {
  const rounded = Math.round(seconds);
  return Math.floor(rounded/60)+":"+String(rounded%60).padStart(2,"0");
}
action("compose","Compose","Run the production composer with the current brief and show its progress in Messages.",() => job("compose"));
action("play","Play","Open the piano roll and play the completed composition.",() => { activate("piano"); playRoll(0); });
action("publish","Publish","Publish the completed composition using its saved brief and options.",() => job("publish"));
help($("roll-play"),"Start or stop the MIDI preview.");
help($("seek"),"Move the playback position within the piece.");
const divider = $("divider");
help(divider,"Drag or use Left and Right arrow keys to resize the command pane.");
function resize(width) { document.documentElement.style.setProperty("--width",Math.max(245,Math.min(innerWidth-220,width))+"px"); }
divider.onpointerdown = event => divider.setPointerCapture(event.pointerId);
divider.onpointermove = event => { if (divider.hasPointerCapture(event.pointerId)) resize(event.clientX); };
divider.onkeydown = event => {
  if (!["ArrowLeft","ArrowRight"].includes(event.key)) return;
  event.preventDefault(); resize(divider.offsetLeft+(event.key === "ArrowLeft" ? -15 : 15));
};
new ResizeObserver(() => { if (!$("piano-panel").hidden) drawRoll(currentPosition()); }).observe($("roll"));
activate("messages");
update();
api("/genres").then(values => choices("genre",values)).catch(error => message(error.message));
