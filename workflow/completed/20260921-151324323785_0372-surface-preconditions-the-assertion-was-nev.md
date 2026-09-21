## 2026-09-21 (15:13) — #0372 surface preconditions: the assertion was never the dance's blocker

#0372's blanket precondition is gone, and the measurement that removed it also showed the
finding's headline is NOT closed by removing it. Parked `assignee: operator`.

READ FIRST (the finding's own first step): which families consume the head and the AriosoPlan.
Every entry of every table, from source --

  register  keyboard_4voice / two_voice / continuo   head: no   plan: no
  rhythm    cantabile                                head: no   plan: YES
  rhythm    dotted_compound/bourree/gavotte/sarabande head: no   plan: no (plan=None on the signature)
  deploy    voice_led_cantabile                      head: YES  plan: YES
  accompany pulsing_triad / bass_line / continuo_realize  head: no  plan: no
  voicing   voice_led_veto                           head: no   plan: no

So render_surface demanded of EVERY recipe two inputs four of the five families never read.

THE MEASUREMENT: tightening it does not make the opt-in takeable. DEPLOY has exactly ONE entry
and it sings a planner-drawn head, so a dance's `surface:` block is still refused -- now by
voice_led_cantabile, naming the missing draw. Two more facts from the same read:
 - the dance's designed deployment was never registered. surface_algebra.md S7.4 gives the minuet
   `sequence_head` wrapping melody_fill.fill_line; fill_line exists (melody_fill.py:91) and has NO
   caller -- it takes `goals: list[GoalNote]` from the melody-core arch planner D3 deleted.
 - voice_led_cantabile is bound to the ARIOSO rhythm classes, not to any rhythm: a sustain bar
   yields 2 pitches, a sigh 3, matching _BAR_PATTERNS by construction. Over a bourree cell (6
   onsets) the emit zip silently dropped the rest of the bar -- an L030 degrade the finding's own
   repro recipe would have hit the moment a head existed.

FIXED (precondition half). A precondition belongs to the primitive that READS the input:
 - surface_render.py asserts nothing about head/plan; `_head_seed` mints a GestureSeed only when
   the planner named a head and returns None otherwise -- never invents one, and refuses a NAMED
   head carrying no intervals.
 - voice_led_cantabile asserts its own head and plan, naming D020 and the missing draw.
 - cantabile's plan assert is now the rhythm family's only one and says so; the four plan-free
   rhythms are hinted `plan: AriosoPlan | None = None`.
 - arioso_fill: the empty-head `+1` fallback in _head_step is DELETED (a default head in
   miniature), and a class/onset count mismatch refuses instead of truncating the bar.
Four rejection fixtures added; docs updated in the same commit.

PREDICTED, then confirmed: 49 targeted surface tests pass (the five existing render fixtures feed
only matched class/cell pairs -- sustain 2/2, sigh 3/3, melisma onsets/onsets), lawcheck exit 0,
validate 489 OK. NO compose run and none warranted: 19 genre YAMLs, ZERO declaring `surface:`, so
brief.surface is None everywhere and render_model_body never reaches render_surface. The change
cannot move a note in any genre. periodic.py NOT touched.

OWED FROM THE OPERATOR (in the finding): is a dance's lead line head-derived -- so the periodic
planner draws a head from the subject generator (D020) and `sequence_head` is rebuilt with its arch
goals -- or is it a new, non-head-derived deployment? A default head is not an option; it is a
fallback.
