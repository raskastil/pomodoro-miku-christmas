# Copyright (c) 2026 Artem Vekshin (raskastil)
# SPDX-License-Identifier: MIT

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget


class Header(QWidget):
    def __init__(self, settings_callback, close_callback):
        super().__init__()
        self.setFixedHeight(56)
        self.setCursor(Qt.CursorShape.SizeAllCursor)
        self.setToolTip("Drag to move")

        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(6)

        self.settings_button = self.add_button("⚙", "settings", "Settings", settings_callback)
        row.addWidget(self.settings_button, alignment=Qt.AlignmentFlag.AlignVCenter)

        text = QVBoxLayout()
        text.setSpacing(0)
        self.season = QLabel("M I K U   C H R I S T M A S")
        self.season.setObjectName("season")
        self.season.setAccessibleName("Miku Christmas")
        title = QLabel("Pomodoro")
        title.setObjectName("title")
        for label in (self.season, title):
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
            text.addWidget(label)
        text.setAlignment(Qt.AlignmentFlag.AlignVCenter)
        row.addLayout(text, 1)

        self.close_button = self.add_button("×", "close", "Hide in the system tray", close_callback)
        row.addWidget(self.close_button, alignment=Qt.AlignmentFlag.AlignVCenter)

    def add_button(self, text, name, label, callback):
        button = QPushButton(text)
        button.setObjectName(name)
        button.setFixedSize(32, 32)
        button.setToolTip(label)
        button.setAccessibleName(label)
        button.setCursor(Qt.CursorShape.ArrowCursor)
        button.clicked.connect(callback)
        return button

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.window().windowHandle().startSystemMove()
