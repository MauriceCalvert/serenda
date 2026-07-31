## 2026-08-01 (00:30) — Canonical test batteries split on their own seams

Both canonical test modules split under M008, along real seams rather than a cut at 80.

The measured sizes had fallen a long way since the finding was written -- certify 149 -> 82,
select 184 -> 124 -- so certify was only TWO statements over. That is what decided its seam:
halving sixteen invariant fixtures for two statements would have been exactly the mechanical
cut the finding's own acceptance forbids. Instead the shared _corpus/_run/_broken harness
moves to certify_reject_fixture.py, following the canonical_fixture.py pattern already in
that directory -- those three are the only statements in the battery that are not an
invariant, so each check now reads as what it is. 82 -> 54.

select split along a seam the file had already drawn for itself: it carried '# --- the
quality vector ---' and '# --- the rules file ---' section comments, and those sections are
about MEASURING an encoding while the rest is about RANKING measured candidates. Two
questions, two modules. 124 -> 71 + 61.

Paths noted as moved: the import-root collapse put these at tests/corpus/, not gestures/tests/.
433 corpus checks green, lawcheck clean on all four files.
