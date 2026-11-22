"use strict";

const packRequests = new Map();
const decodedSamples = new WeakMap();

function loadPreviewPack(stem) {
  if (stem === "organ_two_manual") stem = "organ";
  if (!packRequests.has(stem)) {
    const request = api("/preview-pack", {instrument:stem});
    packRequests.set(stem, request);
    request.catch(() => packRequests.delete(stem));
  }
  return packRequests.get(stem);
}

function decodedSample(ac, blob) {
  if (!decodedSamples.has(ac)) decodedSamples.set(ac, new Map());
  const samples = decodedSamples.get(ac);
  if (!samples.has(blob)) {
    const decoded = fetch("/preview-wave/" + blob, {cache:"no-store"}).then(reply => {
      if (!reply.ok) throw new Error("A cached sample is missing or damaged.");
      return reply.arrayBuffer();
    }).then(bytes => ac.decodeAudioData(bytes));
    samples.set(blob, decoded);
    decoded.catch(() => samples.delete(blob));
  }
  return samples.get(blob);
}

const sustainedLoops = new WeakMap();
function sustainLoop(ac, original) {
  if (sustainedLoops.has(original)) return sustainedLoops.get(original);
  const rate = original.sampleRate;
  const loopStart = Math.floor(rate * Math.min(1, original.duration / 3));
  const end = Math.floor(rate * Math.min(3, original.duration * .7));
  const blend = Math.min(Math.floor(rate * .04), loopStart);
  const loop = ac.createBuffer(original.numberOfChannels, end, rate);
  for (let channel = 0; channel < original.numberOfChannels; channel++) {
    const samples = original.getChannelData(channel);
    const repeat = loop.getChannelData(channel);
    repeat.set(samples.subarray(0, end));
    for (let i = 0; i < blend; i++) {
      const mix = (i + 1) / blend;
      repeat[end - blend + i] = (1 - mix) * repeat[end - blend + i] + mix * samples[loopStart - blend + i];
    }
  }
  const sustain = {buffer:loop, start:loopStart / rate, end:end / rate};
  sustainedLoops.set(original, sustain);
  return sustain;
}

function regionDistance(region, {midi, velocity}) {
  const outside = Math.max(region.low - midi, midi - region.high, 0);
  const dynamic = Math.max(region.velocity_low - velocity, velocity - region.velocity_high, 0);
  return outside * 16384 + dynamic * 128 + Math.abs(region.pitch - midi);
}

function noteGain(note, region) {
  return .38 * (note.velocity / 100) ** .35 * 10 ** (region.db / 20);
}

function sampleLevel(buffer, region) {
  const start = Math.min(Math.floor(region.offset * buffer.sampleRate), Math.floor(buffer.length / 2));
  const end = Math.min(buffer.length, start + Math.ceil(buffer.sampleRate / 4));
  let energy = 0, peak = 0;
  for (let channel = 0; channel < buffer.numberOfChannels; channel++) {
    const samples = buffer.getChannelData(channel);
    for (let i = start; i < samples.length; i++) {
      peak = Math.max(peak, Math.abs(samples[i]));
      if (i < end) energy += samples[i] ** 2;
    }
  }
  return {rms:Math.sqrt(energy / ((end - start) * buffer.numberOfChannels)), peak};
}

function previewTrim(notes, nearest, buffers) {
  const levels = new Map();
  const rms = [];
  let peak = 0;
  for (const note of notes) {
    const region = nearest(note);
    if (!levels.has(region)) levels.set(region, sampleLevel(buffers.get(region.blob), region));
    const level = levels.get(region), gain = noteGain(note, region);
    if (level.rms > 0) rms.push(level.rms * gain);
    peak = Math.max(peak, level.peak * gain);
  }
  if (!rms.length) return 1;
  rms.sort((a, b) => a - b);
  // Set the typical note to -24 dBFS before the master, with -9 dBFS peak headroom per part.
  return Math.min(10 ** (-24 / 20) / rms[Math.floor(rms.length / 2)], 10 ** (-9 / 20) / peak);
}

async function previewPlayer(ac, destination, stem, notes) {
  const regions = await loadPreviewPack(stem);
  const nearest = note => regions.reduce((best, row) =>
    regionDistance(row, note) < regionDistance(best, note) ? row : best);
  const needed = new Set(notes.map(note => nearest(note).blob));
  let buffers;
  try {
    buffers = new Map(await Promise.all([...needed].map(async blob => [blob, await decodedSample(ac, blob)])));
  } catch {
    packRequests.delete(stem);
    throw new Error(stem.replaceAll("_", " ") + " samples could not be read. Check the sample cache and your connection.");
  }
  const trim = previewTrim(notes, nearest, buffers);
  return (note, when, duration) => {
    const region = nearest(note);
    const source = ac.createBufferSource(), gain = ac.createGain();
    const buffer = buffers.get(region.blob);
    let playbackBuffer = buffer;
    source.playbackRate.value = 2 ** ((note.midi - region.pitch + region.tune / 100) / 12);
    const offset = Math.min(region.offset, buffer.duration / 2);
    if (!["harpsichord", "harpsichord_lute", "clavichord", "piano", "harp"].includes(stem) &&
        duration * source.playbackRate.value > buffer.duration * .7) {
      const sustain = sustainLoop(ac, buffer);
      playbackBuffer = sustain.buffer;
      source.loop = true;
      source.loopStart = sustain.start;
      source.loopEnd = sustain.end;
    }
    source.buffer = playbackBuffer;
    const release = stem === "flute_concert" ? .035 : .07;
    const amplitude = trim * noteGain(note, region);
    gain.gain.setValueAtTime(0, when);
    gain.gain.linearRampToValueAtTime(amplitude, when + Math.min(.004, duration));
    gain.gain.setTargetAtTime(0, when + duration, release);
    source.connect(gain); gain.connect(destination);
    source.start(when, offset); source.stop(when + duration + release * 5);
    return source;
  };
}

function previewLabel(stem) {
  if (stem === "organ_two_manual") return "Organ";
  return stem.replaceAll("_", " ").replace(/^./, letter => letter.toUpperCase());
}

async function previewPlayers(ac, destination, instruments, notes) {
  return Promise.all(instruments.map((stem, track) => {
    const played = notes.filter(note => note.track === track);
    return played.length ? previewPlayer(ac, destination, stem, played) : null;
  }));
}
