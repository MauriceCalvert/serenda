## 2026-07-13 (19:37) — Fortspinnung Form structural core built (design v2 steps 1-2)

Built the new `form: fortspinnung` -- the circle-of-fifths spun-cell Form that replaces
the retired self-sizing tower (fortspinnung_circle_of_fifths.md design v2, operator
mandate "implement the design"). Branch s/fortspinnung-circle.

DONE (design steps 1-2, structural core -- all tests green, composing 0-fault):
- Adapter `figuration/melody_core/head_from_subject.py::cell_from_subject_pair`: reduces a
  generated subject's kopfmotiv to the spun GestureCell via pitch-level diffs (NOT degrees,
  which octave-wrap), reach-bounded to the spun-seat budget (5). 6 falsifiable tests green.
- Form `composition_model/fortspinnung.py`: cloned from prelude_arch. HEAD (Vordersatz
  I-IV-V-I) -> two carrier-swapped WHEEL spans -> single terminal cadence. Cell from
  subject_source.generate (operator LAW), subject-shaped resolve_knobs (real subject
  length, not inert). Base resolve_total_bars (honours N) + base plan_spine.
- Tonic-withholding wheel `_wheel_progression`: tiles (1,4,7,3,6,2,5) phase-aligned to END
  on the dominant (5) -> delivers V to the cadence, never a terminal tonic (no double
  cadence, design 4.1). NOT plan_figuration_progression (which force-pins degrees[-1]=1).
- Wiring: registered FortspinnungModel in MODELS; _FORM_DEFAULT_{MIN_BARS=16,BARS_RANGE=
  (30,40)}['fortspinnung']; legality.yaml forms.fortspinnung + prelude legal_forms;
  scratch genre data/genres/fortspinnung_form.yaml (--genre fortspinnung still = tower).
- 9 falsifiable Form tests green (structure, wheel-ends-on-dominant, carrier-swap,
  one-invariant-subject-cell, fault-clean C/G/Am).

Compose `--genre fortspinnung_form --home-key C --seed 1000 --bars 32`: 32 bars, 218 notes,
0 errors, 0 warnings. Subject kopfmotiv (1,5,4,3) spins correctly; wheel walks the
descending fifths twice and delivers V bar 30 -> PAC bar 32.

BOB (perceptual, flat skeleton): the head founds C and the wheel audibly turns the circle
of fifths (harm_q 0.83). But the soprano-led half hovers in one register band (churns in
place, no melodic arc = the "coince" flatness), and the thin subject-cell surface (~5
notes/bar vs the arpeggio's continuous 16ths) EXPOSES the hover + the 26-bar wheel's
repetition. The high bass-led-support register is inherent to the shared renderer (present
in the approved wtc_prelude too), not a new fault. Single cadence lands cleanly.

CHAZ (architectural): structure sound, deterministic, fault-clean, registry-clean. The
flatness is the shared spun renderer seating every bar to a fixed fig_target -- the design
§4.2 per-unit soprano descent is the correct fix, opt-in (new FigurationSpec.register_
targets, default None) so prelude_arch stays byte-identical. Length/monotony levers: the
descent's melodic arc; the §4.3 sevenths lever; a shorter default or more frequent swaps.

PENDING (design step 3, the high-risk shared-surface contour work -- NOT auditioned to
operator until Bob-clean per locked decision 2):
- Finding 0163: per-unit soprano descent + bass octave-zigzag on the spun renderer.
- Finding 0162: degree_pc re-home to theory (hard prerequisite before tower deletion).
Steps 5-7 (operator audition, YAML repoint, tower deletion) are post-approval, out of scope.
Nothing committed (no-commit-without-approval).
