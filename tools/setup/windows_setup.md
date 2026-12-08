# Set up Sérenda on Windows

Open PowerShell in the extracted or cloned Sérenda folder and run the following command.

```powershell
.\setup.cmd
```

Setup prepares the checkout's Python environment, installs the missing render tools and opens Composer in the default browser. Composer runs on this PC. Rerunning setup reuses a Composer server it started earlier if that server is still running.

## The first play

If REAPER needs an audio device, setup opens it and waits there.

1. Click **Yes** when REAPER offers to set up the device. The same panel is under **Options > Preferences > Audio > Device**.
2. Pick the output for the speakers or headphones. In Windows Sandbox, use **WaveOut** with **Microsoft Sound Mapper** for both input and output.
3. Click **OK**. If REAPER shows the evaluation notice, bring it forward and click **Still Evaluating** when it becomes available.
4. Close the main REAPER window. Setup resumes and opens Composer.
5. Click **Compose**, then **Play**. The first play can take a little longer while Composer prepares samples and checks the tuning. Until REAPER is licensed, it opens on the desktop for tuning and rendering, and its window is the place to look if it asks for attention. Once a license is installed, REAPER renders out of sight.

On later runs, open REAPER's **Audio > Device** panel to change the output.

## Setup options

| Command | What it does |
| --- | --- |
| `.\setup.cmd --check` | Reports which prerequisites are ready. It needs a compatible Python to run the check. |
| `.\setup.cmd --no-launch` | Installs and verifies the prerequisites. Start Composer separately when ready. |
| `.\setup.cmd --python-only` | Prepares the checkout's Python environment and its native runtime. |
| `.\launch_composer.cmd` | Starts Composer again once setup has run. |

Setup uses 64-bit Python 3.12 through 3.14. On a fresh machine it can install App Installer, then use WinGet for Python 3.13, the Microsoft Visual C++ runtime, REAPER and LilyPond as needed. It fetches the verified sforzando installer from Plogue when the ARIA engine needs installing or updating. FFmpeg comes with the Python dependencies. The corpus databases and score editors are separate from Composer setup.

## If setup stops

Setup never waits without saying so. A step that takes longer than 30 seconds prints a "still working" line, or "still waiting for you to close REAPER", every 30 seconds. Each installer has a time limit: when it runs out, setup stops that installer and everything it started, and reports the step. Installers run silently and cannot wait on console input. A click inside the setup window does not pause it, because setup turns the console's QuickEdit selection off while it runs and restores it afterwards.

- Read the terminal output or the report it names under `output\setup`. Fix that step and rerun setup.
- If WinGet needs attention, repair [Microsoft App Installer](https://learn.microsoft.com/windows/package-manager/winget/) and open a fresh PowerShell window.
- For a portable or custom REAPER install, point `executable` in [reaper.yaml](../../reaper.yaml) at the installed executable.
- If the sforzando VST3 check fails, rerun the Plogue installer with its 64-bit VST3 component enabled.
- If the browser stays closed, open the local URL printed by setup.
