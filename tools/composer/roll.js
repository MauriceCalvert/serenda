"use strict";

// Piano roll and offline synthesizer adapted from the lab.
const state = {notes:[], noteMeta:{}, scheduled:[], playing:false, durSec:0};
function bpm() { return state.noteMeta.tempo_bpm || 96; }
function secAt(offsetWhole) { return offsetWhole * 4 * 60 / bpm(); }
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
  maxOff = Math.max(maxOff, state.noteMeta.total_bars * state.noteMeta.metre[0] / state.noteMeta.metre[1]);
  lo = Math.max(0, lo - 2); hi += 2;
  // GUT: left gutter for pitch labels. RPAD: right margin so a note ending at
  // maxOff lands inside the canvas instead of flush on the W boundary (where
  // cv.width = W*devicePixelRatio truncation would clip its final column).
  const GUT = 34, RPAD = 12, PW = W - GUT - RPAD;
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
  const barW = state.noteMeta.metre[0] / state.noteMeta.metre[1];
  ctx.strokeStyle = "#eceae4";
  for (let b = 1; b * barW < maxOff; b++) {
    ctx.beginPath(); ctx.moveTo(x(b * barW), 0); ctx.lineTo(x(b * barW), H); ctx.stroke();
  }
  const colors = ["#1d9e75", "#7f77dd", "#d85a30"];
  const noteH = Math.max(3, Math.min(16, rowH - 1));
  for (const n of state.notes) {
    ctx.fillStyle = colors[n.track % colors.length];
    ctx.fillRect(x(n.offset), y(n.midi) - noteH / 2, Math.max(2, sx(n.duration)), noteH);
  }
  if (posSec > 0) {
    const o = posSec / (4 * 60 / bpm());
    ctx.strokeStyle = "#d85a30"; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.moveTo(x(o), 0); ctx.lineTo(x(o), H); ctx.stroke();
  }
}
function synthNote(ac, dest, n, when) {
  const dur = Math.max(0.05, secAt(n.duration) * 0.92);
  const g = ac.createGain();
  const freq = 440 * Math.pow(2, (n.midi - 69) / 12);
  g.connect(dest);
  const peak = n.track === 0 ? 0.16 : 0.13;
  g.gain.setValueAtTime(0, when);
  g.gain.linearRampToValueAtTime(peak, when + 0.004);
  g.gain.exponentialRampToValueAtTime(peak * 0.35, when + Math.min(0.25, dur));
  g.gain.exponentialRampToValueAtTime(0.001, when + dur);
  const oscillator = ac.createOscillator();
  oscillator.setPeriodicWave(audioChain(ac).offlineWave);
  oscillator.frequency.value = freq;
  oscillator.connect(g); oscillator.start(when); oscillator.stop(when + dur + 0.05);
  state.scheduled.push(oscillator);
}
function audioChain(ac) {
  // master volume -> compressor -> speakers. Without this, two voices
  // at independent gains sum past full scale and clip (the "horrible"
  // distortion); the compressor catches remaining peaks gracefully.
  if (!state.chain || state.chain.ac !== ac) {
    const master = ac.createGain();
    master.gain.value = parseFloat(localStorage.getItem("serenda_lab_vol") || "0.5");
    const comp = ac.createDynamicsCompressor();
    comp.threshold.value = -18; comp.knee.value = 12; comp.ratio.value = 6;
    comp.attack.value = 0.003; comp.release.value = 0.25;
    master.connect(comp); comp.connect(ac.destination);
    const partials = new Float32Array([0, 1, .32, .12, .06, .025]);
    const offlineWave = ac.createPeriodicWave(new Float32Array(partials.length), partials);
    state.chain = {ac, master, offlineWave};
  }
  return state.chain;
}

async function previewInstrument(ac, destination) {
  if (typeof Soundfont === "undefined") return null;
  if (!state.instrumentRequest) {
    state.instrumentRequest = Soundfont.instrument(ac, "harpsichord", {
      soundfont: "FluidR3_GM", destination
    }).catch(() => {
      state.instrumentRequest = null;
      return null;
    });
  }
  let timer;
  const timeout = new Promise(resolve => { timer = setTimeout(() => resolve(null), 6000); });
  const instrument = await Promise.race([state.instrumentRequest, timeout]);
  clearTimeout(timer);
  return instrument;
}

function setRoll(result) {
  stopPlayback();
  state.notes = result.notes;
  state.midiNotes = result.midi_notes;
  state.noteMeta = result;
  state.durSec = Math.max(result.seconds, ...result.midi_notes.map(n => n.start + n.length));
  $("position").textContent = "0:00 / " + formatTime(state.durSec);
}
function currentPosition() {
  if (state.playing) return Math.max(0, state.startPos + state.audio.currentTime - state.startCtx);
  return Number($("seek").value) * state.durSec;
}
function stopPlayback() {
  state.playing = false;
  state.playbackVersion = (state.playbackVersion || 0) + 1;
  cancelAnimationFrame(state.raf);
  state.instrument?.stop();
  for (const oscillator of state.scheduled) oscillator.stop();
  state.scheduled = [];
  $("roll-play").textContent = "Play";
}
async function playRoll(from) {
  stopPlayback();
  if (!state.notes.length) return;
  const version = state.playbackVersion;
  const ac = state.audio ||= new AudioContext();
  await ac.resume();
  if (version !== state.playbackVersion) return;
  const chain = audioChain(ac);
  $("position").textContent = "Loading harpsichord samples…";
  const instrument = await previewInstrument(ac, chain.master);
  if (version !== state.playbackVersion) return;
  state.instrument = instrument;
  const start = ac.currentTime + .08;
  for (const note of state.midiNotes) {
    const end = note.start + note.length;
    if (end <= from) continue;
    const offset = Math.max(0, note.start-from);
    const duration = end - from - offset;
    if (instrument) {
      instrument.play(note.midi, start + offset, {duration, gain: note.track === 0 ? .9 : .75});
    } else {
      synthNote(ac, chain.master, {...note, duration:duration/secAt(1)}, start+offset);
    }
  }
  Object.assign(state,{playing:true,startCtx:start,startPos:from});
  $("roll-play").textContent = "Pause";
  function tick() {
    const pos = currentPosition();
    if (pos >= state.durSec) {
      stopPlayback();
      $("seek").value = 0; drawRoll(0);
      $("position").textContent = "0:00 / " + formatTime(state.durSec);
      return;
    }
    $("seek").value = pos/state.durSec;
    $("position").textContent = formatTime(pos) + " / " + formatTime(state.durSec);
    drawRoll(pos);
    state.raf = requestAnimationFrame(tick);
  }
  tick();
}
document.getElementById("roll-play").onclick = () => state.playing ? stopPlayback() : playRoll(currentPosition());
document.getElementById("seek").oninput = () => {
  const pos = Number($("seek").value) * state.durSec;
  if (state.playing) playRoll(pos);
  else drawRoll(pos);
};
