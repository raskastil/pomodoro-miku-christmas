# Copyright (c) 2026 Artem Vekshin (raskastil)
# SPDX-License-Identifier: MIT

import hashlib
import sys
import time
from pathlib import Path

from PyQt6.QtCore import QDir, QLockFile
from PyQt6.QtNetwork import QLocalServer, QLocalSocket
from PyQt6.QtWidgets import QApplication, QMessageBox, QSystemTrayIcon

from .ui.icon import timer_icon
from .ui.tray import PomodoroTray
from .ui.window import PomodoroWindow


def ask_running_app_to_open(server_name):
    deadline = time.monotonic() + 1.5
    while time.monotonic() < deadline:
        socket = QLocalSocket()
        socket.connectToServer(server_name)
        if socket.waitForConnected(150):
            socket.disconnectFromServer()
            return True
        time.sleep(0.05)
    return False


def reveal_from_connection(server, window):
    while server.hasPendingConnections():
        socket = server.nextPendingConnection()
        socket.disconnectFromServer()
        socket.deleteLater()
    window.reveal()


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Pomodoro Timer")
    app.setApplicationDisplayName("Pomodoro Miku Christmas")
    app.setDesktopFileName("pomodoro-miku-christmas")
    app.setWindowIcon(timer_icon())
    start_in_tray = "--tray" in sys.argv[1:]
    temp = Path(QDir.tempPath())
    session_key = hashlib.sha256(str(temp).casefold().encode("utf-8")).hexdigest()[:16]
    server_name = f"PomodoroTimer-{session_key}"
    lock = QLockFile(str(temp / f"{server_name}.lock"))
    lock.setStaleLockTime(0)
    if not lock.tryLock(0):
        if start_in_tray or ask_running_app_to_open(server_name):
            return 0
        QMessageBox.warning(None, "Pomodoro", "The running timer could not be opened.")
        return 1

    window = PomodoroWindow()
    tray_available = QSystemTrayIcon.isSystemTrayAvailable()
    app.setQuitOnLastWindowClosed(not tray_available)
    window.set_tray_available(tray_available)
    window.dock_above_taskbar()
    server = QLocalServer(app)
    server.setSocketOptions(QLocalServer.SocketOption.UserAccessOption)
    if not server.listen(server_name):
        QMessageBox.warning(None, "Pomodoro", "The timer could not start.")
        return 1
    server.newConnection.connect(lambda: reveal_from_connection(server, window))
    if tray_available:
        tray = PomodoroTray(app, window)
        tray.show()
    if not start_in_tray or not tray_available:
        window.reveal()
    result = app.exec()
    server.close()
    lock.unlock()
    return result
