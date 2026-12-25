"""The Tkinter window. Runs in the main thread and controls the timing."""

import tkinter as tk

UPDATE_MS = 5000  # new simulated values every 5 seconds
STATUS_MS = 500   # check the MQTT status twice per second

# Mode name -> (button text, colour when active)
MODES = {
    "sleeping": ("Sleep", "#5c6bc0"),
    "calm": ("Calm", "#2e7d32"),
    "exercising": ("Exercise", "#c62828"),
}

# Key in the values -> (label, unit)
ROWS = {
    "heart_rate": ("Heart rate", "bpm"),
    "oxygen": ("Blood oxygen", "%"),
    "temperature": ("Body temperature", "°C"),
    "battery": ("Battery", "%"),
    "activity": ("Current mode", ""),
}


class MonitorWindow:
    def __init__(self, simulator, publisher):
        self.simulator = simulator
        self.publisher = publisher

        self.root = tk.Tk()
        self.root.title("Mock Heart Rate Monitor")
        self.root.resizable(False, False)
        self._build_widgets()

        self._show_and_publish()
        self._check_status()
        self.root.after(UPDATE_MS, self._tick)

    def _build_widgets(self):
        # One row per value: the name on the left, the live value on the right.
        self.value_labels = {}
        for row, (key, (text, _unit)) in enumerate(ROWS.items()):
            tk.Label(self.root, text=text, font=("Segoe UI", 12)).grid(
                row=row, column=0, sticky="w", padx=15, pady=4)
            label = tk.Label(self.root, font=("Segoe UI", 14, "bold"))
            label.grid(row=row, column=1, columnspan=2, sticky="e", padx=15)
            self.value_labels[key] = label

        self.buttons = {}
        for column, (mode, (text, _colour)) in enumerate(MODES.items()):
            # mode=mode stores the current mode in the function. Without it,
            # every button would use the last mode of the loop.
            button = tk.Button(self.root, text=text, width=11, font=("Segoe UI", 11),
                               command=lambda mode=mode: self._press(mode))
            button.grid(row=len(ROWS), column=column, padx=6, pady=12)
            self.buttons[mode] = button
        self.normal_colour = self.buttons["calm"].cget("background")

        self.status_label = tk.Label(self.root, font=("Segoe UI", 10))
        self.status_label.grid(row=len(ROWS) + 1, column=0, columnspan=3, pady=(0, 10))

    def _press(self, mode):
        """A button was pressed: change the mode and publish it immediately."""
        self.simulator.set_mode(mode)
        self._show_and_publish()

    def _tick(self):
        """Runs every 5 seconds."""
        # after() plans the next call and returns at once. time.sleep() would
        # freeze the window instead.
        self.root.after(UPDATE_MS, self._tick)
        self.simulator.update()
        self._show_and_publish()

    def _show_and_publish(self):
        values = self.simulator.values()
        for key, label in self.value_labels.items():
            label.config(text=f"{values[key]} {ROWS[key][1]}")
        for mode, button in self.buttons.items():
            if mode == values["activity"]:
                button.config(bg=MODES[mode][1], fg="white", relief="sunken")
            else:
                button.config(bg=self.normal_colour, fg="black", relief="raised")
        self.publisher.publish_state(values)

    def _check_status(self):
        """Read the MQTT status here, because MQTT may not touch the window."""
        connected = self.publisher.connected.is_set()
        self.status_label.config(text=f"MQTT: {self.publisher.status}",
                                 fg="#2e7d32" if connected else "#c62828")
        self.root.after(STATUS_MS, self._check_status)

    def run(self):
        """Show the window. Returns when the user closes it."""
        self.root.mainloop()
