## 2026-11-29 (21:14) — Bootstrap WinGet from setup when missing

In a fresh Windows Sandbox with no App Installer, WinGet or Python, setup.cmd --python-only installed the checksum-verified Microsoft App Installer, used WinGet to install Python in the same invocation, and verified the runtime. The next run skipped both bootstrap installations.
