# Set up Sérenda on Windows

From an extracted or cloned checkout, run these commands in PowerShell.

```powershell
.\setup.cmd
.\setup.cmd --check
```

The first command creates the checkout's Python environment, installs missing render tools and opens Composer in your Windows default browser. Composer listens only on this PC. Repeat setup at any time. It checks the existing installation and reuses the Composer server it already started if that process is still reachable.

Setup supports 64-bit Windows with Python 3.12 through 3.14. If WinGet is missing, setup installs Microsoft App Installer from its verified release. On a PC without a compatible Python, setup uses WinGet to install Python 3.13. It also uses WinGet for the Microsoft Visual C++ runtime required by OR-Tools and for missing REAPER and LilyPond installations. Setup downloads the verified sforzando 1.982 installer from Plogue when the installed ARIA engine is missing or older. Windows may ask you to approve an installer.

- Run `.\setup.cmd --check` to inspect the current checkout without installing packages, launching Composer or opening a browser.
- Run `.\setup.cmd --no-launch` to install and verify the prerequisites without starting REAPER or Composer.
- Run `.\setup.cmd --python-only` to prepare the checkout's Python environment and its native runtime.

## Configure REAPER audio on first run

Setup opens REAPER if it detects that its audio device has never been configured. The setup terminal waits while REAPER is open.

1. Click **Yes** when REAPER asks whether to select an audio device. If you missed the prompt, open **Options > Preferences > Audio > Device** in REAPER.
2. In Windows Sandbox, choose **WaveOut** for **Audio system** and **Microsoft Sound Mapper** for both **Input device** and **Output device**. On a regular PC, choose an output that reaches your speakers or headphones. With WaveOut, **Microsoft Sound Mapper** uses the Windows default device.
3. Click **OK** to save the settings. If the evaluation notice appears, bring it to the foreground, wait for **Still Evaluating** to become available, then click it.
4. Close the main REAPER window. Setup resumes and opens Composer in your default browser.
5. In Composer, click **Compose**, then **Play**. Allow extra time on the first play while Composer prepares the instrument samples and checks the tuning. REAPER opens on the desktop during tuning checks and audio rendering. If REAPER asks for attention, check its window. Playback begins after the audio is ready.

If REAPER was already configured and setup went straight to Composer, you can open REAPER separately and use the same **Audio > Device** page to change its output.

## Troubleshoot setup

FFmpeg comes with the Python dependencies. Optional corpus databases for research and optional score editors are separate from Composer setup.

If an installation fails, read the step's output and the report named in the terminal under `output\setup`. Fix that step and rerun the same command. If the automatic WinGet step fails, install or repair [Microsoft App Installer](https://learn.microsoft.com/windows/package-manager/winget/) and open a new PowerShell window. For a portable or custom REAPER install, set `executable` in [reaper.yaml](../../reaper.yaml) to the installed executable. If the VST3 check fails after installing sforzando, rerun its vendor installer and enable the 64-bit VST3 component. If the browser does not open, paste the loopback URL printed by setup into a browser.
