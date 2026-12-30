import ctypes
from tkinter import messagebox

from control_panel import IDLE, RUNNING, PAUSED, FINISHED


EVENT_NONE = 0
EVENT_SELECT = 1
EVENT_CONFLICT = 2
EVENT_ASSIGN = 3
EVENT_UNASSIGN = 4
EVENT_DEADEND = 5
EVENT_SOLVED = 6
EVENT_FAILED = 7


MAX_BATCH = 256     
MIN_TICK_MS = 15    

SAMPLES = [
    ("easy",
     "530070000600195000098000060800060003400803001700020006060000280000419005000080079"),
    ("hard",
     "800000000003600000070090200050007000000045700000100030001000068008500010090000400"),
]


class SolverEvent(ctypes.Structure):
    _fields_ = [
        ("type", ctypes.c_int),
        ("vertex", ctypes.c_int),
        ("color", ctypes.c_int),
        ("other", ctypes.c_int),
        ("depth", ctypes.c_int),
        ("step", ctypes.c_int),
    ]


def bind_solver_api(cpp):
    
    cpp.Solver_Init.argtypes = []
    cpp.Solver_Init.restype = ctypes.c_int

    cpp.Solver_StepN.argtypes = [ctypes.POINTER(SolverEvent), ctypes.c_int]
    cpp.Solver_StepN.restype = ctypes.c_int

    cpp.Solver_Reset.argtypes = []
    cpp.Solver_Reset.restype = None

    cpp.Solver_GetState.argtypes = []
    cpp.Solver_GetState.restype = ctypes.c_int

    cpp.Solver_GetColor.argtypes = [ctypes.c_int]
    cpp.Solver_GetColor.restype = ctypes.c_int

    cpp.Solver_GetStepCount.argtypes = []
    cpp.Solver_GetStepCount.restype = ctypes.c_int


def speed_to_timing(speed):
    
    t = (max(1, min(100, speed)) - 1) / 99
    delay = 1000 * (0.0001 ** t)        # 1000 ms -> 0.1 ms

    if delay >= MIN_TICK_MS:
        return int(delay), 1

    return MIN_TICK_MS, max(1, min(MAX_BATCH, round(MIN_TICK_MS / delay)))


class SolverController:
    

    def __init__(self, root, cpp, sudoku, graph_ui, panel, set_status):
        self.root = root
        self.cpp = cpp
        self.sudoku = sudoku
        self.graph_ui = graph_ui
        self.panel = panel
        self.set_status = set_status

        self.state = IDLE
        self._job = None
        self._backtracks = 0
        self._sample_index = 0
        self._buffer = (SolverEvent * MAX_BATCH)()
        self._neighbors = self._load_neighbors()

        panel.bind_actions(
            start=self.start,
            pause=self.pause,
            resume=self.resume,
            step=self.step,
            reset=self.reset,
            clear=self.clear_board,
            sample=self.load_sample,
            speed_changed=self.on_speed_changed,
        )

        self._set_state(IDLE)

   
    def start(self):
        if self.state != IDLE or not self._prepare():
            return

        self._set_state(RUNNING)
        self._schedule()

    def pause(self):
        if self.state != RUNNING:
            return

        self._cancel()
        self._set_state(PAUSED)
        self.set_status("Status: Paused")

    def resume(self):
        if self.state != PAUSED:
            return

        self._set_state(RUNNING)
        self._schedule()

    def step(self):
        if self.state == IDLE:
            if not self._prepare():
                return

            self._set_state(PAUSED)
        elif self.state != PAUSED:
            return

        self._advance(1)

    def reset(self):
        self._cancel()

        if self.cpp is not None:
            self.cpp.Solver_Reset()

        self.sudoku.clear_solution()
        self.sudoku.lock(False)
        self.graph_ui.clear_transient()
        self.graph_ui.reset_values(self.sudoku.get_givens())

        self._set_state(IDLE)
        self.set_status("Status: Ready")

    def clear_board(self):
        if self.state != IDLE:
            return

        self.sudoku.clear_all()
        self.graph_ui.reset_values()
        self._sync_board([0] * 81)
        self.set_status("Status: Ready")

    def load_sample(self):
        if self.state != IDLE:
            return

        name, text = SAMPLES[self._sample_index % len(SAMPLES)]
        self._sample_index += 1

        givens = [int(ch) for ch in text]

        self.sudoku.set_givens(givens)
        self.graph_ui.reset_values(givens)
        self._sync_board(givens)
        self.set_status(f"Status: Loaded sample '{name}'")

    def on_speed_changed(self):
        
        if self.state == RUNNING:
            self._cancel()
            self._schedule()

    
    def _prepare(self):
        if self.cpp is None:
            messagebox.showerror("DLL Error", "Chưa load được sudoku.dll")
            return False

        givens = self.sudoku.get_givens()
        self._sync_board(givens)
        self.graph_ui.reset_values(givens)

        conflicts = self.cpp.Solver_Init()

        if conflicts:
            messagebox.showerror(
                "Đề bài không hợp lệ",
                f"Có {conflicts} ô cho sẵn bị trùng hàng / cột / khối 3x3.\n"
                "Hãy sửa lại trước khi giải."
            )
            return False

        self.sudoku.clear_transient()
        self.graph_ui.clear_transient()
        self.sudoku.lock(True)
        self._backtracks = 0

        self.set_status("Status: Running")
        return True

    def _schedule(self):
        delay, _ = speed_to_timing(self.panel.get_speed())
        self._job = self.root.after(delay, self._tick)

    def _cancel(self):
        if self._job is not None:
            self.root.after_cancel(self._job)
            self._job = None

    def _tick(self):
        self._job = None

        if self.state != RUNNING:
            return

        _, batch = speed_to_timing(self.panel.get_speed())

        if not self._advance(batch) and self.state == RUNNING:
            self._schedule()

    def _advance(self, count):
        """Chạy tối đa `count` bước, vẽ kết quả. Trả về True nếu đã kết thúc."""
        produced = self.cpp.Solver_StepN(self._buffer, count)

        events = [
            (e.type, e.vertex, e.color, e.other, e.depth, e.step)
            for e in self._buffer[:produced]
        ]

        if not events:
            return False

        self._render(events)

        if events[-1][0] in (EVENT_SOLVED, EVENT_FAILED):
            self._finish(events[-1])
            return True

        return False

    def _finish(self, event):
        self._cancel()
        self._set_state(FINISHED)

        etype, _, _, _, _, step = event

        if etype == EVENT_SOLVED:
            text = (f"Status: Đã giải xong! {step} bước, "
                    f"quay lui {self._backtracks} lần")
            self.sudoku.set_status("Sudoku: Solved", "green")
            self.set_status(text)
        else:
            self.sudoku.set_status("Sudoku: Không có lời giải", "red")
            self.set_status(
                f"Status: Không có lời giải ({step} bước, "
                f"quay lui {self._backtracks} lần)"
            )
            messagebox.showwarning(
                "Vô nghiệm", "Đề bài này không có lời giải."
            )

   
    def _render(self, events):
        self.sudoku.clear_transient()
        self.graph_ui.clear_transient()

       
        changes = {}

        for etype, vertex, color, _, _, _ in events:
            if etype == EVENT_ASSIGN:
                changes[vertex] = color
            elif etype == EVENT_UNASSIGN:
                changes[vertex] = 0
            elif etype in (EVENT_DEADEND, EVENT_FAILED):
                self._backtracks += 1

        for vertex, value in changes.items():
            self.sudoku.set_solver_value(vertex, value)
            self.graph_ui.update_vertex_value(vertex, value)

       
        etype, vertex, color, other, depth, step = events[-1]

        if vertex >= 0 and etype not in (EVENT_FAILED,):
            neighbors = self._neighbors[vertex]
            self.sudoku.show_current(vertex, neighbors)
            self.graph_ui.show_current(vertex, neighbors)

            if etype == EVENT_CONFLICT:
                self.sudoku.show_trying(vertex, color, other)
                self.graph_ui.show_trying(vertex, color, other)
            elif etype == EVENT_DEADEND:
                self.sudoku.show_deadend(vertex)
                self.graph_ui.show_deadend(vertex)

        self.set_status(
            f"{self._describe(events[-1])}   |   Bước {step}   |   "
            f"Độ sâu {depth}   |   Quay lui {self._backtracks}"
        )

    @staticmethod
    def _describe(event):
        etype, vertex, color, other, _, _ = event
        row, col = divmod(vertex, 9) if vertex >= 0 else (0, 0)
        cell = f"đỉnh {vertex} (hàng {row + 1}, cột {col + 1})"

        if etype == EVENT_SELECT:
            return f"Chọn {cell}"
        if etype == EVENT_CONFLICT:
            return f"Thử màu {color} cho {cell}: trùng với đỉnh kề {other}"
        if etype == EVENT_ASSIGN:
            return f"Gán màu {color} cho {cell}"
        if etype == EVENT_UNASSIGN:
            return f"Quay lui: gỡ màu {color} khỏi {cell}"
        if etype == EVENT_DEADEND:
            return f"{cell} hết màu hợp lệ"
        if etype == EVENT_SOLVED:
            return "Hoàn tất"
        return ""

   
    def _set_state(self, state):
        self.state = state
        self.panel.set_state(state)

    def _sync_board(self, givens):
        
        if self.cpp is None:
            return

        for vertex, value in enumerate(givens):
            self.cpp.SetCell(vertex // 9, vertex % 9, value)

    def _load_neighbors(self):
        if self.cpp is None:
            return [[] for _ in range(81)]

        neighbors = []

        for vertex in range(81):
            count = self.cpp.GetNeighborCount(vertex)
            neighbors.append([
                self.cpp.GetNeighborAt(vertex, i) for i in range(count)
            ])

        return neighbors
