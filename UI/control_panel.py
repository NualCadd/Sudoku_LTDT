import tkinter as tk
from tkinter import ttk


IDLE = "idle"
RUNNING = "running"
PAUSED = "paused"
FINISHED = "finished"


_ENABLED = {
    IDLE: {"start", "step", "reset", "clear", "sample"},
    RUNNING: {"pause", "reset"},
    PAUSED: {"resume", "step", "reset"},
    FINISHED: {"reset"},
}


class ControlPanel:
    

    def __init__(self, parent, initial_speed=50):
        self.frame = ttk.LabelFrame(parent, text="Controls")
        self._buttons = {}
        self._actions = {}

        self._add_button("start", "Start")
        self._add_button("pause", "Pause")
        self._add_button("resume", "Resume")
        self._add_button("step", "Step")
        self._add_button("reset", "Reset")

        ttk.Separator(self.frame, orient="vertical").pack(
            side="left", fill="y", padx=10, pady=6
        )

        self._add_button("clear", "Clear board")
        self._add_button("sample", "Sample")

        ttk.Separator(self.frame, orient="vertical").pack(
            side="left", fill="y", padx=10, pady=6
        )

        
        ttk.Label(self.frame, text="Speed:").pack(side="left", padx=(10, 5))

        self._speed_var = tk.DoubleVar(value=initial_speed)

        self.speed_slider = ttk.Scale(
            self.frame,
            from_=1,
            to=100,
            orient="horizontal",
            length=220,
            variable=self._speed_var,
            command=self._on_speed_moved
        )
        self.speed_slider.pack(side="left", padx=5)

        self._speed_label = ttk.Label(self.frame, width=4)
        self._speed_label.pack(side="left", padx=(0, 10))
        self._update_speed_label()

        self.set_state(IDLE)

    def _add_button(self, name, text):
        button = ttk.Button(
            self.frame,
            text=text,
            command=lambda: self._fire(name)
        )
        button.pack(side="left", padx=6, pady=10)
        self._buttons[name] = button

    def _fire(self, name):
        callback = self._actions.get(name)

        if callback is not None:
            callback()

    def bind_actions(self, **actions):
        """start, pause, resume, step, reset, clear, sample, speed_changed"""
        self._actions.update(actions)

    def get_speed(self):
        return int(round(self._speed_var.get()))

    def _update_speed_label(self):
        self._speed_label.config(text=str(self.get_speed()))

    def _on_speed_moved(self, _value):
        self._update_speed_label()
        self._fire("speed_changed")

    def set_state(self, state):
        enabled = _ENABLED[state]

        for name, button in self._buttons.items():
            button.state(["!disabled"] if name in enabled else ["disabled"])
