## 2026-12-08 (17:35) — REAPER renders hidden when licensed, on screen when not

Operator 2026-12-08: "show if no license, hide with license". The 2026-12-01 change put every REAPER render on the interactive desktop so a fresh unlicensed install could click the evaluation notice; that brought the windows back on his licensed machine.

publisher.reaper_desktop.run_on_desktop (renamed from reaper_interactive_desktop) takes hidden: a hidden render starts REAPER on a desktop created for it (the 2026-09-17 design, restored); otherwise the interactive desktop. tools/reaper_render._invoke_reaper hides it exactly when publisher.reaper_resource.reaper_licensed finds reaper-license.rk in REAPER's resource folder (beside reaper.exe when portable, else %APPDATA%\REAPER; the rule sympathetic_strings.reaper_effects_dir now shares). Runbook, windows_setup.md and publisher/_readme.md updated.

Confirmed: tests/reaper_desktop_test.py (both desktops: exit code returned, over-running child killed and refused; license read from the right folder, with reject fixtures), open_strings/reaper_render/tone_shelf tests (84 passed); one real render of 025 Invention on this licensed machine: REAPER had no window on the visible desktop (MainWindowHandle 0), Composer progress read 48..96 %, FLAC written.
