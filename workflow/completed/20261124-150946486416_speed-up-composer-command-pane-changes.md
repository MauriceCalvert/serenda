## 2026-11-24 (15:09) — Speed up Composer command pane changes

Separated the command-pane scoring response from eligibility checks. Cached frequently parsed instrument, genre, affect, journey and legality YAML, and skipped metres with no committed frame. The first Invention menu response took 1.23 seconds in the isolated run and warm responses took 0.48 seconds. Chrome confirmed that the controls remain usable and Compose waits during validation. All 13 focused tests passed.
