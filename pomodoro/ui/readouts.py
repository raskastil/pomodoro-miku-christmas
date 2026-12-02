# Copyright (c) 2026 Artem Vekshin (raskastil)
# SPDX-License-Identifier: MIT

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QFont, QFontMetricsF, QLinearGradient, QPainter, QPen
from PyQt6.QtWidgets import QWidget


ALIGN_CENTER = Qt.AlignmentFlag.AlignCenter


def spoken_unit(value, unit):
    return f"{value} {unit}" if value == 1 else f"{value} {unit}s"


class TimeReadout(QWidget):
    def __init__(self):
        super().__init__()
        self.setFixedSize(282, 188)
        self._display = None

    def update_display(self, label, seconds, duration, accent, theme, fraction=""):
        display = (label, seconds, duration, accent, theme, fraction)
        if self._display == display:
            return
        self._display = display
        hours, remainder = divmod(seconds, 3600)
        minutes, seconds_part = divmod(remainder, 60)
        spoken = [spoken_unit(hours, "hour")] if hours else []
        spoken.extend((spoken_unit(minutes, "minute"), spoken_unit(seconds_part, "second")))
        if fraction:
            unit = "millisecond" if len(fraction) == 3 else "microsecond"
            spoken.append(spoken_unit(int(fraction), unit))
        self.setAccessibleName(f"{label}, " + ", ".join(spoken))
        self.update()

    @property
    def seconds(self):
        return self._display[1] if self._display else 0

    def time_groups(self):
        hours, remainder = divmod(self.seconds, 3600)
        minutes, seconds = divmod(remainder, 60)
        groups = [(f"{minutes:02}", "MIN"), (f"{seconds:02}", "SEC")]
        if hours:
            groups.insert(0, (f"{hours:02}", "HR"))
        return groups

    @staticmethod
    def draw_number(painter, bounds, text, color, size, family="Cascadia Mono"):
        font = QFont(family)
        font.setWeight(QFont.Weight.Bold)
        font.setPixelSize(size)
        width = QFontMetricsF(font).horizontalAdvance(text)
        max_width = bounds.width() - 8
        if width > max_width:
            font.setPixelSize(max(1, int(size * max_width / width)))
        painter.setFont(font)
        painter.setPen(QColor(color))
        painter.drawText(bounds, ALIGN_CENTER, text)


class CountdownDial(TimeReadout):
    def paintEvent(self, event):
        if self._display is None:
            return
        label, seconds, duration, accent, theme, fraction = self._display
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        diameter = min(self.width(), self.height()) - 24
        circle = QRectF(
            (self.width() - diameter) / 2,
            (self.height() - diameter) / 2,
            diameter,
            diameter,
        )
        painter.setPen(QPen(QColor(theme.ring_track), 7))
        painter.drawEllipse(circle)
        if duration:
            progress = seconds / duration
        else:
            leftover = int(fraction) / 10 ** len(fraction) if fraction else 0
            progress = (seconds % 60 + leftover) / 60
        arc = round(360 * 16 * progress)
        if arc:
            pen = QPen(QColor(accent), 7)
            pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            painter.setPen(pen)
            painter.drawArc(circle, 90 * 16, -arc)

        digits = ":".join(value for value, _unit in self.time_groups())
        center = circle.center().y()
        main_height = 54
        main_y = center - 38 if fraction else center - 33
        number = QRectF(circle.left() + 8, main_y, circle.width() - 16, main_height)
        self.draw_number(painter, number, digits, theme.text, 43)
        if fraction:
            fractional = QRectF(circle.left(), center + 9, circle.width(), 23)
            self.draw_number(painter, fractional, f".{fraction}", theme.muted, 17)

        caption = QRectF(0, center + (35 if fraction else 24), self.width(), 19)
        painter.setFont(QFont("Segoe UI", 9, QFont.Weight.DemiBold))
        painter.setPen(QColor(theme.text))
        painter.drawText(caption, ALIGN_CENTER, label.upper())


class FlipReadout(TimeReadout):
    def paintEvent(self, event):
        if self._display is None:
            return
        _label, _seconds, _duration, _accent, theme, fraction = self._display
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        groups = self.time_groups()
        gap = 9
        card_width = (self.width() - 10 - gap * (len(groups) - 1)) / len(groups)
        card_top = 18 if fraction else 23
        for index, (digits, unit) in enumerate(groups):
            card = QRectF(5 + index * (card_width + gap), card_top, card_width, 111)
            self.paint_card(painter, card, digits, unit, theme)

        if fraction:
            fractional = QRectF(0, 155, self.width(), 26)
            self.draw_number(painter, fractional, f".{fraction}", theme.muted, 21)

    def paint_card(self, painter, card, digits, unit, theme):
        fill = QLinearGradient(card.topLeft(), card.bottomLeft())
        fill.setColorAt(0, QColor(theme.flip_top))
        fill.setColorAt(0.49, QColor(theme.flip_top))
        fill.setColorAt(0.50, QColor(theme.flip_bottom))
        fill.setColorAt(1, QColor(theme.flip_bottom))
        painter.setPen(QPen(QColor(theme.border), 1))
        painter.setBrush(fill)
        painter.drawRoundedRect(card, 8, 8)

        self.draw_number(painter, card, digits, theme.text, 82, "Arial")
        seam_y = card.center().y()
        painter.setPen(QPen(QColor(theme.flip_seam), 1.3))
        painter.drawLine(QPointF(card.left() + 1, seam_y), QPointF(card.right() - 1, seam_y))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(theme.flip_seam))
        for x in (card.left() + 2, card.right() - 5):
            painter.drawRoundedRect(QRectF(x, seam_y - 4, 3, 8), 1, 1)

        font = QFont("Segoe UI", 9, QFont.Weight.DemiBold)
        font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 1.4)
        painter.setFont(font)
        painter.setPen(QColor(theme.muted))
        painter.drawText(
            QRectF(card.left(), card.bottom() + 6, card.width(), 18),
            ALIGN_CENTER,
            unit,
        )
