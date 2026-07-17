## 2026-07-17 (10:23) — Audit-driven hardening: socket + surface test coverage + faithful sparse follower

After building both Tier3 designs, ran an adversarial multi-agent audit (33 agents, 4 dimensions:
surface completeness / socket completeness / test adequacy / wiring), every claimed gap
independently verified. Result: 0 blockers, 0 major; 13 confirmed gaps (4 minor, 9 note). Pass-counts
7/8/6/4 elements verified IMPLEMENTED per dimension -- both designs substantially complete per their
docs. The §5 "coverage" and §7.1 concerns were REFUTED (§5 is headed "(validation)"; the socket is a
forward design). Confirmed gaps clustered as test-coverage + socket-adoption + one faithfulness note.

CLOSED the confirmed gaps:
- FAITHFULNESS (line_engine_socket §4): echo_follower now voice-leads EACH note independently
  (answer.py recomputes per note), so a `sparse` follower is a 2-note dyad whose 2nd note answers the
  lead afresh -- was a single rung re-struck. `held` stays byte-identical (loop runs once).
- SOCKET RENDER PATH (parity with render_surface): new realize_dialogue.dialogue_notes runs the
  dialogue through the shared emit tail (spell_and_emit -> assert_in_range -> find_pair_parallels
  backstop) -> spelled list[Note] + token; a render_body-compatible line, not just raw voices.
- TEST COVERAGE (S8 / E007 / "test what you build"): new socket_coverage_test.py (walk positive +
  over-constrained throw, tacet, drone + no-seat reject, companion_of dispatch + unbound reject,
  bar_windows multi-slot + length-1 degenerate, sparse dyad clean, dialogue_notes spelled/in-range/
  parallel-free); surface_primitives_test.py (each seeded primitive exercised STANDALONE per S6.2 --
  keyboard_4voice, cantabile, voice_led_cantabile-in-band, pulsing_triad chord-tones+2-strikes,
  candidate_voicings ordered); surface_pipeline_test.py (the shipped siciliano.yaml driven through the
  REAL brief resolver -> brief.surface recipe, guarding YAML primitive-name drift; arioso -> None).
  Added the recipe-loader's 3rd-assert reject fixtures (non-string / empty family value) and match=
  on the ParallelUnavoidable throws.

DEFERRED (documented, not defects): render_surface cross-span seam_veto/carry (S3) -- a no-op for the
single-body-span arioso/siciliano (periodic spans are independent, finding #0073); added when a
multi-span surface genre exists. Socket un-wired to a compose path -- doc-compliant (forward design,
E008); the fortspinnung answer.py migration is ear-gated and out of this doc's scope.

VERIFICATION (once): 92 tests pass (45 surface+socket incl. the new coverage, 47 regression incl.
arioso full-pipeline byte-identical, periodic, brief); lawcheck clean on all 34 changed/new .py; the
standalone spike passes all 5 checks.
