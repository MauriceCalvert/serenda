## 2026-09-24 (02:37) — O4: episode zone skeletons and the inverted subject keep their own contour, never a shortest-path rebuild

Outstanding item O4, fixed (branch s/o4-zone-cs), found by the item-4 build (stage S2).

Defect: episode_planner_zone._extract_zone_cs rebuilt every zone skeleton's COUNTERSUBJECT pitch
levels from its degrees by compute_pitch_levels -- the shortest diatonic path -- so a CS leap of a
fifth or wider inside a kopfmotiv / fortspinnung / kadenz / inverted zone sounded in the opposite
direction: the episodes (panels and links) played a CS contour that is not the certified one, and the
vertical against the subject changed. Measured over the census pairs: 6 of 188 zone skeletons (11 CS
notes) differ, in duetto G/1003 (fortspinnung [0,-2,2] -> [0,-2,-5]) and five sinfonia plan draws
(which the woven surface does not render). Fix: the zone CS takes the pair's own cs1_pitch_levels for
the clipped notes, rebased; one clipping function (_zone_cs_span) read by extraction and viability.
Same class, fixed in the same change: exordium_recipe_material's subject_inverted rebuilt the inverted
subject's levels from its degrees; it now reflects the subject's own levels (theory.harmony_degrees.
melodic_inversion). Must-rejects: a CS rising a sixth keeps its direction; an inverted subject's sixth
stays a sixth (both fail on the old code).

Census (seeds 1 + 1000-1019, invention C / duetto G / sinfonia C + invention G/1000; before = master
fa0185af1): exactly one piece moves, duetto G/1003 (its fortspinnung episodes, 10.3% of its notes;
two reps fall from the certified exchange to the plain arpeggio), error-clean; the other 61 pieces
byte-identical; refusals C/1017, C/1018 unchanged (W1 LS8 item 3).

E011: 0.2% of census notes move, found by a build, not a listener. Landed anyway as a CORRECTNESS
repair ("an error is an error"): the code sounded a countersubject that is not the certified pair's,
which no ratio measures; 7 of the census's 240 zone skeletons and every future subject with a wide CS
leap carry it. The operator may veto.
