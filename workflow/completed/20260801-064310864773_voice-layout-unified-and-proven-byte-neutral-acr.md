## 2026-08-01 (06:43) — Voice layout unified, and proven byte-neutral across 96 composes

#0156 CLOSED, and the park is superseded by measurement rather than by permission: the
migration changes NO note, proven.

96 genre/seed pairs (all 48 presets x seeds 1000/1001), 96 identical, 0 moved -- 25,859 notes
compared as exact lists (pitch, onset, duration, voice, degree), never as fault counts. The 3
non-composing pairs failed IDENTICALLY before and after with byte-identical messages. Baseline
captured to JSON from the clean tree before editing, re-captured after, one checkout, one
interpreter. No git stash.

common/voice_layout.py is the canonical REGISTER source (top/bass/inner/other_outer/preferences
+ a named SpinFrame for the EMIT layer). The ROLE layer is built FROM it and kept distinct --
conflating the two IS the defect, so they are two objects. Every spelling the finding names is
routed onto it, and the replace(roles, walk_voice=_BASS_VOICE) hack in figuration_arpeggio
DISSOLVED: the frame already returns walk = bass at any voice count. The A007 duplicate
(vordersatz_fill / arpeggio_inner_fill) now shares one inner_fill_core.realise_inner_fill.

TWO CORRECTIONS. The design doc's claimed latent vc>=3 episode bug DOES NOT EXIST: for any dense
layout (vc-1)-lead and pair_other are the same formula, top+bass-v == 0+(vc-1)-v; they could
only differ on a sparse present-set. And entry_planner_build:283-285 LOOKS like a duplicate of
other_outer but is not -- its lead may be an INTERIOR voice, which other_outer asserts against,
so routing it through would turn a supported case into a crash.

Steps 6 and 19 deliberately not landed: both behavioural, and the vc3 held-inner config is not a
composition target under the standing 2-voice rule. The canonical source they need now exists,
so step 6 is a two-line change plus both-ways fixtures whenever the operator wants vc3.

18 new checks with 9 reject fixtures; 230 targeted checks green; lawcheck exit 0 over 41 files.
Two PRE-EXISTING M008 breaches in touched files fixed byte-neutrally and covered by the sweep.
