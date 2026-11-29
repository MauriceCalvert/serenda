# Set up Sérenda on Windows

From an extracted or cloned checkout, run these commands in PowerShell.

```powershell
.\setup.cmd
.\setup.cmd --check
```

The first command creates the checkout's Python environment, installs missing render tools and opens Composer in your Windows default browser. Composer listens only on this PC. Repeat setup at any time. It checks the existing installation and reuses the Composer server it already started if that process is still reachable.

Setup supports 64-bit Windows with Python 3.12 through 3.14. If WinGet is missing, setup installs Microsoft App Installer from its verified release. On a PC without a compatible Python, setup uses WinGet to install Python 3.13. It also uses WinGet for the Microsoft Visual C++ runtime required by OR-Tools and for missing REAPER and LilyPond installations. Setup downloads the verified sforzando 1.982 installer from Plogue when the installed ARIA engine is missing or older. Windows may ask you to approve an installer. If REAPER opens on first run, select an audio device, dismiss the evaluation notice and close REAPER so setup can open Composer. REAPER licensing is handled by REAPER.

- Run `.\setup.cmd --check` to inspect the current checkout without installing packages, launching Composer or opening a browser.
- Run `.\setup.cmd --no-launch` to install and verify the prerequisites without starting REAPER or Composer.
- Run `.\setup.cmd --python-only` to prepare the checkout's Python environment and its native runtime.

FFmpeg comes with the Python dependencies. Composer obtains its managed instrument sample packs when a render first needs them. The first render may take longer. Optional corpus databases for research and optional score editors are separate from Composer setup.

If an installation fails, read the step's output and the report named in the terminal under `output\setup`. Fix that step and rerun the same command. If the automatic WinGet step fails, install or repair [Microsoft App Installer](https://learn.microsoft.com/windows/package-manager/winget/) and open a new PowerShell window. For a portable or custom REAPER install, set `executable` in [reaper.yaml](../../reaper.yaml) to the installed executable. If the VST3 check fails after installing sforzando, rerun its vendor installer and enable the 64-bit VST3 component. If the browser does not open, paste the loopback URL printed by setup into a browser.
