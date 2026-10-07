"""The machine's compute budget.

`MACHINE_WORKERS` is the operator's HARDWIRED worker count (2026-10-04, down from 32): how many processes one heavy
job may keep busy at once. The woven substitute walk shares it out over a compose's seed workers
(`driver_weave_walk`, plan_fidelity_spec.md S33); a tool that fans out its own search reads it from here rather than
restating the number.
"""

MACHINE_WORKERS: int = 16
