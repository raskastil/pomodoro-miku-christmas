# Copyright (c) 2026 Artem Vekshin (raskastil)
# SPDX-License-Identifier: MIT

import time
from dataclasses import replace

from PyQt6.QtCore import QSignalBlocker, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QApplication, QButtonGroup, QComboBox, QFrame, QHBoxLayout, QLabel,
    QPushButton, QSpinBox, QStackedWidget, QVBoxLayout, QWidget,
)

from ..models.timer import PHASES, TimerState
from ..theme import STOPWATCH_PRECISIONS, THEMES, load_preferences, save_preferences, window_style
from .garland import ChristmasGarland
from .header import Header
from .readouts import CountdownDial, FlipReadout
from .settings_dialog import SettingsDialog


PRECISION_DIGITS = {"Seconds": 0, "Milliseconds": 3, "Microseconds": 6}
TIMER_INTERVAL = 125
FRACTION_INTERVAL = 16


class PomodoroWindow(QWidget):
    phase_completed = pyqtSignal(str, str)

    def __init__(self):
        flags = Qt.WindowType.Tool | Qt.WindowType.FramelessWindowHint
        flags |= Qt.WindowType.WindowStaysOnTopHint
        super().__init__(flags=flags)
        self.setWindowTitle("Pomodoro")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFont(QFont("Segoe UI", 9))

        self.mode = "Pomodoro"
        self.phase = "Focus"
        self.timers = {
            "Pomodoro": TimerState(PHASES[self.phase]),
            "Timer": TimerState(300),
            "Stopwatch": TimerState(None),
        }
        self.completed_focus = 0
        self.preferences = load_preferences()
        self.theme = THEMES[self.preferences.theme]
        self.settings_dialog = None
        self.start_button_colors = None
        self.clock = QTimer(self)
        self.clock.setInterval(TIMER_INTERVAL)
        self.clock.setTimerType(Qt.TimerType.PreciseTimer)
        self.clock.timeout.connect(self.tick)

        self.build_card()
        self.garland = ChristmasGarland(self)
        self.apply_preferences(self.preferences)
        self.adjustSize()
        self.setFixedSize(self.size())
        self.garland.setGeometry(self.rect())
        self.garland.raise_()

    def build_card(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        card = QFrame(self)
        card.setObjectName("card")
        card.setFixedWidth(346)
        outer.addWidget(card)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(26, 22, 26, 23)
        layout.setSpacing(8)
        self.header = Header(self.open_settings, self.close)
        layout.addWidget(self.header)

        modes, self.mode_buttons = self.make_button_row(self.timers, self.select_mode, navigation=True)
        layout.addLayout(modes)
        self.mode_settings = QStackedWidget(card)
        phase_row = QWidget()
        phases, self.phase_buttons = self.make_button_row(PHASES, self.select_phase)
        phase_row.setLayout(phases)
        self.mode_settings.addWidget(phase_row)
        self.mode_settings.addWidget(self.build_duration_fields())
        self.mode_settings.addWidget(self.build_precision_selector())
        layout.addWidget(self.mode_settings)

        self.dial = CountdownDial()
        self.flip_readout = FlipReadout()
        self.readouts = QStackedWidget(card)
        for readout in (self.dial, self.flip_readout):
            page = QWidget()
            page_layout = QVBoxLayout(page)
            page_layout.setContentsMargins(0, 0, 0, 0)
            page_layout.addWidget(readout, alignment=Qt.AlignmentFlag.AlignCenter)
            self.readouts.addWidget(page)
        layout.addWidget(self.readouts)

        controls = QHBoxLayout()
        controls.setSpacing(8)
        self.toggle_button = QPushButton()
        self.toggle_button.setMinimumHeight(36)
        self.toggle_button.clicked.connect(self.toggle_timer)
        controls.addWidget(self.toggle_button, 2)
        reset = QPushButton("Reset")
        reset.setMinimumHeight(36)
        reset.clicked.connect(self.reset_timer)
        controls.addWidget(reset, 1)
        layout.addLayout(controls)

        self.sessions_label = QLabel()
        self.sessions_label.setObjectName("sessions")
        self.sessions_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.sessions_label)

    def make_button_row(self, labels, callback, navigation=False):
        layout = QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)
        group = QButtonGroup(self)
        buttons = {}
        for label in labels:
            button = QPushButton(label)
            button.setProperty("nav", navigation)
            button.setCheckable(True)
            button.clicked.connect(lambda checked, selected=label: callback(selected))
            group.addButton(button)
            buttons[label] = button
            layout.addWidget(button, 1)
        return layout, buttons

    def build_duration_fields(self):
        row = QWidget()
        fields = QHBoxLayout(row)
        fields.setContentsMargins(0, 0, 0, 0)
        self.minutes_input = QSpinBox()
        self.minutes_input.setRange(0, 99)
        self.minutes_input.setValue(5)
        self.minutes_input.setSuffix(" min")
        self.minutes_input.setAccessibleName("Timer minutes")
        self.seconds_input = QSpinBox()
        self.seconds_input.setRange(0, 59)
        self.seconds_input.setSuffix(" sec")
        self.seconds_input.setAccessibleName("Timer seconds")
        for field in (self.minutes_input, self.seconds_input):
            field.valueChanged.connect(self.update_timer_duration)
            fields.addWidget(field)
        return row

    def build_precision_selector(self):
        row = QWidget()
        layout = QHBoxLayout(row)
        layout.setContentsMargins(0, 0, 0, 0)
        label = QLabel("Precision")
        self.precision_selector = QComboBox()
        self.precision_selector.addItems(STOPWATCH_PRECISIONS)
        self.precision_selector.setAccessibleName("Stopwatch precision")
        label.setBuddy(self.precision_selector)
        self.precision_selector.currentTextChanged.connect(self.set_precision)
        layout.addWidget(label)
        layout.addWidget(self.precision_selector, 1)
        return row

    def open_settings(self):
        self.reveal()
        if self.settings_dialog is not None:
            self.settings_dialog.bring_to_front()
            return
        dialog = self.settings_dialog = SettingsDialog(self, self.preferences)
        try:
            dialog.position_next_to_timer()
            if dialog.exec():
                preferences = dialog.preferences()
                save_preferences(preferences)
                self.apply_preferences(preferences)
        finally:
            self.settings_dialog = None
            dialog.deleteLater()

    def apply_preferences(self, preferences):
        self.preferences = preferences
        self.theme = THEMES[preferences.theme]
        self.setStyleSheet(window_style(self.theme))
        self.header.season.setVisible(preferences.theme == "Christmas")
        with QSignalBlocker(self.precision_selector):
            self.precision_selector.setCurrentText(preferences.stopwatch_precision)
        self.garland.configure(
            preferences.garland_effect, preferences.garland_speed,
            enabled=preferences.theme == "Christmas",
        )
        self.refresh()

    def set_precision(self, precision):
        self.preferences = replace(self.preferences, stopwatch_precision=precision)
        save_preferences(self.preferences)
        self.refresh()

    def dock_above_taskbar(self):
        area = QApplication.primaryScreen().availableGeometry()
        margin = 16
        self.move(
            area.right() - self.width() - margin + 1,
            area.bottom() - self.height() - margin + 1,
        )

    def reveal(self):
        self.show()
        self.raise_()
        self.activateWindow()

    def set_tray_available(self, available):
        flags = self.windowFlags() & ~Qt.WindowType.WindowType_Mask
        window_type = Qt.WindowType.Tool if available else Qt.WindowType.Window
        self.setWindowFlags(flags | window_type)
        label = "Hide in the system tray" if available else "Close Pomodoro"
        self.header.close_button.setToolTip(label)
        self.header.close_button.setAccessibleName(label)

    def showEvent(self, event):
        super().showEvent(event)
        self.refresh()

    def hideEvent(self, event):
        super().hideEvent(event)
        self.update_clock()

    def select_phase(self, phase):
        if phase != self.phase:
            self.phase = phase
            self.timers["Pomodoro"] = TimerState(PHASES[phase])
            self.refresh()

    def select_mode(self, mode):
        self.mode = mode
        self.mode_settings.setCurrentIndex(tuple(self.timers).index(mode))
        self.refresh()

    def update_timer_duration(self):
        duration = self.minutes_input.value() * 60 + self.seconds_input.value()
        self.timers["Timer"] = TimerState(duration)
        self.refresh()

    def reset_timer(self):
        self.timers[self.mode] = TimerState(self.timers[self.mode].duration)
        self.refresh()

    def toggle_timer(self):
        now = time.monotonic_ns()
        timer = self.timers[self.mode]
        if not timer.running:
            timer.start(now)
        elif not self.finish_if_due(self.mode, timer, now):
            timer.pause(now)
        self.refresh(now)

    def tick(self):
        now = time.monotonic_ns()
        for mode, timer in self.timers.items():
            self.finish_if_due(mode, timer, now)
        self.refresh(now)

    def finish_if_due(self, mode, timer, now):
        if not timer.finish_if_due(now):
            return False
        QApplication.beep()
        if mode == "Pomodoro":
            finished = self.phase
            if self.phase == "Focus":
                self.completed_focus += 1
                phase = "Long break" if self.completed_focus % 4 == 0 else "Short break"
            else:
                phase = "Focus"
            self.phase = phase
            self.timers[mode] = TimerState(PHASES[phase])
            self.phase_completed.emit(finished, phase)
        else:
            self.phase_completed.emit("Timer", "")
        return True

    def update_clock(self):
        showing_fraction = (
            self.isVisible() and self.mode == "Stopwatch" and self.timers["Stopwatch"].running
            and PRECISION_DIGITS[self.preferences.stopwatch_precision]
        )
        interval = FRACTION_INTERVAL if showing_fraction else TIMER_INTERVAL
        if self.clock.interval() != interval:
            self.clock.setInterval(interval)
        if any(state.running for state in self.timers.values()):
            if not self.clock.isActive():
                self.clock.start()
        else:
            self.clock.stop()

    def refresh(self, now=None):
        now = time.monotonic_ns() if now is None else now
        timer = self.timers[self.mode]
        title = self.phase if self.mode == "Pomodoro" else self.mode
        theme = self.theme
        accent = {
            "Focus": theme.focus, "Short break": theme.short_break, "Long break": theme.long_break,
            "Timer": theme.timer, "Stopwatch": theme.stopwatch,
        }[title]
        self.mode_buttons[self.mode].setChecked(True)
        self.phase_buttons[self.phase].setChecked(True)

        display = self.preferences.readout
        circle = display == "Circle" or (display == "Auto" and self.mode == "Pomodoro")
        self.readouts.setCurrentIndex(0 if circle else 1)
        readout = self.dial if circle else self.flip_readout
        digits = PRECISION_DIGITS[self.preferences.stopwatch_precision] if self.mode == "Stopwatch" else 0
        readout.update_display(title, timer.seconds_at(now), timer.duration, accent, theme,
                               timer.fraction_at(now, digits))

        label = "Pause" if timer.running else "Resume" if timer.paused else "Start"
        self.toggle_button.setText(label)
        self.toggle_button.setEnabled(timer.duration != 0)
        duration_locked = self.timers["Timer"].running
        self.minutes_input.setEnabled(not duration_locked)
        self.seconds_input.setEnabled(not duration_locked)
        self.update_clock()
        if self.start_button_colors != (theme, accent):
            self.start_button_colors = (theme, accent)
            self.toggle_button.setStyleSheet(f"""
                QPushButton {{ background: {accent}; color: {theme.accent_text}; }}
                QPushButton:hover {{ background: {accent}; border-color: {theme.accent_text}; }}
                QPushButton:focus {{ border: 2px solid {theme.accent_text}; }}
                QPushButton:disabled {{ background: {theme.panel}; color: {theme.muted}; }}
            """)
        self.sessions_label.setText(f"Focus sessions completed · {self.completed_focus}")
