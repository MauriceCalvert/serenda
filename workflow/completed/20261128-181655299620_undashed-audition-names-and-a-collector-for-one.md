## 2026-11-28 (18:16) — Undashed audition names and a collector for one flat subjects.yaml

- Audition names lose their dashes: MQRSTUDV (for example AB8023L1), the device suffix is _<device> (a dash inside the device name becomes an underscore); the renderer recognises its own file by the fixed prefix and base-36 digits, and its staleness check now watches the naming module.
- New collector (tools/dcp_collect_subjects.py, subject_generator/subject_dcp_collect): reads a run's receipts and .audition claims and writes ONE flat subjects.yaml (default data/counterpoint/subjects.yaml): one entry per accepted subject across all frames, line + best-first combinations, ids unique in the file. First file written from output/test7/run-i4p1ol80: 476 subjects, 1.5 MB. The per-frame committed library and DcpSubjectSource are untouched; nothing reads the flat file yet.
Tests were NOT run (operator); the two tests pinning the flat layout were edited to the new names.
