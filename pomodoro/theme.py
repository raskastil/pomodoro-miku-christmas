# Copyright (c) 2026 Artem Vekshin (raskastil)
# SPDX-License-Identifier: MIT

from dataclasses import dataclass
from math import isfinite

from PyQt6.QtCore import QSettings


GARLAND_EFFECTS = ("Glow", "Twinkle", "Chase", "Steady", "Off")
READOUTS = ("Auto", "Circle", "Flip clock")
STOPWATCH_PRECISIONS = ("Seconds", "Milliseconds", "Microseconds")
MIN_GARLAND_SPEED = 0.25
MAX_GARLAND_SPEED = 3.0


@dataclass(frozen=True)
class Preferences:
    theme: str = "Christmas"
    garland_effect: str = "Glow"
    garland_speed: float = 1.0
    readout: str = "Auto"
    stopwatch_precision: str = "Seconds"


@dataclass(frozen=True)
class Theme:
    background: tuple[str, str, str]
    panel: str
    border: str
    text: str
    muted: str
    focus: str
    short_break: str
    long_break: str
    timer: str
    stopwatch: str
    ring_track: str
    flip_top: str
    flip_bottom: str
    flip_seam: str
    accent_text: str
    hover: str
    selected: str
    selected_nav: str
    selected_text: str


THEMES = {
    "Christmas": Theme(
        background=("#142e2c", "#102321", "#221e24"),
        panel="#233d38",
        border="#496a60",
        text="#eff8f5",
        muted="#adcbc0",
        focus="#7be8d6",
        short_break="#ff9bab",
        long_break="#f3ce8f",
        timer="#7be8d6",
        stopwatch="#f3ce8f",
        ring_track="#294940",
        flip_top="#243e37",
        flip_bottom="#162a25",
        flip_seam="#0d1d19",
        accent_text="#142a24",
        hover="#31544b",
        selected="#58303b",
        selected_nav="#285447",
        selected_text="#e8fff7",
    ),
    "Default": Theme(
        background=("#272a3b", "#1b2030", "#202235"),
        panel="#31374d",
        border="#626c89",
        text="#f2f4ff",
        muted="#bfc7de",
        focus="#9dbbff",
        short_break="#ffacc8",
        long_break="#f4d197",
        timer="#98e1e9",
        stopwatch="#ddbdff",
        ring_track="#3e4969",
        flip_top="#3a425d",
        flip_bottom="#293249",
        flip_seam="#171c2c",
        accent_text="#152038",
        hover="#414e69",
        selected="#504471",
        selected_nav="#364c73",
        selected_text="#edf3ff",
    ),
    "Black": Theme(
        background=("#181818", "#101010", "#0c0c0c"),
        panel="#222222",
        border="#676767",
        text="#fbfbfb",
        muted="#bdbdbd",
        focus="#eaeaea",
        short_break="#e1aab2",
        long_break="#dfc896",
        timer="#c4ebee",
        stopwatch="#e0e0e0",
        ring_track="#333333",
        flip_top="#262626",
        flip_bottom="#191919",
        flip_seam="#090909",
        accent_text="#161616",
        hover="#393939",
        selected="#3f3436",
        selected_nav="#383838",
        selected_text="#ffffff",
    ),
    "Light": Theme(
        background=("#fcfefd", "#eef4f3", "#f0e9ed"),
        panel="#f8fcfb",
        border="#8ca29d",
        text="#162e2a",
        muted="#405d56",
        focus="#126454",
        short_break="#8b3450",
        long_break="#745424",
        timer="#205f83",
        stopwatch="#69405c",
        ring_track="#c2d7d0",
        flip_top="#ffffff",
        flip_bottom="#e0ebe6",
        flip_seam="#91a9a0",
        accent_text="#ffffff",
        hover="#dbece6",
        selected="#eed9e0",
        selected_nav="#cfe9df",
        selected_text="#143b31",
    ),
}


def load_preferences():
    settings = QSettings("Raskastil", "Pomodoro Miku Christmas")
    defaults = Preferences()

    def choice(key, options, default):
        stored = settings.value(key, default)
        return stored if isinstance(stored, str) and stored in options else default

    try:
        speed = float(settings.value("garland_speed", defaults.garland_speed))
    except (TypeError, ValueError):
        speed = defaults.garland_speed
    if not isfinite(speed) or not MIN_GARLAND_SPEED <= speed <= MAX_GARLAND_SPEED:
        speed = defaults.garland_speed

    return Preferences(
        theme=choice("theme", THEMES, defaults.theme),
        garland_effect=choice("garland_effect", GARLAND_EFFECTS, defaults.garland_effect),
        garland_speed=speed,
        readout=choice("readout", READOUTS, defaults.readout),
        stopwatch_precision=choice(
            "stopwatch_precision", STOPWATCH_PRECISIONS, defaults.stopwatch_precision
        ),
    )


def save_preferences(preferences):
    settings = QSettings("Raskastil", "Pomodoro Miku Christmas")
    settings.setValue("theme", preferences.theme)
    settings.setValue("garland_effect", preferences.garland_effect)
    settings.setValue("garland_speed", preferences.garland_speed)
    settings.setValue("readout", preferences.readout)
    settings.setValue("stopwatch_precision", preferences.stopwatch_precision)
    settings.sync()


def window_style(theme):
    first, second, third = theme.background
    return f"""
QFrame#card {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 {first}, stop:0.65 {second}, stop:1 {third});
    border: 1px solid {theme.border};
    border-radius: 22px;
}}
QDialog#settingsDialog {{ background: {second}; color: {theme.text}; }}
QLabel {{ color: {theme.text}; background: transparent; }}
QLabel#title {{ font-size: 27px; font-weight: 700; }}
QLabel#season {{ color: {theme.focus}; font-size: 9px; font-weight: 700; }}
QLabel#sessions {{ color: {theme.muted}; font-size: 11px; }}
QLabel#settingsNote {{ color: {theme.muted}; font-size: 11px; }}
QPushButton {{
    background: {theme.panel};
    color: {theme.text};
    border: 1px solid {theme.border};
    border-radius: 9px;
    font-weight: 600;
    padding: 6px 8px;
}}
QPushButton:hover {{ background: {theme.hover}; }}
QPushButton:checked {{ background: {theme.selected}; color: {theme.text}; }}
QPushButton[nav="true"]:checked {{ background: {theme.selected_nav}; color: {theme.selected_text}; }}
QPushButton:focus {{ border: 1px solid {theme.focus}; }}
QPushButton#close, QPushButton#settings {{
    border-radius: 12px;
    font-size: 16px;
    padding: 0;
}}
QPushButton#close:hover {{ background: {theme.selected}; }}
QPushButton#settings:hover {{ background: {theme.hover}; }}
QSpinBox, QDoubleSpinBox, QComboBox {{
    background: {theme.panel};
    color: {theme.text};
    selection-background-color: {theme.selected_nav};
    selection-color: {theme.selected_text};
    border: 1px solid {theme.border};
    border-radius: 6px;
    padding: 3px 8px;
    min-height: 18px;
}}
QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {{ border-color: {theme.focus}; }}
QSpinBox:disabled, QDoubleSpinBox:disabled, QComboBox:disabled {{ color: {theme.muted}; }}
QComboBox QAbstractItemView {{
    background: {theme.panel};
    color: {theme.text};
    selection-background-color: {theme.selected_nav};
    selection-color: {theme.selected_text};
    border: 1px solid {theme.border};
}}
"""
