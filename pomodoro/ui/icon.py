# Copyright (c) 2026 Artem Vekshin (raskastil)
# SPDX-License-Identifier: MIT

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QIcon, QPainter, QPainterPath, QPen, QPixmap


def timer_icon():
    pixmap = QPixmap(64, 64)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor("#142d28"))
    painter.drawRoundedRect(QRectF(1, 1, 62, 62), 15, 15)
    pen = QPen(QColor("#7be8d6"), 5)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    painter.setPen(pen)
    painter.drawEllipse(QRectF(12, 17, 40, 37))
    painter.drawLine(QPointF(32, 25), QPointF(32, 36))
    painter.drawLine(QPointF(32, 36), QPointF(41, 39))
    hat = QPainterPath(QPointF(14, 23))
    hat.cubicTo(QPointF(18, 8), QPointF(32, 4), QPointF(42, 8))
    hat.lineTo(QPointF(41, 13))
    hat.lineTo(QPointF(33, 13))
    hat.lineTo(QPointF(34, 20))
    hat.closeSubpath()
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor("#d44e68"))
    painter.drawPath(hat)
    painter.setBrush(QColor("#f4fcf8"))
    painter.drawRoundedRect(QRectF(12, 19, 24, 6), 3, 3)
    painter.drawEllipse(QRectF(39, 6, 8, 8))
    painter.end()
    return QIcon(pixmap)
