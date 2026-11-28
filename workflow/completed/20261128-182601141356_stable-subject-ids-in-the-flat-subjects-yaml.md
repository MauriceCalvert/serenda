## 2026-11-28 (18:26) — Stable subject ids in the flat subjects.yaml

Collector ids are stable: the seven fixed audition digits plus a six-digit base-36 suffix of the subject's own hash (13 characters, e.g. A540029IR84X2), instead of a sequence assigned by sort order over the whole file, which renumbered ids whenever a subject came or went and made every rerun a whole-file diff. A hash collision between two subjects is refused (widen _SUFFIX_DIGITS). Checked on output/test7 (1266 subjects): a full collection and a --min-devices 12 collection (550) give every shared subject the same id.
data/counterpoint/subjects.yaml was NOT regenerated: the committed snapshot (476 subjects from test7) still carries the old sequence ids until the next collector run rewrites it. Tests not run (operator).
