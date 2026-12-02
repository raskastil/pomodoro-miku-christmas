# Copyright (c) 2026 Artem Vekshin (raskastil)
# SPDX-License-Identifier: MIT

import math

from PyQt6.QtCore import QElapsedTimer, QPointF, QRectF, Qt, QTimer
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen, QRadialGradient
from PyQt6.QtWidgets import QWidget


class ChristmasGarland(QWidget):
    COLORS = ("#65f5df", "#ff647c", "#ffe29a", "#a9f6b3", "#fdaed7")
    ANIMATED_EFFECTS = ("Glow", "Twinkle", "Chase")

    def __init__(self, parent):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground)
        self.effect = "Glow"
        self.speed = 1.0
        self.enabled = True
        self.elapsed = QElapsedTimer()
        self._position = 0.0
        self.animation = QTimer(self)
        self.animation.setInterval(33)
        self.animation.timeout.connect(self.update)
        self.wire = QPainterPath()
        self.lights = []
        self.colors = tuple(QColor(color) for color in self.COLORS)

    def configure(self, effect: str, speed: float, enabled: bool = True):
        speed = max(0.25, min(speed, 3.0))
        if (effect, speed, enabled) == (self.effect, self.speed, self.enabled):
            return
        self._stop_animation()
        self.effect = effect
        self.speed = speed
        self.enabled = enabled
        self.setVisible(enabled and effect != "Off")
        self._start_animation()
        self.update()

    def _time(self):
        if self.elapsed.isValid():
            return self._position + self.elapsed.elapsed() / 1000 * self.speed
        return self._position

    def _start_animation(self):
        if self.enabled and self.isVisible() and self.effect in self.ANIMATED_EFFECTS:
            if not self.animation.isActive():
                self.elapsed.start()
                self.animation.start()

    def _stop_animation(self):
        self._position = self._time()
        self.elapsed.invalidate()
        self.animation.stop()

    def showEvent(self, event):
        super().showEvent(event)
        self._start_animation()

    def hideEvent(self, event):
        self._stop_animation()
        super().hideEvent(event)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        right, bottom = self.width() - 10, self.height() - 9
        x_mid, y_mid = self.width() / 2, self.height() / 2
        wire = QPainterPath(QPointF(24, 10))
        wire.cubicTo(x_mid * 0.6, 9, x_mid * 0.6, 15, x_mid, 14)
        wire.cubicTo(x_mid * 1.4, 15, x_mid * 1.4, 9, right - 14, 10)
        wire.quadTo(right, 10, right, 24)
        wire.cubicTo(right - 6, y_mid * 0.5, right + 5, y_mid * 1.5, right, bottom - 14)
        wire.quadTo(right, bottom, right - 14, bottom)
        wire.cubicTo(x_mid * 1.4, bottom - 5, x_mid * 0.6, bottom - 5, 24, bottom)
        wire.quadTo(10, bottom, 10, bottom - 14)
        wire.cubicTo(5, y_mid * 1.5, 16, y_mid * 0.5, 10, 24)
        wire.quadTo(10, 10, 24, 10)
        wire.closeSubpath()
        self.wire = wire
        length = wire.length()
        count = round(length / 29)
        self.lights = []
        for index in range(count):
            position = wire.percentAtLength(length * (index + 0.5) / count)
            point = wire.pointAtPercent(position)
            self.lights.append((point, -wire.angleAtPercent(position)))

    def paintEvent(self, event):
        if not self.enabled or self.effect == "Off":
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor("#537363"), 1.35))
        painter.drawPath(self.wire)
        painter.setPen(Qt.PenStyle.NoPen)
        seconds = self._time()
        for index, (point, angle) in enumerate(self.lights):
            color, pulse = self.light_appearance(index, seconds)
            self.paint_bulb(painter, point, angle, color, pulse)

    def light_appearance(self, index, seconds):
        if self.effect == "Glow":
            color = self.blend_colors(seconds * 0.48 + index * 0.77)
            pulse = 0.5 + 0.5 * math.sin(seconds * 3.2 - index * 0.91)
        elif self.effect == "Twinkle":
            color = self.colors[index % len(self.colors)]
            wave = 0.5 + 0.5 * math.sin(seconds * (1.7 + index % 5 * 0.19) + index * 2.4)
            pulse = 0.23 + 0.77 * wave**4
        elif self.effect == "Chase":
            color = self.blend_colors(seconds * 0.38 + index * 0.56)
            count = len(self.lights)
            distance = (index - seconds * 8 + count / 2) % count - count / 2
            width = 4.5 if distance < 0 else 1.8
            pulse = 0.12 + 0.88 * math.exp(-(distance / width) ** 2)
        else:
            color = self.colors[index % len(self.colors)]
            pulse = 0.55
        return color, pulse

    def blend_colors(self, phase):
        first = math.floor(phase)
        mix = (1 - math.cos(math.pi * (phase - first))) / 2
        before = self.colors[first % len(self.colors)]
        after = self.colors[(first + 1) % len(self.colors)]
        return QColor.fromRgbF(
            before.redF() + (after.redF() - before.redF()) * mix,
            before.greenF() + (after.greenF() - before.greenF()) * mix,
            before.blueF() + (after.blueF() - before.blueF()) * mix,
        )

    @staticmethod
    def paint_bulb(painter, point, angle, color, pulse):
        painter.save()
        painter.translate(point)
        painter.rotate(angle)
        glow_point = QPointF(0, 4)
        radius = 8.5 + 3 * pulse
        glow = QRadialGradient(glow_point, radius)
        halo = QColor(color)
        halo.setAlphaF(0.24 + 0.34 * pulse)
        glow.setColorAt(0, halo)
        halo.setAlphaF(0.07 + 0.12 * pulse)
        glow.setColorAt(0.5, halo)
        halo.setAlpha(0)
        glow.setColorAt(1, halo)
        painter.setBrush(glow)
        painter.drawEllipse(glow_point, radius, radius)
        painter.setBrush(QColor("#5e7c6d"))
        painter.drawRoundedRect(QRectF(-2.2, -1.6, 4.4, 3.4), 1.1, 1.1)
        painter.setBrush(color.lighter(round(106 + 27 * pulse)))
        painter.drawRoundedRect(QRectF(-3, 1, 6, 7.3), 2.8, 2.8)
        glass = QColor("#fffde8")
        glass.setAlphaF(0.28 + 0.3 * pulse)
        painter.setBrush(glass)
        painter.drawEllipse(QRectF(-1.6, 2.1, 2.3, 3.1))
        painter.restore()
