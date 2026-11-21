"use strict";

const sampleBuffers = new Map();
let regionsRequest;

async function localHarpsichord(ac, destination, notes) {
  regionsRequest ||= fetch("/samples").then(response => response.json());
  const regions = await regionsRequest;
  if (!regions.length) return null;
  const regionAt = midi => regions.find(region => midi >= region.lokey && midi <= region.hikey)
    || (midi < regions[0].lokey ? regions[0] : regions.at(-1));
  const needed = new Set(notes.map(note => regionAt(note.midi).file));
  await Promise.all([...needed].map(async id => {
    if (!sampleBuffers.has(id)) {
      const download = fetch("/sample/"+id).then(response => {
        if (!response.ok) throw new Error("Local sample unavailable");
        return response.arrayBuffer();
      }).then(data => ac.decodeAudioData(data));
      sampleBuffers.set(id, download);
      download.catch(() => sampleBuffers.delete(id));
    }
    await sampleBuffers.get(id);
  }));
  const buffers = new Map(await Promise.all([...needed].map(async id => [id, await sampleBuffers.get(id)])));
  return {
    play(note, when, duration) {
      const region = regionAt(note.midi);
      const source = ac.createBufferSource();
      const buffer = buffers.get(region.file);
      source.buffer = buffer;
      source.playbackRate.value = 2 ** ((note.midi - region.pitch_keycenter) / 12);
      const gain = ac.createGain();
      const amplitude = .55 * 10 ** (region.db / 20) * (note.velocity / 100) ** .35;
      gain.gain.setValueAtTime(0, when);
      gain.gain.linearRampToValueAtTime(amplitude, when + Math.min(.004, duration));
      gain.gain.setTargetAtTime(0, when + duration, .07);
      source.connect(gain); gain.connect(destination);
      source.start(when, region.offset);
      source.stop(when + duration + .35);
      return source;
    }
  };
}
