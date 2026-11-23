"use strict";

const packRequests = new Map();
// Every preview renders at previewRate, so decoded buffers can be shared across renders.
const decodedSamples = new Map();
const decodedSampleBudget = 128 * 1024 * 1024;
let decodedSampleBytes = 0;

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
  const cached = decodedSamples.get(blob);
  if (cached) {
    decodedSamples.delete(blob);
    decodedSamples.set(blob, cached);
    return cached.request;
  }

  const entry = {bytes:0, request:null};
  entry.request = fetch("/preview-wave/" + blob).then(reply => {
    if (!reply.ok) throw new Error("A cached sample is missing or damaged.");
    return reply.arrayBuffer();
  }).then(bytes => ac.decodeAudioData(bytes)).then(buffer => {
    entry.bytes = buffer.length * buffer.numberOfChannels * Float32Array.BYTES_PER_ELEMENT;
    decodedSampleBytes += entry.bytes;
    for (const [key, candidate] of decodedSamples) {
      if (decodedSampleBytes <= decodedSampleBudget) break;
      if (!candidate.bytes) continue;
      decodedSamples.delete(key);
      decodedSampleBytes -= candidate.bytes;
    }
    return buffer;
  }, error => {
    decodedSamples.delete(blob);
    throw error;
  });
  decodedSamples.set(blob, entry);
  return entry.request;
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

const midiControllerMax = 127;
const dbGain = db => 10 ** (db / 20);

function controllerIndex(points, at) {
  let low = 0, high = points.length;
  while (low < high) {
    const mid = Math.floor((low + high) / 2);
    if (points[mid][0] <= at) low = mid + 1;
    else high = mid;
  }
  return low;
}

function modWheelGain(ac, region, points, when, end) {
  const depth = region.cc1_gain_db;
  const index = controllerIndex(points, when);
  const initial = index ? points[index - 1][1] : region.cc1_default;
  const node = new GainNode(ac, {gain:dbGain(depth * initial / midiControllerMax)});
  for (let i = index; i < points.length && points[i][0] < end; i++) {
    const [at, value] = points[i];
    node.gain.setValueAtTime(dbGain(depth * value / midiControllerMax), at);
  }
  return node;
}

async function previewPlayer(ac, destination, stem, notes, modWheel) {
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
  return (note, when, duration) => {
    const region = nearest(note);
    const source = ac.createBufferSource();
    // A source can start on the sample frame just before its first automation event.
    const gain = new GainNode(ac, {gain:0});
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
    const amplitude = .38 * (note.velocity / 100) ** .35 * dbGain(region.db);
    gain.gain.setValueAtTime(0, when);
    gain.gain.linearRampToValueAtTime(amplitude, when + Math.min(.004, duration));
    gain.gain.setTargetAtTime(0, when + duration, release);
    source.connect(gain);
    if (region.cc1_gain_db) {
      const modulation = modWheelGain(ac, region, modWheel, when, when + duration + release * 5);
      gain.connect(modulation); modulation.connect(destination);
    } else {
      gain.connect(destination);
    }
    source.start(when, offset); source.stop(when + duration + release * 5);
    return source;
  };
}

function previewLabel(stem) {
  if (stem === "organ_two_manual") return "Organ";
  return stem.replaceAll("_", " ").replace(/^./, letter => letter.toUpperCase());
}

async function previewPlayers(ac, take) {
  return Promise.all(take.instruments.map((stem, track) => {
    const played = take.notes.filter(note => note.track === track);
    if (!played.length) return null;
    const controls = take.controls?.[track];
    const seat = dbGain(take.levels?.[track] ?? 0);
    const ride = controls?.[7] ?? [];
    const bus = new GainNode(ac, {gain:ride.length ? seat * ride[0][1] / midiControllerMax : seat});
    for (const [at, value] of ride) {
      bus.gain.linearRampToValueAtTime(seat * value / midiControllerMax, at);
    }
    bus.connect(ac.destination);
    return previewPlayer(ac, bus, stem, played, controls?.[1] ?? []);
  }));
}

// BS.1770 stereo K weighting at the offline renderer's fixed sample rate.
const previewRate = 48000;
const kWeighting = [
  [[1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585]],
  [[1, -2, 1], [1, -1.99004745483398, .99007225036621]]
];

function previewLoudness(buffer) {
  const step = previewRate / 10;
  const chunks = new Float64Array(Math.floor(buffer.length / step));
  let peak = 0;
  for (let channel = 0; channel < buffer.numberOfChannels; channel++) {
    const samples = buffer.getChannelData(channel);
    const delays = kWeighting.map(() => [0, 0]);
    for (let i = 0; i < samples.length; i++) {
      let value = samples[i];
      peak = Math.max(peak, Math.abs(value));
      for (let stage = 0; stage < kWeighting.length; stage++) {
        const [b, a] = kWeighting[stage];
        const delay = delays[stage];
        const output = b[0] * value + delay[0];
        delay[0] = b[1] * value - a[1] * output + delay[1];
        delay[1] = b[2] * value - a[2] * output;
        value = output;
      }
      const index = Math.floor(i / step);
      if (index < chunks.length) chunks[index] += value * value;
    }
  }
  const absoluteGate = 10 ** ((-70 + .691) / 10);
  const blocks = [];
  for (let i = 3; i < chunks.length; i++) {
    const power = (chunks[i] + chunks[i - 1] + chunks[i - 2] + chunks[i - 3]) / (4 * step);
    if (power > absoluteGate) blocks.push(power);
  }
  if (!blocks.length) throw new Error("The sampled MIDI preview is silent.");
  const mean = values => values.reduce((sum, value) => sum + value, 0) / values.length;
  const relativeGate = mean(blocks) / 10;
  return {lufs:-.691 + 10 * Math.log10(mean(blocks.filter(power => power > relativeGate))), peak};
}

async function preparePreviewAudio(take) {
  const context = new OfflineAudioContext(2, Math.ceil((take.end + .5) * previewRate), previewRate);
  const players = await previewPlayers(context, take);
  for (const note of take.notes) {
    players[note.track](note, note.start, note.length);
  }
  const buffer = await context.startRendering();
  const {lufs, peak} = previewLoudness(buffer);
  const gain = Math.min(10 ** ((take.target - lufs) / 20), 10 ** (-2 / 20) / peak);
  return {buffer, gain, lufs:lufs + 20 * Math.log10(gain)};
}
