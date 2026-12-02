<!-- Copyright (c) 2026 Artem Vekshin (raskastil) -->
<!-- SPDX-License-Identifier: MIT -->

# Pomodoro Miku Christmas

A compact Windows tray app with a 25/5/15-minute Pomodoro cycle, a configurable countdown, and a stopwatch. Each mode can run independently while the window is hidden.

- Use the gear to switch between **Christmas**, **Default**, **Black**, and **Light**.
- In **Christmas**, choose **Glow**, **Twinkle**, **Chase**, **Steady**, or **Off**. The animation speed ranges from **0.25×** to **3×**.
- Choose **Circle**, **Flip clock**, or **Auto** for the display. Auto uses the circle for Pomodoro and split-flap digits for the countdown and stopwatch.
- Set stopwatch precision to seconds, milliseconds, or microseconds. The digits show samples of a monotonic clock taken on each UI refresh.
- Click the tray icon to reopen the window. **×** hides the window. **Exit** in the tray menu quits the app.

## Run from source

In PowerShell on Windows with Python 3.10 or later:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.pyw
```

Pass `--tray` to start with the window hidden. To launch at sign-in, make a Windows Startup shortcut to the executable with that argument.

## Build and test

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
.\.venv\Scripts\python.exe -m pip install PyInstaller==6.22.3
.\.venv\Scripts\python.exe scripts/build.py
```

The Windows build is written to `dist/Pomodoro.exe`.

## Project layout

- `pomodoro/models/` contains the timing logic.
- `pomodoro/ui/` contains the window, header, readouts, garland, settings dialog, and tray.
- `pomodoro/theme.py` contains palettes and persistent preferences.
- `pomodoro/app.py` handles startup and the single running instance.

## Author and license

Artem Vekshin ([raskastil](https://github.com/raskastil)). The project source is released under the [MIT License](LICENSE). PyQt6 and other dependencies retain their own licenses.
