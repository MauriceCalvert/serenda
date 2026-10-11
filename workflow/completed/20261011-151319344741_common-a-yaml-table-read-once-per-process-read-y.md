## 2026-10-11 (15:13) — common: a YAML table read once per process (read_yaml) -- byte-identical, the subject walk's repeated loads gone

A capriccio_work profile (A/1010) spent 22 s of 170 parsing YAML: 342 loads, the mined development-link tables (34),
the subject manifest (8, one per subject the walk plans) and the paired-ideas rules (28) re-read for every subject.
`common.yaml_cache.read_yaml` parses a file once per process, keyed by its path, size and modification time, and hands
back a deep copy (callers stay free to mutate). Four capriccio_work seeds byte-identical before/after in one checkout;
the gain grows with the subjects a work plans.
