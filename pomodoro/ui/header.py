# Copyright (c) 2026 Artem Vekshin (raskastil)
# SPDX-License-Identifier: MIT

from math import cos, sin, tau

from PyQt6.QtCore import QPointF, Qt
from PyQt6.QtGui import QPainter, QPainterPath, QPalette, QPen, QPolygonF
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget


def make_gear_path():
    path = QPainterPath()
    path.setFillRule(Qt.FillRule.OddEvenFill)
    samples = ((-0.5, 6), (-0.3, 6), (-0.21, 8), (0.21, 8), (0.3, 6))
    vertices = QPolygonF()
    for tooth in range(8):
        for offset, radius in samples:
            angle = tau * (tooth + offset) / 8
            vertices.append(QPointF(radius * cos(angle), radius * sin(angle)))
    path.addPolygon(vertices)
    path.closeSubpath()
    path.addEllipse(QPointF(0, 0), 2.5, 2.5)
    return path


class HeaderButton(QPushButton):
    gear_path = make_gear_path()

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.translate(self.width() / 2, self.height() / 2)
        ink = self.palette().color(QPalette.ColorRole.ButtonText)
        if self.objectName() == "settings":
            painter.fillPath(self.gear_path, ink)
        else:
            pen = QPen(ink, 1.8)
            pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            painter.setPen(pen)
            painter.drawLine(QPointF(-5, -5), QPointF(5, 5))
            painter.drawLine(QPointF(-5, 5), QPointF(5, -5))


class Header(QWidget):
    def __init__(self, settings_callback, close_callback):
        super().__init__()
        self.setFixedHeight(56)
        self.setCursor(Qt.CursorShape.SizeAllCursor)
        self.setToolTip("Drag to move")

        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(6)

        self.settings_button = self.add_button("settings", "Settings", settings_callback)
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

        self.close_button = self.add_button("close", "Hide in the system tray", close_callback)
        row.addWidget(self.close_button, alignment=Qt.AlignmentFlag.AlignVCenter)

    def add_button(self, name, label, callback):
        button = HeaderButton()
        button.setObjectName(name)
        button.setFixedSize(32, 32)
        button.setToolTip(label)
        button.setAccessibleName(label)
        button.setCursor(Qt.CursorShape.ArrowCursor)
        button.clicked.connect(callback)
        return button

    def mousePressEvent(self, event):
        handle = self.window().windowHandle()
        if event.button() == Qt.MouseButton.LeftButton and handle is not None:
            if handle.startSystemMove():
                event.accept()
                return
        super().mousePressEvent(event)
