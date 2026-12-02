# Copyright (c) 2026 Artem Vekshin (raskastil)
# SPDX-License-Identifier: MIT

from dataclasses import dataclass


SECOND = 1_000_000_000
PHASES = {"Focus": 25 * 60, "Short break": 5 * 60, "Long break": 15 * 60}


@dataclass
class TimerState:
    duration: int | None
    elapsed_ns: int = 0
    started_ns: int | None = None

    @property
    def running(self):
        return self.started_ns is not None

    @property
    def paused(self):
        return (
            not self.running and self.elapsed_ns > 0
            and (self.duration is None or self.elapsed_ns < self.duration * SECOND)
        )

    def elapsed_at(self, now):
        return self.elapsed_ns + (now - self.started_ns if self.started_ns is not None else 0)

    def seconds_at(self, now):
        elapsed = self.elapsed_at(now)
        if self.duration is None:
            return elapsed // SECOND
        remaining = max(0, self.duration * SECOND - elapsed)
        return (remaining + SECOND - 1) // SECOND

    def fraction_at(self, now, digits):
        if not digits:
            return ""
        subseconds = self.elapsed_at(now) % SECOND
        return f"{subseconds // (10 ** (9 - digits)):0{digits}d}"

    def start(self, now):
        if self.running or self.duration == 0:
            return
        if self.duration is not None and self.elapsed_ns == self.duration * SECOND:
            self.elapsed_ns = 0
        self.started_ns = now

    def pause(self, now):
        self.elapsed_ns = self.elapsed_at(now)
        self.started_ns = None

    def finish_if_due(self, now):
        if not self.running or self.duration is None or self.elapsed_at(now) < self.duration * SECOND:
            return False
        self.elapsed_ns = self.duration * SECOND
        self.started_ns = None
        return True
