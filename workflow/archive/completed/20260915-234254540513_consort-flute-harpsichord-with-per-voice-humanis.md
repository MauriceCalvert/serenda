## 2026-09-15 (23:42) — consort: flute + harpsichord with per-voice humanisation

Operator ruling 2026-09-15 (sinfonia_trio is mush): build a flute + harpsichord consort with per-voice humanisation. Branch s/consort-flute-harpsichord, uncommitted. Design, predictions, outcomes, audition and balance: docs/Tier3_Design/consort_hand_binding.md.

Built:
- A consort voice may bind one keyboard hand with `actuator:`. Five load refusals, each naming the fix (mix/consort_actuators.py).
- ConsortBinding.actuators. scoring_from_consort scores a hand-bound consort voice by voice through driver_capability.hand_instrument, which keyboard_scoring now shares. Both hands ride one body.
- The draw's register gate scores the consort binding.
- Per-voice humanisation (humanisation/voice_profiles.py). Voices are grouped by profile; dynamics are fitted per group; the profiles must agree on the tempo terms. No RNG in the pass.
- Per-voice duck exemption `duck: false` (operator: "flute can't duck here").
- data/consorts/flute_harpsichord.yaml: flute exempt, hands duck -3.0 (operator: "-5dB seems like a lot"). Static seats unchanged. sinfonia.yaml default unchanged.
- render_mix.md §4.1 corrected to the code (the lead is the most recent subject entry, #0108).

Confirmed:
- invention C/1000 through harpsichord: .note/.mid/.human.mid byte-identical to the main checkout.
- Pre-change oracles for every shipped consort's scoring and mix plan.
- ~200 targeted tests green. The one failure, perf_render_phrasing_test's ducked glide check, predates this change (base eafbbbed) and is already fixed on master (33f7155e, #0382).
- lawcheck clean; M008 counts under cap.

Sinfonia C/1000 prize_C_1010_13 through flute_harpsichord:
- Weave assembled; checker 0 errors, 7 warnings (same-body crossings/unison in episodes). Predicted as errors, but they have been warnings since 2026-08-28; the stale checker docstring is corrected.
- Bob (isolated): not fit. Tonal treadmill (weave material, as in the approved trio), merged voices, octave-jumping inner tracks (consort-induced, #0400).
- Operator: "the flute is drowned out by the harpsichord".

Balance measured on unnormalised stems, LUFS-I: flute -37.3, right hand -29.7, left hand -30.5.
- The normaliser is one master LUFS-I gain, not the cause.
- Causes: uncalibrated sampler levels, with the VPO flute at default CC1 64 because no target was given; two full harpsichord tracks; the duck lowering only the flute. It is ducked 64% of its time, 1.6 dB quieter via velocity. No CC7 ride without a target.
- Candidates A/B not rendered: the duck changes need a new performance render, which was ruled out.
- Temperament: the full mix passed, but the flute and left-hand stems read equal-tempered (#0409).
- Delivered first render as a timbre reference only to d:\downloads\serenda\sinfonia_flute_harpsichord\.

Findings filed: #0400 (bound hands plan in the union band), #0401 (mixed consort engraves three unbraced staves), #0409 (consort stems render equal-tempered).
