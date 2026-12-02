# Copyright (c) 2026 Artem Vekshin (raskastil)
# SPDX-License-Identifier: MIT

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


class SettingsDialog(QDialog):
    def __init__(self, parent, preferences):
        super().__init__(parent)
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
