# Copyright (c) 2026 Artem Vekshin (raskastil)
# SPDX-License-Identifier: MIT

import subprocess
import sys
from pathlib import Path

from PyQt6.QtWidgets import QApplication


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pomodoro.ui.icon import timer_icon


def main():
    if sys.platform != "win32":
        raise SystemExit("Build the Windows executable on Windows.")

    build_dir = ROOT / "build"
    build_dir.mkdir(exist_ok=True)
    icon_file = build_dir / "pomodoro.ico"
    app = QApplication([])
    if not timer_icon().pixmap(64, 64).save(str(icon_file), "ICO"):
        raise SystemExit("Could not save the application icon.")

    subprocess.run(
        [
            sys.executable, "-m", "PyInstaller", "--noconfirm", "--onefile", "--windowed",
            "--name", "Pomodoro", "--icon", str(icon_file), "--specpath", str(build_dir),
            "--workpath", str(build_dir / "package"), "--distpath", str(ROOT / "dist"),
            str(ROOT / "main.pyw"),
        ],
        cwd=ROOT,
        check=True,
    )
    app.quit()


if __name__ == "__main__":
    main()
