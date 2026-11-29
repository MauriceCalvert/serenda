## 2026-11-29 (17:58) — Fix prerequisites found by the clean Windows setup test

A clean Windows Sandbox guest exposed the missing Visual C++ runtime and a missing type import on Python 3.13. Setup now installs the runtime before verification. In the guest it installed the remaining apps, opened Composer in Edge, and a second invocation skipped all installs and reused the same server PID and port.
