## 2026-09-15 (15:44) — Survey tranche A (A1+A2): stale CLI/runbook/lawcheck docs, spent prompts and baselines, six missing or vacuous fixtures

Operator chose tranche A of the survey close-out (no ruling, no ear). This entry is A1 + A2; A3 (the
doc-status sweep) is next.

A1 -- things that threw or misled:
- briefs/chaconne_{am,cm,em}.yaml removed: genre `chaconne` and its `variation` Form are gone, so all
  three died at load. prelude_probe/minuet_probe headers no longer call the prelude `figuration`.
- tools/compose.py: usage and --genre/--form/--idiom/--bars help no longer name the excised
  fortspinnung genres or the figuration/variation Forms; --form/--idiom now point at legality.yaml
  instead of restating it. Both corrected usage examples run: --genre prelude 49 bars 0 errors;
  --occasion minuet --form periodic --idiom broken_chord 18 bars 0 errors.
- runbook + canonical_decorate docstring name tools/corpus/canonical_decorate_cli.py; `python -m` on the
  module runs nothing since A010. Its unused argparse/sys imports dropped (the CLI still imports).
- lawcheck README documents all 15 wired checkers (it listed 4 and called 5 landed ones unbuilt), how
  --new-only takes relative paths, and the #0369 hook gap.
- finding_links.py docstring no longer says it is unwired (validate.py has run it since #0266).
- workflow/prompts/ (two spent build prompts) -> workflow/archive/prompts/; workflow/baselines/ (33
  files of evidence for #0023/#0026, both implemented) removed under its own README rule.

REFUTED, not changed: the survey critic said `tension_curve:` in three briefs is swallowed by nobody --
driver_scoring.resolve_tension_curve reads it, so those briefs are right. The _corpus readme count was
already corrected on 09-14.

MOVED TO B (a design question, not hygiene): refusing unknown genre/brief keys -- legal keys are read
from the genre YAML, the merged dict AND the driver's brief dict, so an allowlist needs a ruling -- and
the same for instrument files, whose gm_program/tessitura_* keys the validator never checks.

A2 -- fixtures:
- tests/bass_rhythm_test.py (5): uniform bar and unvaried stretch rejected, boundaries pass, the walk
  voice follows lead_role. bass_rhythm.py docstring corrected: it LOGS in realize_emit, it asserts
  nothing, and its old fixture file was deleted by the VM excision.
- tests/range_guard_test.py (5): above/below compass, unscored voice, caller named, control.
- tests/weave_displace_test.py (3): certify_complex's widening contract; Example A's CS2 +1/4 dovetail
  admitted; the table refuses some shift and keeps its walk order.
- Stale `max_leap` removed from six instrument-validator fixtures; the dangling "Physical leap" banner
  left at the end of piece_checker_test.py removed.
- gesture_compose_rhythm_test: the one-bar breath check asserts the subject exists (it does).
- duetto_devices_test: seated_at_interval asserts unconditionally, plus a decline fixture.

SURPRISE, recorded because the method requires it: once its `if lifted is not None` guard came off,
the duetto "positive" fixture declined. Root, read from the code before any re-run: its CS moved in
parallel THIRDS below the subject and was labelled tenth-invertible, but at the tenth a third inverts
to an octave -- seated_at_interval keeps the CS contour and shifts only degrees, so the lift was the
subject itself, crossing, in unison or in parallel octaves at every candidate octave. The engine was
right; the check had passed on zero assertions since it was written. Replaced with a genuinely
tenth-invertible pairing (CS A-G-G-F under C-D-E-F: 3/5/6/8 inverting to 8/6/5/3), predicted on paper
to seat at octave 4 as C-B-B-A; one re-run confirmed (19/19). The decline fixture is now that same
pairing with the lifted compass capped, so the cap is its only cause.

Gate: the 11 touched/new test files plus the 3 canonical_decorate importers pass (174 on the first run,
the corrected duetto file 19/19 on its re-run); lawcheck --new-only clean; forced-new M008 clean on the
three new test files with src/driver.py as the positive control (flagged); validate OK (366). No
composition code changed -- help text, docstrings and an unused import only.
