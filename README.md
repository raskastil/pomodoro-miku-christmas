<!-- Copyright (c) 2026 Artem Vekshin (raskastil) -->
<!-- SPDX-License-Identifier: MIT -->

# Pomodoro Miku Christmas

A compact tray app for Windows, macOS, and Linux with a 25/5/15-minute Pomodoro cycle, a configurable countdown, and a stopwatch. Each mode can run independently while the window is hidden.

- Use the gear to switch between **Christmas**, **Default**, **Black**, and **Light**.
- In **Christmas**, choose **Glow**, **Twinkle**, **Chase**, **Steady**, or **Off**. The animation speed ranges from **0.25×** to **3×**.
- Choose **Circle**, **Flip clock**, or **Auto** for the display. Auto uses the circle for Pomodoro and split-flap digits for the countdown and stopwatch.
- Set stopwatch precision to seconds, milliseconds, or microseconds. The digits show samples of a monotonic clock taken on each UI refresh.
- Click the tray or menu bar icon to reopen the window. **×** hides the window when the desktop has a system tray. **Exit** in the tray menu quits the app.
- Settings opens above the timer, beside it where there is room. Wayland compositors can choose a different position for top-level windows.

## Download

Get the installers from the [v1.0.0 release](https://github.com/raskastil/pomodoro-miku-christmas/releases/tag/v1.0.0).

| Platform | Download | How to install |
| --- | --- | --- |
| Windows 10/11, x64 | `Pomodoro-1.0.0-windows-x86_64.exe` | Run the executable. |
| macOS 14+, Apple Silicon | `Pomodoro-1.0.0-macos-arm64.dmg` | Open the image, then drag **Pomodoro Miku Christmas** to **Applications**. |
| macOS 14+, Intel | `Pomodoro-1.0.0-macos-x86_64.dmg` | Use the Intel image and follow the same steps. |
| Ubuntu 22.04+, Debian 12+, x64 | `pomodoro-miku-christmas_1.0.0_amd64.deb` | Run `sudo apt install ./pomodoro-miku-christmas_1.0.0_amd64.deb`. |
| Fedora and compatible RPM-based desktops, x64 | `pomodoro-miku-christmas-1.0.0-1.x86_64.rpm` | Run `sudo dnf install ./pomodoro-miku-christmas-1.0.0-1.x86_64.rpm`. |

The macOS builds are ad-hoc signed and are not notarized. Apple documents how macOS handles downloaded apps under Gatekeeper. [Apple Support](https://support.apple.com/en-us/102445)

The Linux packages target glibc 2.35 or later. Launch **Pomodoro Miku Christmas** from the applications menu after installing. If your desktop does not provide a system tray, the app opens in a regular window and **×** quits it.

## Screenshots

| Pomodoro | Countdown | Stopwatch |
| --- | --- | --- |
| <img src="docs/screenshots/pomodoro.png" width="220" alt="Pomodoro with Christmas garland and circular display"> | <img src="docs/screenshots/countdown.png" width="220" alt="Countdown with a split-flap display"> | <img src="docs/screenshots/stopwatch.png" width="220" alt="Stopwatch showing microseconds"> |

<img src="docs/screenshots/settings.png" width="350" alt="Settings for theme, garland effects, speed, clock display, and stopwatch precision">

## Run from source

Requires Python 3.10 or later. In PowerShell on Windows:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.pyw
```

On macOS or Linux:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.pyw
```

With a system tray, `--tray` starts the app with its window hidden. To launch at sign-in, use a Windows Startup shortcut with `--tray`, add the app to macOS **Login Items**, or add `pomodoro-miku-christmas --tray` in your Linux desktop's startup settings.

## Build and test

With the project's virtual environment activated:

```sh
python -m unittest discover -s tests -v
python -m pip install PyInstaller==6.22.3
python scripts/build.py --version 1.0.0
```

Build on the target operating system and architecture. The build writes packages to `dist/`. Linux packaging needs `dpkg-deb` and `rpmbuild`. The [release workflow](.github/workflows/release.yml) lists the native runners and system dependencies for each target.

## Project layout

- `pomodoro/models/` contains the timing logic.
- `pomodoro/ui/` contains the window, header, readouts, garland, settings dialog, and tray.
- `pomodoro/theme.py` contains palettes and persistent preferences.
- `pomodoro/app.py` handles startup and the single running instance.

## Report an issue

Open a [GitHub issue](https://github.com/raskastil/pomodoro-miku-christmas/issues) with your app version, operating system, CPU architecture, and steps to reproduce. On Linux, include your desktop environment and whether you use X11 or Wayland.

## Author and license

Artem Vekshin ([raskastil](https://github.com/raskastil)). The project source is released under the [MIT License](LICENSE). See [third-party notices and corresponding source](THIRD_PARTY.md) for the bundled dependencies.
