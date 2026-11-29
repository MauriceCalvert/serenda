## 2026-11-29 (18:02) — Install psutil for normal Composer use

Normal Compose loads psutil through the shared machine lock. Setup now installs it and verifies process access. In the clean Windows Sandbox guest the same Composer server completed a canon with zero checker errors after setup installed the missing dependency.
