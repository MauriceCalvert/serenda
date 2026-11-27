## 2026-11-27 (18:46) — Start a live audition watcher for each sweep frame

The subject search launches one watcher for each frame, including on resume. The watcher renders live receipts, drains on frame exit, and writes a frame-local log. The integration tests verify live arrivals, final receipts, and multiple independent frame folders.
