# Copyright (c) 2026 Artem Vekshin (raskastil)
# SPDX-License-Identifier: MIT

from PyQt6.QtWidgets import QMenu, QSystemTrayIcon


class PomodoroTray(QSystemTrayIcon):
    def __init__(self, app, window):
        super().__init__(app.windowIcon(), app)
        self.window = window
        self.setToolTip("Pomodoro Timer")
        self.menu = QMenu(window)
        self.menu.addAction("Open Pomodoro", window.reveal)
        self.menu.addAction("Start / Pause", window.toggle_timer)
        self.menu.addAction("Settings", window.open_settings)
        self.menu.addSeparator()
        self.menu.addAction("Exit", app.quit)
        self.setContextMenu(self.menu)
        self.activated.connect(self.open_from_tray)
        window.phase_completed.connect(self.notify_phase_change)
        app.aboutToQuit.connect(self.hide)

    def open_from_tray(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self.window.reveal()

    def notify_phase_change(self, finished, next_phase):
        message = f"{finished} complete."
        if next_phase:
            message += f" Next: {next_phase}."
        self.showMessage("Pomodoro", message)
