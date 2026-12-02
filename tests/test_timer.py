# Copyright (c) 2026 Artem Vekshin (raskastil)
# SPDX-License-Identifier: MIT

import unittest

from pomodoro.models.timer import SECOND, TimerState


class TimerStateTests(unittest.TestCase):
    def test_stopwatch_preserves_subseconds_between_pauses(self):
        state = TimerState(None)
        state.start(10 * SECOND)
        state.pause(10 * SECOND + 123_456_000)
        self.assertEqual(state.fraction_at(20 * SECOND, 6), "123456")
        state.start(20 * SECOND)
        now = 21 * SECOND + 876_543_999
        self.assertEqual(state.seconds_at(now), 1)
        self.assertEqual(state.fraction_at(now, 3), "999")
        self.assertEqual(state.fraction_at(now + 1, 6), "000000")
        self.assertEqual(state.seconds_at(now + 1), 2)

    def test_countdown_rounds_up_and_finishes_only_once(self):
        state = TimerState(3)
        state.start(100)
        self.assertEqual(state.seconds_at(SECOND + 101), 2)
        self.assertFalse(state.finish_if_due(3 * SECOND + 99))
        end = 3 * SECOND + 100
        self.assertTrue(state.finish_if_due(end))
        self.assertEqual(state.seconds_at(end), 0)
        self.assertFalse(state.finish_if_due(end + 1))
        state.start(end + 1)
        self.assertEqual(state.seconds_at(end + 1), 3)

    def test_countdown_pauses_and_zero_cannot_start(self):
        state = TimerState(1)
        state.start(0)
        state.pause(SECOND // 2)
        self.assertTrue(state.paused)
        self.assertFalse(state.finish_if_due(2 * SECOND))
        state.start(2 * SECOND)
        self.assertTrue(state.finish_if_due(5 * SECOND // 2))
        empty = TimerState(0)
        empty.start(0)
        self.assertFalse(empty.running)


if __name__ == "__main__":
    unittest.main()
