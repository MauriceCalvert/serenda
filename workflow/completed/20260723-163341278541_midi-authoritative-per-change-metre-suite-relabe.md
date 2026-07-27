## 2026-07-23 (16:33) — MIDI-authoritative per-change metre + suite relabel (#0189/#0192)

Fixed the corrupt/degenerate time signatures AT SOURCE by reading the original MIDI (operator
supplied E:\Music\midi\Bach; tPiece.sourceFile maps 1:1). Stacked on the T7 branch.

ROOT CAUSE (investigation): the upstream extractor kept only the FIRST time-signature meta
event, so a pickup pieces's 1/4 anacrusis became the whole-piece metre ('degenerate_meter'),
and metre-changing pieces lost their changes. The MIDI carries the full list with tick
positions. mido is already a dependency (gestures/source/utility/readmidi.py).

- gestures/tools/bach_clean/midi_meter.py (new): time_signatures(path) -> per-change
  (onset_whole_notes, num, den) via tick/(ppq*4); movement(path) -> the <...> track-name tag.
- midi_populate.py (new): recreate tTimeSignature(piece,numerator,denominator,ONSET),
  multi-row per-change from MIDI; anchor the opening metre to onset 0; missing/::mvt/unreadable
  -> single tMeta fallback + flag bar_unreliable='fallback_meter'.
- occasion_relabel.py (new, #0192): relabel occasion='suite' pieces to their dance from the
  MIDI track name + rebuild the name.
- rebar.py (rewrite): SEGMENT-AWARE bar -- accumulate full bars of every earlier metre segment
  + position in the current one (pickup/metre-change barred correctly). Flag moved to populate.
- analysis/decoration/line.py + decorate.py: beat_strength/on_beat use the metre in effect at
  each note's offset (_meter_at); segments passed through. nct_build._meter -> dominant metre.
- p6_hygiene: wire populate + relabel + segment rebar. p7_certify: bar-span check no longer
  joins single-row tTimeSignature (mb <= 4*maxOffset+20).

FULL CLEAN BUILD + DECORATION + CERTIFY re-run GREEN: 877 pieces MIDI metres, 5 fallback;
bar_unreliable 113 -> 5. 51 suites relabelled (allemande 19/gigue 19/sarabande 18/courante 17/
minuet 13/bourree 10/gavotte 6). BWV1080 Contrapunctus 13b: 1/4 pickup->2/2 body->3/4 close,
maxbar 72 (was degenerate 1/4). All 7 T7 HARD checks 0. Cells corrected 26,854->22,847 (the
T7 offset-axis fix realigned intervals).

0189 -> IMPLEMENTED. 0192 -> PARTIAL: 51 relabelled; 33 whole-suite containers (French Suites
4/5/6, 8000+ notes) have NO per-movement MIDI marker and metre-changes are not reliable
movement boundaries -> not split (correctness risk); 29 un-tagged single movements stay 'suite'.

E007: midi_meter_test (synthetic MIDI pickup + <Allemande>), bach_clean_rebar_test (segment
pickup), plus the T7 certify suite. Lawcheck + validate (185 findings) + 22 clean-build tests
green. NOT committed; branch s/bach-deco-certify (stacked: T7 + this). Residual: the 5 ::mvt
splits + the containers.
