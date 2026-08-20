## 2026-08-20 (11:35) — Cadence engine rebuilt to the family design (cadence_redesign.md)

Implemented the from-scratch cadence family engine on s/cadence-engine, per
docs/Tier3_Design/cadence_redesign.md. Fixes the operator's "monotonous cadences":
every piece used to close a class PAC (ornament-only variety) and binary dances stamped
a 2-bar cadenza_doppia anvil at the medial.

Built:
- data/cadences/final_family.yaml + weight.yaml (A003); new cadence_grammar.py (load+
  validate, with the sec 7.8 loader guards) + cadence_select.py (seeded family draw,
  xorshift cursor). CadenceSpec grew weight/soprano_close/voicing/third_quality. Genre
  knob final_family on the brief (default authentic).
- FINAL = family: octave/tenth voicing (sec 4.5), soprano menu incl the 1-7-1 neighbour
  (final_neighbour template) and the imperfect/tenth IAC close on ^3, the occasional
  3-bar grande, and the minor PICARDY third (sec 4.4).
- INTERIOR = comma/light only (D017); the dance medial is now a 1-bar comma.
- Picardy: render raise (_apply_picardy) + a GRID warrant (a _Proto.picardy_third flag
  builds a major tonic for the whole resolution bar, so the raised third is spelled and
  licit -- the design missed that the grid, not just the renderer, must warrant it).

Resolutions: sec 7.3's independent close/voicing draws are inconsistent -> voicing
governs. The tenth close reuses final_neighbour + the IAC ^3 substitution (a bespoke
1-2-3 soprano parallels the bass in fifths; composta throws an unprepared dissonance as
a suspension-less final).

Verified: import smoke + isolation draws + a direct Picardy render (C->C# in Am) +
falsifiable tests (tests/cadence_family_test.py, 14 checks green) + composed across a
minor/major/dance seed sweep. Vs master baseline: no NEW structural fault types (only
+1 chord_not_stated VM noise). Audition flac+mid at d:\downloads\serenda\cadence-family\.

Outstanding: policy.yaml + cadence_policy*.py dead except assign_slot (deletion deferred,
A007); the 1-bar medial frees a body bar so the binary dance gains ~1 body unrooted_arrival.
Pre-existing red on master (not this change): the minuet hard-fault test + a figuration
KeyError (periodic mid-rewrite).

UNCOMMITTED, ear-pending. Awaiting operator ear + commit approval.
