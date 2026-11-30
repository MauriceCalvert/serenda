"use strict";

// Piano roll and offline synthesizer adapted from the lab.
const state = {notes:[], noteMeta:{}, scheduled:[], playing:false, preparing:false, durSec:0};
function movementTitle(genre) {
  return genre.replaceAll("_", " ").replace(/^./, letter => letter.toUpperCase());
}
function bpm() { return state.noteMeta.tempo_bpm || 96; }
const NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"];
const WHITE_PCS = [0, 2, 4, 5, 7, 9, 11];
function drawRoll(posSec) {
  const cv = $("roll"); const ctx = cv.getContext("2d");
  const W = cv.clientWidth, H = cv.clientHeight || 300;
  cv.width = W * devicePixelRatio; cv.height = H * devicePixelRatio;
  ctx.scale(devicePixelRatio, devicePixelRatio);
  ctx.clearRect(0, 0, W, H);
  if (!state.notes || !state.notes.length) return;
  let maxOff = 0, lo = 127, hi = 0;
  for (const n of state.notes) {
    maxOff = Math.max(maxOff, n.offset + n.duration);
    lo = Math.min(lo, n.midi); hi = Math.max(hi, n.midi);
  }
  maxOff = Math.max(maxOff, state.noteMeta.assembly
    ? state.durSec : state.noteMeta.total_bars * state.noteMeta.metre[0] / state.noteMeta.metre[1]);
  lo = Math.max(0, lo - 2); hi += 2;
  // GUT: left gutter for pitch labels. RPAD: right margin so a note ending at
  // maxOff lands inside the canvas instead of flush on the W boundary (where
  // cv.width = W*devicePixelRatio truncation would clip its final column).
  const GUT = Number.parseFloat(getComputedStyle(cv).getPropertyValue("--roll-gutter"));
  const RPAD = 12, PW = W - GUT - RPAD;
  const sx = o => o / maxOff * PW;
  const x = o => GUT + sx(o);
  const y = m => H - (m - lo) / (hi - lo) * H;
  const rowH = H / (hi - lo);
  ctx.font = "10px Segoe UI, sans-serif";
  ctx.textBaseline = "middle";
  for (let m = lo; m <= hi; m++) {
    const pc = m % 12, yy = y(m);
    if (pc === 0) {
      ctx.strokeStyle = "#e0ddd2";
      ctx.beginPath(); ctx.moveTo(GUT, yy); ctx.lineTo(W - RPAD, yy); ctx.stroke();
    }
    if (WHITE_PCS.includes(pc) && (rowH >= 11 || pc === 0)) {
      ctx.fillStyle = "#807d75";
      ctx.fillText(NOTE_NAMES[pc] + (Math.floor(m / 12) - 1), 2, yy);
    }
  }
  ctx.strokeStyle = "#eceae4";
  if (state.noteMeta.assembly) {
    for (const movement of state.noteMeta.movements) {
      const left = x(movement.start);
      ctx.beginPath(); ctx.moveTo(left, 0); ctx.lineTo(left, H); ctx.stroke();
      ctx.fillStyle = "#48554a";
      ctx.fillText(movementTitle(movement.genre), left + 4, 11);
    }
  } else {
    const barW = state.noteMeta.metre[0] / state.noteMeta.metre[1];
    for (let b = 1; b * barW < maxOff; b++) {
      ctx.beginPath(); ctx.moveTo(x(b * barW), 0); ctx.lineTo(x(b * barW), H); ctx.stroke();
    }
  }
  const colors = ["#1d9e75", "#7f77dd", "#d85a30"];
  const noteH = Math.max(3, Math.min(16, rowH - 1));
  for (const n of state.notes) {
    ctx.fillStyle = colors[n.track % colors.length];
    ctx.fillRect(x(n.offset), y(n.midi) - noteH / 2, Math.max(2, sx(n.duration)), noteH);
  }
  if (!state.noteMeta.assembly) {
    const barWidth = state.noteMeta.metre[0] / state.noteMeta.metre[1];
    for (let bar = 10; bar <= state.noteMeta.total_bars; bar += 10) {
      const label = String(bar);
      const width = ctx.measureText(label).width;
      const left = Math.min(x((bar - 1) * barWidth) + 3, W - width - 3);
      ctx.fillStyle = "#f4f4eb";
      ctx.fillRect(left - 1, 2, width + 2, 14);
      ctx.fillStyle = "#48554a";
      ctx.fillText(label, left, 9);
    }
  }
  if (posSec > 0) {
    const o = state.noteMeta.assembly ? posSec : posSec / (4 * 60 / bpm());
    ctx.strokeStyle = "#d85a30"; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.moveTo(x(o), 0); ctx.lineTo(x(o), H); ctx.stroke();
  }
}
function setRoll(result) {
  stopPlayback();
  state.notes = result?.notes ?? [];
  state.midiNotes = result?.midi_notes ?? [];
  state.noteMeta = result ?? {};
  state.previewAudio = null;
  state.durSec = state.midiNotes.reduce((end, note) => Math.max(end, note.start + note.length), result?.seconds ?? 0);
  $("seek").value = 0;
  $("position").removeAttribute("title");
  updatePosition(0);
  if (!$("piano-panel").hidden) drawRoll(0);
}
function outputContextTime(audio) {
  // currentTime is the rendering clock. The output timestamp tracks samples at the device.
  const rendered = audio.currentTime;
  const stamp = audio.getOutputTimestamp?.();
  if (Number.isFinite(stamp?.contextTime) && stamp.performanceTime > 0) {
    const elapsed = (performance.now() - stamp.performanceTime) / 1000;
    return Math.max(0, Math.min(rendered, stamp.contextTime + elapsed));
  }
  const latency = (audio.baseLatency ?? 0) + (audio.outputLatency ?? 0);
  return Math.max(0, rendered - latency);
}

function currentPosition() {
  if (state.playing) return state.startPos + Math.max(0, outputContextTime(state.audio) - state.startCtx);
  return Number($("seek").value) * state.durSec;
}
function updatePosition(pos) {
  const mode = state.noteMeta.humanised ? "Humanised" : "Mechanical";
  $("position").textContent = state.notes.length ? formatTime(pos) + " / " + formatTime(state.durSec) + " · " + mode : "";
}
function stopPlayback() {
  if (state.playing) {
    const pos = Math.min(currentPosition(), state.durSec);
    $("seek").value = pos / state.durSec;
    updatePosition(pos);
    if (!$("piano-panel").hidden) drawRoll(pos);
  }
  state.playing = state.preparing = false;
  state.playbackVersion = (state.playbackVersion || 0) + 1;
  cancelAnimationFrame(state.raf);
  clearInterval(state.preparationTimer);
  for (const oscillator of state.scheduled) oscillator.stop();
  state.scheduled = [];
  $("roll-play").textContent = "Play";
  showJobProgress("audition", null);
  updatePlaybackControls();
}
async function preparePerformanceAudio(ac, id, rendered, onProgress) {
  if (!rendered) await api("/audition", {run:id});
  while (!rendered) {
    const progress = await api("/" + id + "/audition");
    if (run === id && state.preparing && !busy && progress.status === null && progress.log)
      message(progressWithoutTraceback(progress.log), false);
    onProgress(progress.render);
    if (progress.status !== null) {
      if (progress.status !== 0) {
        throw Object.assign(new Error("REAPER could not prepare the preview."), {progress});
      }
      onProgress({stage:"finalising"});
      break;
    }
    await new Promise(resolve => setTimeout(resolve, 350));
  }
  const response = await fetch("/" + id + "/audition-audio");
  if (!response.ok) throw new Error("The REAPER preview audio is unavailable.");
  return {buffer:await ac.decodeAudioData(await response.arrayBuffer()), gain:1};
}

async function playRoll(from) {
  if (!state.notes.length || state.preparing) return;
  stopPlayback();
  const version = state.playbackVersion;
  state.preparing = true;
  updatePlaybackControls();
  const stage = state.noteMeta.humanised ? (state.noteMeta.rendered ? "loading" : "preparing") : "samples";
  showJobProgress("audition", {stage:state.previewAudio ? "loading" : stage});
  state.preparationTimer = setInterval(() => showJobProgress("audition"), 350);
  let start, playbackEnd;
  try {
    const ac = state.audio ||= new AudioContext();
    await ac.resume();
    if (version !== state.playbackVersion) return;
    const id = run;
    const request = state.previewAudio ||= state.noteMeta.humanised ? preparePerformanceAudio(
      ac, id, state.noteMeta.rendered, update => {
        if (run === id && state.preparing && state.previewAudio === request) {
          showJobProgress("audition", update ?? undefined);
        }
      }
    ) : preparePreviewAudio({
      end:state.durSec, instruments:state.noteMeta.instruments, notes:state.midiNotes,
      levels:state.noteMeta.levels, controls:state.noteMeta.controls,
      target:state.noteMeta.render_lufs ?? -23
    });
    request.catch(() => { if (state.previewAudio === request) state.previewAudio = null; });
    const preview = await request;
    if (version !== state.playbackVersion) return;
    clearInterval(state.preparationTimer);
    showJobProgress("audition", null);
    start = ac.currentTime + .08;
    playbackEnd = preview.buffer.duration;
    const source = ac.createBufferSource(), gain = ac.createGain();
    source.buffer = preview.buffer;
    gain.gain.value = preview.gain;
    source.connect(gain); gain.connect(ac.destination);
    source.start(start, from);
    state.scheduled.push(source);
    $("position").title = state.noteMeta.humanised ? "REAPER performance audio" :
      "Mechanical MIDI preview: " + preview.lufs.toFixed(1) + " LUFS";
  } catch (error) {
    if (version === state.playbackVersion) {
      $("position").title = showDiagnostic("audition", error, error.progress || {});
      stopPlayback();
    }
    return;
  }
  Object.assign(state,{preparing:false,playing:true,startCtx:start,startPos:from});
  $("roll-play").textContent = "Pause";
  updatePlaybackControls();
  function tick() {
    const elapsed = currentPosition();
    if (elapsed >= playbackEnd) {
      stopPlayback();
      $("seek").value = 0; drawRoll(0);
      updatePosition(0);
      return;
    }
    const pos = Math.min(elapsed, state.durSec);
    $("seek").value = pos/state.durSec;
    updatePosition(pos);
    drawRoll(pos);
    state.raf = requestAnimationFrame(tick);
  }
  tick();
}
document.getElementById("roll-play").onclick = () => state.playing ? stopPlayback() : playRoll(currentPosition());
document.getElementById("seek").oninput = () => {
  const pos = Number($("seek").value) * state.durSec;
  if (state.playing) playRoll(pos);
  else {
    updatePosition(pos);
    drawRoll(pos);
  }
};
