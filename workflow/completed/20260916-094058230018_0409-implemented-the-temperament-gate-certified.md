## 2026-09-16 (09:40) — #0409 implemented: the temperament gate certified the mix and called a coin flip a verdict; every voice is bent

Finding #0409 (implemented; the consort branch's copy of this defect, landed on master first, so this
fix is folded into it) and #0412 (open, operator ruling).

The report was "some voices of a tempered render are not in Werckmeister III and the gate does not
notice because it measures the mix". The first half is REFUTED; the second is the defect, and it has
two parts.

ROOT. The render tempers every voice. Proved three ways: the generated project carries exact wheel
events on every channel (220/91/218 for 241/108/228 notes; e0 60 43 = +11.72 c = the declared C); three
CLONED harpsichord instances on channels 0/1/2 read 1.21 and 2.39 c from W3 vs 3.18/3.04 from equal;
and a paired A/B (same stem rendered once with W3, once with an equal .scl via --reaper-config) moves
the per-pitch-class readings along the declared offsets: harpsichord bass r=0.73 slope 0.82, VPO flute
r=0.79 slope 0.42 (null predicts r=0).

The gate was wrong twice: (1) it read the MIX, an average; (2) is_tempered was a bare
rms_tempered < rms_equal, so a reading with no power got a verdict -- harpsichord bass "EQUAL" on
5.04 vs 4.55, bassoon "PASS" on 5.69 vs 6.18 with B 10 c off. The hypotheses sit only 3.97 c apart.

What defeats the READING is the samples: every VPO patch sets pitch_random=12 (a +/-12 c random detune
per note) + per-region tune= on susvib sets; the VCSL harpsichord's deep bass is a hand-tuned real
instrument. No VCSL patch declares pitch_random. Synthetic bass-register control reads W3 to <0.1 c, so
the arithmetic is not at fault.

FIX (falsifier only; no render/MIDI change). recording_pitch.py (the per-note FFT, split out for M008)
+ temperament_measure: voice_notes/measure_voices (one reading per voice from the same recording),
TemperamentReading.separation_cents + is_decisive (the data must sit closer to the winner than the
hypotheses sit apart) + verdict IN / EQUAL / UNDECIDED. reaper_render refuses unless every voice is
decisive AND tempered, naming voice numbers (--voice N says N). measure_temperament.py: per voice +
--voice N. Fixtures: two-voice must-reject (mix IN, bass carries no bend -> refused), undecided
must-reject (detuned 2x the separation: tempered fits better, still UNDECIDED), holds, bass control.
28 targeted tests green; lawcheck clean; M008 counted directly 54/80 and 57/80.

CONFIRMED, one render per consort (before = mix gate, after = per voice):
- invention C/1000 harpsichord: 1.94 vs 4.51 passed -> v1 2.10 vs 3.63, v2 2.72 vs 3.74: PASSES.
- sinfonia C/1000 harpsichord3: 1.49 vs 3.16 passed -> v1 1.21/3.18 IN, v2 2.39/3.04 IN,
  v3 6.22/6.02 UNDECIDED: refuses.
- sinfonia C/1000 sinfonia_trio: 3.03 vs 3.26 passed -> v1 3.74/3.30 EQUAL, v2 7.16/6.98 UNDECIDED,
  v3 5.69/6.18 UNDECIDED: refuses.

CONSEQUENCE: sinfonia_trio, harpsichord3, flute_harpsichord and every string/wind consort now refuse at
the gate. The audio is very probably in temperament but cannot be shown. #0412 carries the three routes
(probe signal / de-randomised patches / accept uncertified) for the operator. Earlier auditions:
#0382's sinfonia_trio "in temperament" row is withdrawn (a coin flip); the bends did reach, so those
auditions were most likely tempered, just never proven. No deliveries to d:\downloads.

Docs: performance_render_model.md S9 item 3, render_mix.md S3, runbook S3, publisher readme S5 +
tables, dated corrections in #0366, #0382, #0346 and consort_hand_binding.md; weaver_algorithm.md S12's
note on the anchors' FLACs (re-renderable, but a sinfonia_trio render refuses to certify until #0412).
