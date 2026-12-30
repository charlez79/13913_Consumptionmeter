"""Charlez 13913. All internal energy values are in Wh."""
import datetime
import time


def periods(timestamp):
    local = time.localtime(timestamp)
    day = datetime.date(*local[:3])
    # Distinguish the two occurrences of the same hour in autumn.
    hour = int(timestamp) - local.tm_min * 60 - local.tm_sec
    return (hour, day.toordinal(), day.toordinal() - day.weekday(),
            day.year * 12 + day.month, day.year)


class LogicModule:
    def __init__(self, hsl3):
        self.fw = hsl3

    def on_init(self, inputs, store):
        # 1 baseline, 2..6 accumulated Wh, 7..11 period identifiers, 12..16 previous Wh
        self.state = [store[i].value for i in range(1, 17)]
        self.pending = None
        self.accepted_at = None
        self.sent = [None] * 10
        initial = inputs[1].value
        # Ignore startup placeholders when restoring a saved baseline.
        self.update(initial if self.state[0] < 0 and initial != 0 else None)
        self.schedule()

        self.interval = 0
        self.configure(inputs[2].value)

    def configure(self, value):
        seconds = 0
        if isinstance(value, (int, float)) and 1 <= value <= 86400 and int(value) == value:
            seconds = int(value)
        if seconds != self.interval:
            self.interval = seconds
            self.fw.set_timer(2, seconds)

    def schedule(self):
        self.fw.set_timer(1, max(1, 60 - time.localtime().tm_sec))

    def on_timer(self, timer):
        self.update(None)
        if timer[1].changed:
            self.schedule()
        if timer[2].changed and self.interval:
            # Always-send output drives an Expert query command, never E1.
            self.fw.set_timer(2, self.interval)
            self.fw.set_output(11, 1)

    def on_calc(self, inputs):
        self.configure(inputs[2].value)
        if inputs[1].changed:
            self.update(inputs[1].value)

    @staticmethod
    def limit(now, stamp):
        elapsed = 600 if stamp is None else max(0, now - stamp)
        return 100 + 10 * min(elapsed, 86400)

    def advance(self, state, value, now):
        if not isinstance(value, (int, float)) or not 0 < value < 1e15:
            return 0
        old = state[0]
        delta = value - old
        if not 0 < old < 1e15:
            delta = 0
        elif not 0 <= delta <= self.limit(now, self.accepted_at):
            # A single suspect reading must never overwrite the saved baseline.
            if self.pending is None:
                self.pending = (value, now)
                return 0
            candidate, since = self.pending
            if value == candidate:
                return 0
            if ((candidate < old) != (value < old) or
                    not 0 < value - candidate <= self.limit(now, since)):
                self.pending = (value, now)
                return 0
            delta = value - candidate
        self.pending = None
        self.accepted_at = now
        state[0] = value
        return delta

    def update(self, reading):
        state = self.state[:]
        now = time.time()
        increment = self.advance(state, reading, now)
        for i, key in enumerate(periods(now)):
            if key != state[6+i]:
                # Do not present an older period as the immediately preceding one.
                step = (3600, 1, 7, 1, 1)[i]
                adjacent = state[6+i] > 0 and key - state[6+i] == step
                state[11+i] = state[1+i] if adjacent else 0
                state[6+i] = key
                state[1+i] = 0
            state[1+i] += increment
        for i, value in enumerate(state):
            if value != self.state[i]:
                self.fw.set_store(i+1, value)
        self.state = state
        for i, wh in enumerate(state[1:6] + state[11:16]):
            kwh = round(wh / 1000.0, 6)
            if kwh != self.sent[i]:
                self.fw.set_output(i+1, kwh)
                self.sent[i] = kwh
