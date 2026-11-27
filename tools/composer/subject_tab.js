"use strict";

const subjectBrowser = (() => {
  const panel = document.getElementById("subject-panel");
  const get = selector => panel.querySelector(selector);
  const tree = get("[data-tree]"), details = get("[data-details]");
  const play = get("[data-play]"), musicxml = get("[data-musicxml]"), select = get("[data-select]"), custom = get("[data-custom]");
  const status = get("[data-status]"), dialog = get("dialog"), files = get("#subject-source");
  const pitchNames = ["C","C♯","D","E♭","E","F","F♯","G","G♯","A","B♭","B"];
  let current, active, audio, timer, pending = 0, loading = false, sourcesLoaded = false, playing = [];
  const requestSubject = (action, data = {}) => api("/subject", {action, ...data});
  // Numbers inside a name sort as numbers: bar2 < bar10, seed 9 < seed 18.
  const natural = (a, b) => a.localeCompare(b, undefined, {numeric: true, sensitivity: "base"});
  const percent = value =>Math.round(value * 100) + "%";
  const intervals = values => values.length ? values.map(i => ({8:"Octave",10:"Tenth",12:"Twelfth"}[i] || i)).join(" · ") : "—";

  function node(name, value) {
    const element = document.createElement(name);
    element.textContent = value;
    return element;
  }

  function table(headers, rows) {
    const element = node("table", "");
    const heading = element.createTHead().insertRow();
    for (const label of headers) heading.append(node("th", label));
    const body = element.createTBody();
    for (const values of rows) {
      const row = body.insertRow();
      for (const value of values) row.append(node("td", value));
    }
    return element;
  }

  function notes() {
    const holder = get("[data-notes]");
    if (!holder || !current || !holder.clientWidth) return;
    const count = Math.max(1, Math.floor((holder.clientWidth - 100) / 38));
    const pitches = current.detail.notes.map(midi => pitchNames[midi % 12] + (Math.floor(midi / 12) - 1));
    holder.replaceChildren();
    for (let i = 0; i < pitches.length; i += count) {
      const group = node("table", "");
      const body = group.createTBody();
      for (const [label, values] of [["Pitch", pitches], ["Duration", current.detail.durations]]) {
        const row = body.insertRow(), title = node("th", label);
        title.scope = "row";
        row.append(title, ...values.slice(i, i + count).map(value => node("td", value)));
      }
      holder.append(group);
    }
  }

  function update() {
    const compatible = defaults?.form === "imitative";
    custom.disabled = busy || loading || !compatible;
    select.disabled = busy || loading || checkingMetre || !compatible || !current;
    play.disabled = loading || !current;
    musicxml.disabled = loading || !current;
  }

  function show(detail, identifier, button = null) {
    stop();
    active?.setAttribute("aria-pressed", "false");
    button?.setAttribute("aria-pressed", "true");
    active = button;
    current = {detail, identifier};
    get("[data-name]").textContent = identifier.filename || detail.stem;
    const frame = detail.frame;
    get("[data-frame]").textContent = [
      frame.metre.join("/"), frame.bars + (frame.bars === 1 ? " bar" : " bars"),
      frame.voice_count + " voices", frame.harmonic_rhythm.replaceAll("_", " "), detail.category
    ].join(" · ");
    const facts = node("dl", "");
    for (const [label, value] of [
      ["Key", detail.key], ["Seed", detail.seed], ["Subject notes", detail.notes.length],
      ["Harmony", detail.harmony.join(" → ") || "—"], ["Invertible at", intervals(detail.invertible_at)],
      ["Recorded faults", detail.faults.join(", ") || "None"]
    ]) {
      const field = node("div", "");
      field.append(node("dt", label), node("dd", value));
      facts.append(field);
    }
    const holder = node("div", "");
    holder.dataset.notes = "";
    const offsets = [["Self",detail.stretto_offsets],["Mirror",detail.inversion_stretto_offsets]]
      .flatMap(([kind, rows]) => rows.map(row => [kind,row.offset,percent(row.overlap),percent(row.quality)]));
    const pairs = detail.pairs.map(pair => [pair.pair.replaceAll(" x ", " + "), intervals(pair.intervals)]);
    details.replaceChildren(facts, node("h3", "Subject notes"), holder, node("h3", "Stretto"),
      offsets.length ? table(["Type","Delay","Overlap","Quality"], offsets) : node("p", "No certified stretto offsets."),
      node("h3", "Counterpoint pairs"),
      pairs.length ? table(["Pair","Invertible at"], pairs) : node("p", "No countersubject."));
    if (!detail.has_cs2 && pairs.length) details.append(node("p", "This frame has one countersubject."));
    notes();
    update();
  }

  async function loadDetail(frame, stem, button) {
    const version = ++pending;
    stop();
    status.textContent = "Loading subject…";
    try {
      const detail = await requestSubject("detail", {frame, stem});
      if (version !== pending) return;
      show(detail, {subject_choice:{frame, stem}}, button);
      status.textContent = "";
    } catch (error) {
      if (version === pending) status.textContent = error.message;
    }
  }

  function addFrame(frame) {
    const branch = node("details", "");
    const summary = node("summary", frame.replace(/^(\d+)-(\d+)_(\d+)bar_(.+)_(\d+)v(_line)?$/,
      (_, num, den, bars, rhythm, voices, line) =>
        num + "/" + den + " · " + bars + (bars === "1" ? " bar" : " bars") + " · " + voices
        + " voices" + (line ? " · Line" : "") + (rhythm === "bar" ? "" : " · " + rhythm.replaceAll("_", " "))));
    branch.append(summary);
    branch.addEventListener("toggle", async () => {
      if (!branch.open || branch.dataset.loaded) return;
      branch.dataset.loaded = "true";
      const indicator = node("p", "Loading…");
      branch.append(indicator);
      try {
        const {rows} = await requestSubject("entries", {frame});
        for (const category of ["Prize", "Listed subject"]) {
          const items = rows.filter(row => row.category === category);
          if (!items.length) continue;
          const group = node("details", "");
          group.open = category === "Prize" || !rows.some(row => row.category === "Prize");
          group.append(node("summary", category === "Prize" ? "Prizes" : "Listed subjects"));
          for (const {stem} of items.sort((a, b) => natural(a.stem, b.stem))) {
            const button = node("button", stem);
            button.type = "button";
            button.setAttribute("aria-pressed", "false");
            button.addEventListener("click", () => loadDetail(frame, stem, button));
            group.append(button);
          }
          branch.append(group);
        }
        indicator.remove();
      } catch (error) {
        indicator.textContent = error.message;
        delete branch.dataset.loaded;
      }
    });
    tree.append(branch);
  }

  async function restore(selection) {
    if (!selection) {
      ++pending;
      active?.setAttribute("aria-pressed", "false");
      active = null;
      current = null;
      get("[data-name]").textContent = "Choose a subject";
      get("[data-frame]").textContent = "";
      details.replaceChildren();
      status.textContent = "";
      update();
      return;
    }
    const {subject_choice: choice, import_token: token} = selection;
    const shown = current?.identifier;
    const sameChoice = choice && shown?.subject_choice?.frame === choice.frame && shown.subject_choice.stem === choice.stem;
    if (sameChoice || (token && shown?.import_token === token)) {
      ++pending;
      status.textContent = "";
      notes();
      return;
    }
    if (choice) {
      await loadDetail(choice.frame, choice.stem);
      return;
    }
    if (!token) return;
    const version = ++pending;
    status.textContent = "Loading subject…";
    try {
      const detail = await requestSubject("import_detail", {import_token:token});
      if (version !== pending) return;
      show(detail, selection);
      status.textContent = "";
    } catch (error) {
      if (version === pending) status.textContent = error.message;
    }
  }

  function open(textbox) {
    loadFrames();
    const selection = JSON.parse(textbox.dataset.selection || "null");
    restore(selection?.filename === textbox.value ? selection : null);
  }

  async function loadFrames() {
    if (sourcesLoaded) { notes(); return; }
    sourcesLoaded = true;
    try {
      const {frames} = await requestSubject("frames");
      tree.replaceChildren();
      frames.sort(natural).forEach(addFrame);
      if (!frames.length) tree.append(node("p", "No subject frames are available."));
    } catch (error) {
      sourcesLoaded = false;
      status.textContent = error.message;
    }
  }

  custom.addEventListener("click", async () => {
    custom.disabled = true;
    try {
      const result = await requestSubject("sources");
      get("[data-folder]").textContent = result.folder;
      files.replaceChildren(...result.files.map(name => new Option(name, name)));
      get("[value=open]").disabled = !result.files.length;
      dialog.returnValue = "";
      dialog.showModal();
    } catch (error) { status.textContent = error.message; }
    finally { update(); }
  });

  const localMidi = get("[data-local-midi]");
  get("[data-browse]").addEventListener("click", () => localMidi.click());
  localMidi.addEventListener("change", () => {
    const file = localMidi.files[0];
    localMidi.value = "";
    if (!file) return;
    dialog.close();
    importMidi(file.name, file);
  });
  dialog.addEventListener("close", () => {
    if (dialog.returnValue === "open" && files.value) importMidi(files.value);
  });

  async function importMidi(filename, file) {
    const version = ++pending;
    loading = true;
    update();
    stop();
    status.textContent = "Validating " + filename + "…";
    try {
      const brief = subjectBrief();
      if (file && (!filename.toLowerCase().endsWith(".mid") || file.size > 128 * 1024)) {
        throw new Error("Choose a .mid file up to 128 KiB.");
      }
      const payload = file ? {midi:[...new Uint8Array(await file.arrayBuffer())]} : {};
      const result = await requestSubject(file ? "upload" : "import", {...brief, filename, ...payload});
      if (version !== pending) return;
      const {detail, ...identifier} = result;
      show(detail, identifier);
      status.textContent = filename + " is ready to preview.";
    } catch (error) {
      if (version === pending) status.textContent = error.message;
    } finally {
      loading = false;
      update();
    }
  }

  select.addEventListener("click", async () => {
    if (!current) return;
    const choice = current;
    const briefVersion = previewVersion;
    loading = true;
    update();
    try {
      const context = subjectBrief();
      const identifier = choice.identifier.subject_choice
        ? await requestSubject("select", {...context, ...choice.identifier})
        : await requestSubject("select_import", {...context, ...choice.identifier});
      if (briefVersion !== previewVersion || choice !== current) return;
      applySubjectSelection(identifier);
      status.textContent = identifier.filename + " selected in the Brief.";
    } catch (error) { status.textContent = error.message; }
    finally { loading = false; update(); }
  });

  musicxml.addEventListener("click", async () => {
    if (!current) return;
    const choice = current;
    const {subject_choice: library, import_token: token} = choice.identifier;
    musicxml.disabled = true;
    status.textContent = "Writing MusicXML…";
    try {
      const result = await requestSubject("musicxml", library ? {...library} : {import_token: token});
      status.textContent = "Opened " + result.path;
    } catch (error) { status.textContent = error.message; }
    finally { update(); }
  });

  function stop() {
    clearTimeout(timer);
    for (const oscillator of playing) oscillator.disconnect();
    playing = [];
    play.textContent = "▶ Play";
    if (status.textContent === "Playing subject") status.textContent = "";
  }

  play.addEventListener("click", async () => {
    if (playing.length) { stop(); status.textContent = ""; return; }
    if (!current) return;
    const choice = current;
    try {
      audio ||= new AudioContext();
      await audio.resume();
      if (choice !== current || panel.hidden) return;
      let at = audio.currentTime + .04;
      const secondsPerBeat = 60 / 100;
      playing = choice.detail.notes.map((midi, i) => {
        const duration = choice.detail.beats[i] * secondsPerBeat;
        const oscillator = audio.createOscillator(), gain = audio.createGain();
        oscillator.type = "triangle";
        oscillator.frequency.value = 440 * 2 ** ((midi - 69) / 12);
        gain.gain.setValueAtTime(.001, at);
        gain.gain.linearRampToValueAtTime(.16, at + .008);
        gain.gain.exponentialRampToValueAtTime(.001, at + duration);
        oscillator.connect(gain);
        gain.connect(audio.destination);
        oscillator.onended = () => gain.disconnect();
        oscillator.start(at);
        oscillator.stop(at + duration);
        at += duration;
        return oscillator;
      });
      play.textContent = "■ Stop";
      status.textContent = "Playing subject";
      timer = setTimeout(() => { stop(); status.textContent = ""; }, (at - audio.currentTime) * 1000);
    } catch (error) { stop(); status.textContent = error.message; }
  });

  new ResizeObserver(notes).observe(details);
  return {open, stop, update};
})();
