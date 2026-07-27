set PYTHONUTF8=1
set PYTHONPATH=gestures
python -m tools.bach_clean.build --source gestures/corpus/bach.db --target gestures/corpus/bach_clean.db
set PYTHONPATH=.
python -m analysis.decoration.decorate --db gestures/corpus/bach_clean.db
python -m analysis.interpret.build --db gestures/corpus/bach_clean.db --run-date 2026-07-23
python -m analysis.interpret.harmony_build --db gestures/corpus/bach_clean.db --run-date 2026-07-23
python -m analysis.interpret.nct_build --db gestures/corpus/bach_clean.db --run-date 2026-07-23
python -m analysis.interpret.cadence_build --db gestures/corpus/bach_clean.db --run-date 2026-07-23
python -m analysis.interpret.cells_build --db gestures/corpus/bach_clean.db --run-date 2026-07-23
python -m analysis.interpret.theme_build --db gestures/corpus/bach_clean.db --run-date 2026-07-23
python -m analysis.interpret.piececlass_build --db gestures/corpus/bach_clean.db --run-date 2026-07-23
python -m analysis.interpret.certify_build --db gestures/corpus/bach_clean.db
python -c "import sqlite3; c=sqlite3.connect('gestures/corpus/bach_clean.db'); print(dict(c.execute(\"SELECT value,COUNT(*) FROM tMeta WHERE type='bar_unreliable' GROUP BY value\")))"
