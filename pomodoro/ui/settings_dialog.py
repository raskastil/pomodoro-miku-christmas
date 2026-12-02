# Copyright (c) 2026 Artem Vekshin (raskastil)
# SPDX-License-Identifier: MIT

from PyQt6.QtCore import QPoint, QTimer, Qt
from PyQt6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFormLayout,
    QLabel,
    QVBoxLayout,
)

from ..theme import (
    GARLAND_EFFECTS,
    MAX_GARLAND_SPEED,
    MIN_GARLAND_SPEED,
    READOUTS,
    STOPWATCH_PRECISIONS,
    THEMES,
    Preferences,
    window_style,
)


def settings_position(timer, size, available, gap=12):
    width, height = size.width(), size.height()
    left = timer.left() - gap - width
    right = timer.right() + 1 + gap
    first_x, last_x = available.left(), available.right() + 1 - width
    first_y, last_y = available.top(), available.bottom() + 1 - height

    left_space = timer.left() - gap - first_x
    right_space = available.right() - timer.right() - gap
    if right_space >= width and right_space >= left_space:
        x = right
    elif left_space >= width:
        x = left
    else:
        x = timer.center().x() - (width - 1) // 2
    y = timer.center().y() - (height - 1) // 2
    return QPoint(max(first_x, min(last_x, x)), max(first_y, min(last_y, y)))


class SettingsDialog(QDialog):
    def __init__(self, parent, preferences):
        flags = Qt.WindowType.Dialog | Qt.WindowType.WindowStaysOnTopHint
        super().__init__(parent, flags)
        self.setWindowModality(Qt.WindowModality.WindowModal)
        self.setObjectName("settingsDialog")
        self.setWindowTitle("Pomodoro Settings")
        self.setMinimumWidth(350)

        self.theme = self.make_combo(THEMES, preferences.theme)
        self.effect = self.make_combo(GARLAND_EFFECTS, preferences.garland_effect)
        self.speed = QDoubleSpinBox()
        self.speed.setRange(MIN_GARLAND_SPEED, MAX_GARLAND_SPEED)
        self.speed.setDecimals(2)
        self.speed.setSingleStep(0.25)
        self.speed.setSuffix("×")
        self.speed.setValue(preferences.garland_speed)
        self.speed.setToolTip("Lower values slow down the garland.")
        self.readout = self.make_combo(READOUTS, preferences.readout)
        self.readout.setToolTip("Auto uses a circle for Pomodoro and flip cards for Timer and Stopwatch.")
        self.precision = self.make_combo(STOPWATCH_PRECISIONS, preferences.stopwatch_precision)

        form = QFormLayout()
        form.setHorizontalSpacing(16)
        form.setVerticalSpacing(9)
        form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        form.addRow("&Theme", self.theme)
        form.addRow("&Garland effect", self.effect)
        form.addRow("Animation s&peed", self.speed)
        form.addRow("&Clock display", self.readout)
        form.addRow("Stopwatch p&recision", self.precision)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText("Apply")
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(17, 16, 17, 16)
        layout.setSpacing(11)
        layout.addLayout(form)
        note = QLabel("The garland appears in Christmas. Clock display applies to all three modes.")
        note.setObjectName("settingsNote")
        note.setWordWrap(True)
        layout.addWidget(note)
        layout.addWidget(buttons)

        self.theme.currentTextChanged.connect(self.update_theme)
        self.effect.currentTextChanged.connect(self.update_garland_controls)
        self.update_theme(self.theme.currentText())

    def position_next_to_timer(self):
        timer = self.parentWidget()
        if timer is None:
            return
        self.ensurePolished()
        self.adjustSize()
        self.winId()
        handle = self.windowHandle()
        if handle is not None:
            handle.setTransientParent(timer.windowHandle())
            frame_size = handle.frameGeometry().size()
            available = timer.screen().availableGeometry()
            handle.setFramePosition(settings_position(timer.frameGeometry(), frame_size, available))

    def showEvent(self, event):
        super().showEvent(event)
        # Some window managers only provide decorations after the native window is shown.
        QTimer.singleShot(0, self.bring_to_front)

    def bring_to_front(self):
        if self.isVisible():
            self.position_next_to_timer()
            self.raise_()
            self.activateWindow()

    @staticmethod
    def make_combo(options, selected):
        choice = QComboBox()
        choice.addItems(list(options))
        choice.setCurrentText(selected)
        return choice

    def update_theme(self, name):
        self.setStyleSheet(window_style(THEMES[name]))
        self.update_garland_controls()

    def update_garland_controls(self):
        christmas = self.theme.currentText() == "Christmas"
        self.effect.setEnabled(christmas)
        self.speed.setEnabled(christmas and self.effect.currentText() not in {"Steady", "Off"})

    def preferences(self):
        return Preferences(
            theme=self.theme.currentText(),
            garland_effect=self.effect.currentText(),
            garland_speed=self.speed.value(),
            readout=self.readout.currentText(),
            stopwatch_precision=self.precision.currentText(),
        )
