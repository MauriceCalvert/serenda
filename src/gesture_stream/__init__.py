"""Gesture-stream generation package (finding #118, D3/P3).

The composition-side home of the mined gesture GRAMMAR contract + its
deterministic DEPLOYMENT + the verb->notes REALISER. Lives under ``src/`` so the
composer can reach it without importing the upstream ``analysis`` harness (A009:
analysis produces data/ + docs/, the dependency points analysis->src, never back).
The mining that WRITES the grammar YAML stays in ``analysis/`` (gesture_mine.py).
"""
