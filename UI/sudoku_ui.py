import tkinter as tk

EMPTY, GIVEN, SOLVER = "empty", "given", "solver"


class SudokuUI:
    BG_FRAME = "#141519"
    BG_NORMAL = "#1B1E26"
    BG_SOLVER = "#1E2D42"
    BG_CONFLICT = "#4C1D24"
    BG_NEIGHBOR = "#1B332C"
    BG_SELECTED = "#3B3219"
    BG_CONTEXT = "#232936"
    BG_CURRENT = "#3D3518"
    BG_TRY = "#3F291A"
    BG_BAD = "#5C1D28"
    BORDER_NORMAL = "#2E3440"
    BORDER_BLOCK = "#64748B"

    FG_GIVEN = "#F8FAFC"
    FG_SOLVER = "#38BDF8"
    FG_TRY = "#FDBA74"
    FG_CONFLICT = "#FDA4AF"

    NUMBER_COLORS = {
        1: "#F87171",
        2: "#FB923C",
        3: "#FACC15",
        4: "#4ADE80",
        5: "#2DD4BF",
        6: "#38BDF8",
        7: "#818CF8",
        8: "#C084FC",
        9: "#F472B6",
    }

    def __init__(self, parent, on_cell_changed=None, on_cell_selected=None):
        self.parent = parent
        self.entries = []
        self.entry_positions = {}

        self.on_cell_changed = on_cell_changed
        self.on_cell_selected = on_cell_selected

        self.selected_vertex = -1
        self.highlighted_neighbors = set()
        self.conflict_vertices = set()
        self.color_tint_enabled = False

        self.values = [0] * 81
        self.kinds = [EMPTY] * 81
        self._vars = []
        self._transient = set()

        self.frame = tk.Frame(parent, bg=self.BG_FRAME, padx=6, pady=6)
        self.frame.pack(padx=10, pady=(10, 4))

        self.status_label = tk.Label(
            parent,
            text="Sudoku: Ready",
            bg=self.BG_FRAME,
            font=("Consolas", 11, "bold"),
            fg="#4ADE80",
        )
        self.status_label.pack(pady=(2, 6))

        self.create_board()

    def create_board(self):
        for row in range(9):
            entry_row = []

            for col in range(9):
                var = tk.StringVar()

                cell_border = tk.Frame(
                    self.frame,
                    bg=self.BORDER_BLOCK if (row % 3 == 0 or col % 3 == 0) else self.BORDER_NORMAL,
                    padx=(2 if col % 3 == 0 else 1),
                    pady=(2 if row % 3 == 0 else 1),
                )
                cell_border.grid(
                    row=row,
                    column=col,
                    padx=(2 if col % 3 == 0 else 0),
                    pady=(2 if row % 3 == 0 else 0),
                )

                entry = tk.Entry(
                    cell_border,
                    width=3,
                    font=("Consolas", 18, "bold"),
                    justify="center",
                    relief="flat",
                    bd=0,
                    insertbackground="#FACC15",
                    textvariable=var,
                    readonlybackground=self.BG_NORMAL,
                )

                validate_cmd = (
                    self.frame.register(self.validate_input),
                    "%P",
                    "%W",
                )

                entry.config(
                    validate="key",
                    validatecommand=validate_cmd,
                )

                entry.pack(ipady=6, ipadx=2)

                self.entry_positions[entry] = (row, col)
                self._vars.append(var)

                entry.bind("<KeyRelease>", self.on_entry_changed)
                entry.bind("<Button-1>", self.on_entry_clicked, add="+")

                entry_row.append(entry)

            self.entries.append(entry_row)

    def validate_input(self, proposed, widget_name):
        if proposed == "":
            return True

        if len(proposed) == 1 and proposed in "123456789":
            return True

        self.status_label.config(
            text="Chỉ được nhập số từ 1 đến 9!",
            fg="#FACC15",
        )

        return False

    def _entry(self, vertex):
        return self.entries[vertex // 9][vertex % 9]

    def _paint(self, vertex, bg=None, fg=None):
        entry = self._entry(vertex)

        if bg is not None:
            entry.config(bg=bg, readonlybackground=bg)

        if fg is not None:
            entry.config(fg=fg)

    def _apply_look(self, vertex):
        if vertex in self.conflict_vertices:
            fg = self.FG_CONFLICT
            bg = self.BG_CONFLICT
        elif vertex == self.selected_vertex:
            fg = self.NUMBER_COLORS.get(self.values[vertex], "#FACC15")
            bg = self.BG_SELECTED
        elif vertex in self.highlighted_neighbors:
            fg = self.NUMBER_COLORS.get(self.values[vertex], self.FG_GIVEN) if self.color_tint_enabled else self.FG_GIVEN
            bg = self.BG_NEIGHBOR
        elif self.kinds[vertex] == SOLVER:
            fg = self.FG_SOLVER
            bg = self.BG_SOLVER
        else:
            val = self.values[vertex]
            fg = self.NUMBER_COLORS.get(val, self.FG_GIVEN) if (self.color_tint_enabled and val) else self.FG_GIVEN
            bg = self.BG_NORMAL

        self._paint(vertex, bg, fg)

    def _restore(self, vertex):
        value = self.values[vertex]
        self._vars[vertex].set(str(value) if value else "")
        self._apply_look(vertex)

    def _mark(self, vertex, bg, fg=None, text=None):
        self._transient.add(vertex)
        self._paint(vertex, bg, fg)

        if text is not None:
            self._vars[vertex].set(text)

    def set_status(self, text, color="#4ADE80"):
        color_map = {
            "green": "#4ADE80",
            "red": "#FB7185",
            "orange": "#FACC15",
        }
        self.status_label.config(text=text, fg=color_map.get(color, color))

    def clear_transient(self):
        for vertex in self._transient:
            self._restore(vertex)

        self._transient.clear()

    def show_current(self, vertex, neighbors=()):
        for neighbor in neighbors:
            self._mark(neighbor, self.BG_CONTEXT)

        self._mark(vertex, self.BG_CURRENT, "#FACC15")

    def show_trying(self, vertex, value, conflict_vertex=-1):
        self._mark(vertex, self.BG_TRY, self.FG_TRY, str(value))

        if conflict_vertex >= 0:
            self._mark(conflict_vertex, self.BG_BAD, self.FG_CONFLICT)

    def show_deadend(self, vertex):
        self._mark(vertex, self.BG_BAD, self.FG_CONFLICT)

    def set_solver_value(self, vertex, value):
        self.values[vertex] = value
        self.kinds[vertex] = SOLVER if value else EMPTY
        self._transient.discard(vertex)
        self._restore(vertex)

    def clear_solution(self):
        for vertex in range(81):
            if self.kinds[vertex] == SOLVER:
                self.values[vertex] = 0
                self.kinds[vertex] = EMPTY

        self._transient.clear()

        for vertex in range(81):
            self._restore(vertex)

        self.check_sudoku()

    def set_givens(self, values):
        for vertex in range(81):
            self.values[vertex] = values[vertex]
            self.kinds[vertex] = GIVEN if values[vertex] else EMPTY

        self._transient.clear()

        for vertex in range(81):
            self._restore(vertex)

        self.check_sudoku()

    def clear_all(self):
        self.set_givens([0] * 81)

    def get_givens(self):
        return [
            self.values[v] if self.kinds[v] == GIVEN else 0
            for v in range(81)
        ]

    def lock(self, locked):
        state = "readonly" if locked else "normal"

        for row in self.entries:
            for entry in row:
                entry.config(state=state)

    def get_value(self, row, col):
        return self.entries[row][col].get()

    def is_valid_cell(self, row, col):
        value = self.get_value(row, col)

        if value == "":
            return True

        for c in range(9):
            if c != col and self.get_value(row, c) == value:
                return False

        for r in range(9):
            if r != row and self.get_value(r, col) == value:
                return False

        box_row = (row // 3) * 3
        box_col = (col // 3) * 3

        for r in range(box_row, box_row + 3):
            for c in range(box_col, box_col + 3):
                if (r != row or c != col):
                    if self.get_value(r, c) == value:
                        return False

        return True

    def check_sudoku(self, event=None):
        self.conflict_vertices.clear()

        for row in range(9):
            for col in range(9):
                vertex = row * 9 + col

                if self.get_value(row, col) != "" and not self.is_valid_cell(row, col):
                    self.conflict_vertices.add(vertex)

        for vertex in range(81):
            self._apply_look(vertex)

        conflict_count = len(self.conflict_vertices)
        if conflict_count > 0:
            self.set_status(
                f"Conflict: Phát hiện {conflict_count} ô bị trùng!",
                "red",
            )
        else:
            self.set_status("Sudoku: Valid", "green")

    def on_entry_changed(self, event):
        if str(event.widget.cget("state")) != "normal":
            return

        row, col = self.entry_positions[event.widget]
        vertex = row * 9 + col

        text = event.widget.get()
        value = int(text) if text else 0

        self.values[vertex] = value
        self.kinds[vertex] = GIVEN if value else EMPTY

        self.check_sudoku()

        if self.on_cell_changed is not None:
            self.on_cell_changed(row, col, value)

    def on_entry_clicked(self, event):
        row, col = self.entry_positions[event.widget]
        vertex = row * 9 + col

        if self.on_cell_selected is not None:
            self.on_cell_selected(vertex)

    def highlight_cells(self, vertex, neighbors):
        self.clear_transient()
        self.selected_vertex = vertex
        self.highlighted_neighbors = set(neighbors)

        for neighbor in neighbors:
            self._mark(neighbor, self.BG_NEIGHBOR)

        self._mark(vertex, self.BG_SELECTED, "#FACC15")

    def toggle_color_tint(self):
        self.color_tint_enabled = not self.color_tint_enabled
        for v in range(81):
            self._apply_look(v)
