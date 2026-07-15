## 2026-07-15 (15:12) — device-schedule ear-iteration: intro head + descent-break + peer sustain + parallel-veto root fix

Operator ear on prelude_fortspinnung_C_1000 ("passable"): three surface asks, plus one
root-cause fix the first ask surfaced.

THREE ASKS (all land on seed 1000, 0 faults, round-trip green):
- Opening head intro: a model-authored bar prepended before the walk (symmetric to the
  plagal tag) -- a bare descending crotchet tetrachord (degrees 1-7-6-5 from the tonic
  octave; C5 B4 A4 G4 in C) over a held tonic, then the spin engages. New figure family
  head_descent (figuration_head_descent.py); reserved from the tiling by _intro_bars(), so
  it never enters a recovered section (round-trip untouched). resolve_total_bars += _INTRO_BARS.
- Descent-break: the spin policy caps a monotonic develop rosalia at _MAX_DEVELOP_RUN (=3)
  bars. device_isa._develop_specs breaks a >3-bar descend into <=3-bar chunks alternating
  develop with in-place rotation (state), the descending-fifths cursor CONTINUING -- so a
  6-bar sequence.down renders descend x3 (C-F-B) then state x3 (E-A-D). Bass fifths unchanged
  -> still recovers sequence.down. Trace op line reflects the per-chunk develop (D003).
- Peer sustain: spin_bar_peer sustains each peer note to its next onset (was 8th-capped), so
  the calm (0,2,4,6) bar flows as crotchets and the syncopated (0,3,4,7) bar breathes as
  dotted crotchets ("bass too short, make them dotted").

ROOT-CAUSE FIX (operator: "whack-a-mole, address root causes"): the sustain exposed a latent
parallel the peer's veto could not catch. Root cause -- spin_bar_peer was the ONLY generator
hand-rolling its own D013 check (_is_direct_perfect), attack-sampled + direction-blind, instead
of the shared authority find_pair_parallels every other generator uses (L017/A007). Deleted the
private copy (and the two symptom patches) and route each candidate through find_pair_parallels
at source (_first_parallel_free, mirroring figuration_inner_fill.py): the authority walks every
common offset incl. the sustained verticals, so the leak-class is closed at source, not per
instance. figuration_spun_cell dropped 196->190 SLOC.

TESTS: device_isa_test (descent-break), figuration_head_descent_test (intro), spun_peer_test
(sustain + the authority veto, incl. a falsifier that _first_parallel_free rejects a paralleling
candidate); updated device_schedule_model_test (total-bars += intro; spins unique by
(progression, develop)). 82 targeted tests pass; round-trip green; lawcheck clean except the two
pre-existing >80-SLOC modules (no new violations).

DOCS: device_schedule_executor.md S14; finding 0163 updated (peer parallels resolved; new
class-3 figure seam register-leap + the seat crash remain, operator deferred). CLAUDE.md ##
Testing updated per operator (tests/lawcheck/sweeps run ONLY at the end, never mid-dev).

BOB: bar 1 announces the descending gesture in plain crotchets over a held C, then the 16ths
engage -- the abrupt entry is gone. Bars 2-4 spin down with a breathing crotchet/dotted bass;
bars 5-7 rotate in place while the bass keeps falling (clear contrast) BUT drop ~an octave into
a tenor register (the state seat has no +12 lift). Carrier swap at b10 is clean -- the old
parallel is gone (the peer now picks E5 contrary-motion). Ending is the weakest stretch:
bare-octave V->I arrival + a low, repeated-quarter-chord plagal tag (pre-existing).
CHAZ: 0 error / 0 warning; A005 determinism + round-trip hold; the register-drop is the
mechanical consequence of _DEVELOP_SEAT_LIFT (descend +12 vs state plain seat) -- a taste knob,
not a fault. UNCOMMITTED on s/grammar-engine (awaiting operator ear + commit approval).

AUDITION -> d:\downloads\prelude_fortspinnung_C_1000\ (.flac + mechanical .mid + .trace).
