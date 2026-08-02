## 2026-08-02 (15:58) — catalogue_agreement ships a .cmd wrapper -- a bare python could not import analysis

The operator ran the new checker as `python tools\corpus\catalogue_agreement_cli.py` from
the main checkout and got `ModuleNotFoundError: No module named 'analysis'`.

ROOT CAUSE, not the invocation: every other driver in this repo is a `.cmd` wrapper that
picks the checkout's OWN interpreter -- `tools\analyse.cmd`, `tools\corpus\build_canonical.cmd`,
`todo.cmd`, `log.cmd`, `wt.cmd`. I shipped this one as a bare `.py`, so the one thing the
wrapper pattern exists to make impossible was left possible: `analysis` and `corpus` resolve
only through the per-checkout editable install (pyproject.toml), and a bare `python` has none.
Telling the operator to type a longer command would have fixed the symptom in the wrong layer.

  tools\corpus\catalogue_agreement.cmd    -- anchored to its own location, refuses with a
                                             named fix if the venv is missing, propagates
                                             the CLI's exit code (1 = finding 0253's list,
                                             which is a measurement rather than a crash)

The CLI's own docstring taught the wrong invocation and is corrected to name the wrapper and
say why it exists. Every reference followed: `analysis_harness.md`, the catalogue header's
CHECK IT line, and finding 0253's repro block.

Verified: the wrapper runs from a worktree with SERENDA_CORPUS set and returns the same
projection (192 -> 523 of 1322) and the same exit 1.
