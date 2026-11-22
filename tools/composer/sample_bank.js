"use strict";

const previewLabels = Object.freeze({harpsichord:"Harpsichord", flute_concert:"Flute", organ:"Organ", organ_two_manual:"Organ"});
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

async function previewPlayer(ac, destination, stem, notes) {
  const regions = await loadPreviewPack(stem);
  const nearest = pitch => regions.reduce((best, row) =>
    Math.abs(row.pitch - pitch) < Math.abs(best.pitch - pitch) ? row : best);
  const needed = new Set(notes.map(note => nearest(note.midi).blob));
  let buffers;
  try {
    buffers = new Map(await Promise.all([...needed].map(async blob => [blob, await decodedSample(ac, blob)])));
  } catch {
    packRequests.delete(stem);
    throw new Error(previewLabels[stem] + " samples could not be read. Check the sample cache and your connection.");
  }
  return (note, when, duration) => {
    const region = nearest(note.midi);
    const source = ac.createBufferSource(), gain = ac.createGain();
    source.buffer = buffers.get(region.blob);
    source.playbackRate.value = 2 ** ((note.midi - region.pitch) / 12);
    if (stem !== "harpsichord" && duration * source.playbackRate.value > source.buffer.duration * .7) {
      const sustain = sustainLoop(ac, source.buffer);
      source.buffer = sustain.buffer;
      source.loop = true;
      source.loopStart = sustain.start;
      source.loopEnd = sustain.end;
    }
    const release = stem === "flute_concert" ? .035 : .07;
    const amplitude = .55 * (note.velocity / 100) ** .35;
    gain.gain.setValueAtTime(0, when);
    gain.gain.linearRampToValueAtTime(amplitude, when + Math.min(.004, duration));
    gain.gain.setTargetAtTime(0, when + duration, release);
    source.connect(gain); gain.connect(destination);
    source.start(when); source.stop(when + duration + release * 5);
    return source;
  };
}

class UnsupportedPreviewInstrument extends Error {}

async function previewPlayers(ac, destination, instruments, notes) {
  for (const {track} of notes) {
    const stem = instruments[track];
    if (!Object.hasOwn(previewLabels, stem)) {
      throw new UnsupportedPreviewInstrument("No piano-roll pack is available for " + (stem || "part " + (track + 1)) +
        ". Choose a consort with supported preview instruments and compose again.");
    }
  }
  return Promise.all(instruments.map((stem, track) => {
    const played = notes.filter(note => note.track === track);
    return played.length ? previewPlayer(ac, destination, stem, played) : null;
  }));
}
