# Copyright (c) 2026 Artem Vekshin (raskastil)
# SPDX-License-Identifier: MIT

import unittest

from PyQt6.QtCore import QPoint, QRect, QSize

from pomodoro.ui.settings_dialog import settings_position


class SettingsPositionTests(unittest.TestCase):
    def setUp(self):
        self.available = QRect(-1280, 40, 1280, 760)
        self.size = QSize(350, 280)

    def test_prefers_open_side_of_secondary_monitor(self):
        left_timer = QRect(-1260, 180, 346, 440)
        right_timer = QRect(-360, 180, 346, 440)
        self.assertEqual(settings_position(left_timer, self.size, self.available), QPoint(-902, 260))
        self.assertEqual(settings_position(right_timer, self.size, self.available), QPoint(-722, 260))

    def test_clamps_dialog_to_bottom_above_taskbar(self):
        timer = QRect(-360, 500, 346, 440)
        self.assertEqual(settings_position(timer, self.size, self.available), QPoint(-722, 520))

    def test_overlays_timer_when_no_side_fits(self):
        available = QRect(0, 0, 800, 600)
        timer = QRect(225, 85, 346, 440)
        self.assertEqual(settings_position(timer, self.size, available), QPoint(223, 165))


if __name__ == "__main__":
    unittest.main()
