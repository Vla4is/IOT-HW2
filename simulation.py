"""Simulates the wearer's body. Knows nothing about MQTT or the window."""

import random

# The normal (lowest, highest) values for each mode.
RANGES = {
    "sleeping":   {"heart_rate": (48, 58),   "oxygen": (95, 98), "temperature": (36.1, 36.5)},
    "calm":       {"heart_rate": (60, 75),   "oxygen": (96, 99), "temperature": (36.4, 36.8)},
    "exercising": {"heart_rate": (130, 165), "oxygen": (94, 98), "temperature": (37.0, 37.8)},
}

# The largest random change per update for each value.
NOISE = {"heart_rate": 1.5, "oxygen": 0.3, "temperature": 0.05}

# update() is called every 5 seconds. A mode change takes 7 to 12 updates,
# which is 30 to 60 seconds. (7 and not 6, because the first update after a
# button press can come almost immediately.)
MIN_STEPS = 7
MAX_STEPS = 12

BATTERY_DRAIN = 0.1  # percent per update: 100% to 10% takes 75 minutes
BATTERY_EMPTY = 10


class HeartRateSimulator:
    def __init__(self):
        self.mode = "calm"
        self.battery = 100.0
        # Start at a random point inside the calm range.
        self.vitals = {name: random.uniform(low, high)
                       for name, (low, high) in RANGES["calm"].items()}
        # A transition goes from the start values to the target values.
        self.start = {}
        self.target = {}
        self.steps_total = 0
        self.steps_done = 0

    def set_mode(self, mode):
        """Start a gradual transition from the current values to a new mode."""
        if mode == self.mode:
            return
        self.mode = mode
        self.start = dict(self.vitals)
        self.target = {name: random.uniform(low, high)
                       for name, (low, high) in RANGES[mode].items()}
        self.steps_total = random.randint(MIN_STEPS, MAX_STEPS)
        self.steps_done = 0

    def update(self):
        """Move the simulation forward by one update (5 seconds)."""
        if self.steps_done < self.steps_total:
            self._transition_step()
        else:
            self._normal_step()

        self.battery = round(self.battery - BATTERY_DRAIN, 1)
        if self.battery <= BATTERY_EMPTY:
            self.battery = 100.0  # pretend that the wearer charged the device

    def _transition_step(self):
        """Move in a straight line from start to target, plus noise."""
        self.steps_done += 1
        progress = self.steps_done / self.steps_total  # goes from 0.0 to 1.0
        for name in self.vitals:
            distance = self.target[name] - self.start[name]
            value = self.start[name] + distance * progress + self._noise(name)
            if self.steps_done == self.steps_total:
                value = self._keep_in_range(name, value)
            self.vitals[name] = value

    def _normal_step(self):
        """Vary a little inside the range of the current mode."""
        for name, value in self.vitals.items():
            self.vitals[name] = self._keep_in_range(name, value + self._noise(name))

    def _noise(self, name):
        return random.uniform(-NOISE[name], NOISE[name])

    def _keep_in_range(self, name, value):
        low, high = RANGES[self.mode][name]
        return max(low, min(high, value))

    def values(self):
        """Return rounded values. This is exactly what is shown and sent."""
        return {
            "heart_rate": round(self.vitals["heart_rate"]),
            "oxygen": round(self.vitals["oxygen"]),
            "temperature": round(self.vitals["temperature"], 1),
            "battery": round(self.battery),
            "activity": self.mode,
        }
