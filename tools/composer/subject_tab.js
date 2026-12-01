"use strict";

const subjectBrowser = (() => {
  const panel = document.getElementById("subject-panel");
  const get = selector => panel.querySelector(selector);
  const tree = get("[data-tree]"), details = get("[data-details]");
  const play = get("[data-play]"), musicxml = get("[data-musicxml]"), select = get("[data-select]"), custom = get("[data-custom]");
  const status = get("[data-status]"), dialog = get("dialog"), files = get("#subject-source");
  const pitchNames = ["C","C♯","D","E♭","E","F","F♯","G","G♯","A","B♭","B"];
  let current, audio, timer, pending = 0, loading = false, libraryModel = null, listed = false, playing = [];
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

  // The metres a library subject is valid in (the rows of one id share them), or its own frame's for an import.
  function validMetres(identifier) {
    const choice = identifier.subject_choice;
    const row = choice && rows.find(r => r.stem === choice.stem && r.frame === choice.frame);
    return row ? row.metres.join(" · ") : "—";
  }

  function update() {
    const compatible = defaults?.form === "imitative";
    custom.disabled = busy || loading || !compatible;
    if (!panel.hidden && libraryModel !== libraryContext()) loadFrames();
    if (rows.length && briefView() !== shownMetre) tableRows();
    select.disabled = busy || loading || checkingMetre || !current;
    play.disabled = loading || !current;
    musicxml.disabled = loading || !current;
  }

  function show(detail, identifier, button = null) {
    stop();
    tree.querySelector('[aria-pressed="true"]')?.setAttribute("aria-pressed", "false");
    if (button?.isConnected) button.setAttribute("aria-pressed", "true");
    current = {detail, identifier};
    if (!button?.isConnected && rows.length) tableRows();
    get("[data-name]").textContent = identifier.filename || detail.stem;
    const frame = detail.frame;
    get("[data-frame]").textContent = [
      frame.metre.join("/"), frame.bars + (frame.bars === 1 ? " bar" : " bars"),
      frame.voice_count + " voices", frame.harmonic_rhythm.replaceAll("_", " ")
    ].join(" · ");
    const facts = node("dl", "");
    for (const [label, value] of [
      ["Key", detail.key], ["Valid in", validMetres(identifier)], ["Seed", detail.seed], ["Subject notes", detail.notes.length],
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


  const columns = [
    ["Mode", "Maj means major (C in the filename). Min means minor (A in the filename)."],
    ["Sub", "Number of notes in the subject, the tune the voices imitate."],
    ["CS", "Number of notes in the first countersubject, the line accompanying the subject. Zero means absent."],
    ["CS2", "Number of notes in the second countersubject. Zero means absent."],
    ["Str", "Number of certified direct and mirror stretto offsets. Stretto overlaps entries of the subject."],
    ["Inv", "Number of certified distances at which the voices can exchange registers. See the details for the distances."],
    ["Dev", "Number of distinct clean devices in the subject's audition."],
    ["Shape", "The line's contour: rising, falling, arch (one peak inside), valley (one dip inside), zigzag (three or more turns), meander (no clear direction) or level (a range of two steps or less)."],
    ["Start", "How the line opens: repeat (the first note again), step, third or leap (a fourth or more)."],
    ["Range", "Lowest to highest note: narrow (up to 4 steps), medium (5 to 7) or wide (8 or more)."],
  ];
  const librarySettings = "serenda.composer.subject-library";
  let rows = [], filters = columns.map(() => ""), sortColumn = 0, sortDirection = 1, shownMetre = "";
  // A library frame is named for its metre ("4-4_1bar_..."): the list holds only the Brief's time signature.
  const briefMetre = () => document.getElementById("metre").value;
  // The Brief's mode too, once its key is set: a subject of the other mode would change the Mode tweak.
  const briefMode = () => document.getElementById("key").value === "auto" ? "" : document.getElementById("mode").value;
  const briefView = () => briefMetre() + "|" + briefMode();
  // On auto the Brief's own menu says which time signatures the form can compose in: a subject in any other has no chance.
  const menuMetres = () => [...document.getElementById("metre").options].map(option => option.value).filter(Boolean);
  const metreFits = row => {
    const metre = row.frame.split("_")[0].replace("-", "/");
    return /^\d+\/\d+$/.test(briefMetre()) ? metre === briefMetre() : !menuMetres().length || menuMetres().includes(metre);
  };
  const inMetre = row => metreFits(row)
    && (briefMode() === "" || row.values[0] === (briefMode() === "minor" ? "Min" : "Maj"));

  function saveLibrarySettings() {
    localStorage.setItem(librarySettings, JSON.stringify({filters, sortColumn, sortDirection}));
  }

  function restoreLibrarySettings() {
    let stored;
    try { stored = JSON.parse(localStorage.getItem(librarySettings) || "null"); }
    catch (error) { if (!(error instanceof SyntaxError)) throw error; }
    if (!stored) return;
    if (stored.sortColumn === -1 || (Number.isInteger(stored.sortColumn) && columns[stored.sortColumn]))
      sortColumn = stored.sortColumn;
    sortDirection = stored.sortDirection === -1 ? -1 : 1;
    if (!Array.isArray(stored.filters)) return;
    let compatible = rows;
    filters = columns.map((_, i) => {
      const wanted = stored.filters[i];
      const found = compatible.filter(row => String(row.values[i]) === wanted);
      if (!found.length) return "";
      compatible = found;
      return wanted;
    });
  }

  function sortHeading(label, description, index) {
    const heading = node("th", "");
    heading.scope = "col";
    const sorted = index === sortColumn;
    heading.setAttribute("aria-sort", !sorted ? "none" : sortDirection === 1 ? "ascending" : "descending");
    const button = node("button", label + (sorted ? sortDirection === 1 ? " ↑" : " ↓" : ""));
    help(button, description + " Click to sort. Click the same heading again to reverse.");
    button.onclick = () => {
      sortDirection = sorted ? -sortDirection : 1;
      sortColumn = index;
      saveLibrarySettings();
      tableRows();
      tree.querySelectorAll("th button")[index + 1].focus();
    };
    heading.append(button);
    return heading;
  }

  function tableRows() {
    const layout = node("table", "");
    layout.setAttribute("aria-label", "Subject library");
    const header = layout.createTHead(), titles = header.insertRow(), menus = header.insertRow();
    titles.append(sortHeading("Subject name", "Sort by the library name.", -1));
    menus.insertCell();
    shownMetre = briefView();
    const matches = (row, skip = -1) => inMetre(row) && filters.every((value, i) =>
      i === skip || value === "" || value === String(row.values[i]));
    const compare = (a, b) => typeof a === "number" && typeof b === "number" ? a - b : natural(String(a), String(b));
    // A filter value the Brief's metre leaves no row for (a saved Sub of 8, say) is dropped, never left to empty the list.
    filters.forEach((value, i) => {
      if (value !== "" && !rows.some(row => matches(row, i) && String(row.values[i]) === value)) filters[i] = "";
    });
    columns.forEach(([label, description], i) => {
      titles.append(sortHeading(label, description, i));
      const menu = node("select", "");
      menu.setAttribute("aria-label", "Filter " + label);
      menu.add(new Option("All", ""));
      const available = [...new Set(rows.filter(row => matches(row, i)).map(row => row.values[i]))].sort(compare);
      for (const value of available) menu.add(new Option(value, value));
      menu.value = filters[i];
      help(menu, description + " Only values compatible with the other filters appear. Choose All to clear this filter.");
      menu.onchange = () => {
        filters[i] = menu.value;
        saveLibrarySettings();
        tableRows();
        tree.querySelectorAll("select")[i].focus();
      };
      const cell = node("td", "");
      cell.append(menu);
      menus.append(cell);
    });
    const sortValue = row => sortColumn === -1 ? row.stem : row.values[sortColumn];
    const visible = rows.filter(row => matches(row)).sort((a, b) =>
      sortDirection * compare(sortValue(a), sortValue(b)) || natural(a.stem, b.stem));
    const body = layout.createTBody();
    for (const {frame, stem, values} of visible) {
      const row = body.insertRow();
      row.tabIndex = 0;
      row.setAttribute("aria-pressed", String(current?.identifier.subject_choice?.stem === stem));
      row.setAttribute("aria-label", "Preview " + stem);
      help(row, "Open " + stem + " for " + frame.replaceAll("_", " ") + " to see its notes and certified devices. Enter or Space also opens the row. Double-click plays it.");
      row.onclick = () => loadDetail(frame, stem, row);
      // Double-click opens the row and plays it: the two clicks have already opened it, so wait for the detail.
      row.ondblclick = async () => {
        await loadDetail(frame, stem, row);
        if (current?.identifier.subject_choice?.stem === stem && !play.disabled && !playing.length) play.click();
      };
      row.onkeydown = event => {
        if (event.key === "Enter" || event.key === " ") { event.preventDefault(); row.click(); }
      };
      row.append(node("td", stem));
      for (const value of values) row.append(node("td", value));
    }
    // A frame-listing Brief (libraryModel set) with no row at all has no subject library for its metre and voice count.
    get("[data-library-progress]").hidden = listed;
    get("[data-library-count]").textContent = !listed && !rows.length ? "Loading subjects…" : listed && !rows.length && defaults?.subject_frame_rows
      ? "No " + defaults.voice_count + "-voice subjects exist for " + briefMetre() + ". Choose another metre."
      : visible.length + " of " + rows.filter(inMetre).length + " subjects";
    tree.replaceChildren(layout);
  }

  async function restore(selection) {
    if (!selection) {
      ++pending;
      tree.querySelector('[aria-pressed="true"]')?.setAttribute("aria-pressed", "false");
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

  function libraryContext() {
    // The server says whether this Brief lists its own frame (a Toccata, or an imitative Brief of three lines or
    // more); the list then depends on everything that picks the frame, so a change to any of it reloads the list.
    if (!defaults?.subject_frame_rows) return "";
    return [defaults.form, defaults.selected_variant, defaults.consort, defaults.voice_count, briefMetre()].join("|");
  }

  async function loadFrames() {
    const model = libraryContext();
    if (libraryModel === model) { notes(); return; }
    libraryModel = model;
    rows = [];
    listed = false;
    tableRows();
    try {
      const result = await requestSubject("library", model ? subjectBrief() : {});
      if (libraryModel !== model) return;
      // One row per (subject, metre): the server reads each metre's counts, so a subject valid in several metres lists
      // under each with that metre's own columns.
      rows = result.rows.map(row => ({...row, values: [
        ...row.values, row.contour, row.opening, row.span,
      ]}));
      listed = true;
      restoreLibrarySettings();
      tableRows();
      update();
    } catch (error) {
      if (libraryModel !== model) return;
      libraryModel = null;
      get("[data-library-progress]").hidden = true;
      get("[data-library-count]").textContent = "";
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
        ? await requestSubject("select", {...context, ...choice.identifier, adopt_frame:true})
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

  window.addEventListener("DOMContentLoaded", () => {
    const clear = get("[data-clear-subject-filters]");
    help(clear, "Reset all ten filters to All while keeping the current sort order.");
    clear.onclick = () => {
      filters = columns.map(() => "");
      saveLibrarySettings();
      if (rows.length) tableRows();
    };
    help(play, "Play the selected subject by itself. Click again to stop playback.");
    help(musicxml, "Write and open the annotated score for this subject and its certified devices.");
    help(select, "Pin this subject to the Brief. Its metre and mode match the Brief's, which stay as they are; an automatic key takes the subject's. The voice configuration must match.");
    help(custom, "Import a monophonic MIDI file to preview and validate against the current Brief.");
    help(get("[data-browse]"), "Choose a single-line MIDI file from another folder.");
    help(files, "Choose from MIDI files in the imported sources folder.");
    help(get("[value=open]"), "Validate the selected MIDI against the current Brief.");
  });
  new ResizeObserver(notes).observe(details);
  return {open, stop, update};
})();
