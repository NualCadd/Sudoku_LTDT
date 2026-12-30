import tkinter as tk

EMPTY, GIVEN, SOLVER = "empty", "given", "solver"


class SudokuUI:

    BG_NORMAL = "white"
    BG_SOLVER = "#EAF4FF"       
    BG_CONFLICT = "#FFCCCC"     
    BG_NEIGHBOR = "lightgreen"  
    BG_SELECTED = "orange"
    BG_CONTEXT = "#F1F8E9"      
    BG_CURRENT = "#FFE066"      
    BG_TRY = "#FFD8A8"          
    BG_BAD = "#FF8787"          


    FG_GIVEN = "black"
    FG_SOLVER = "#1C5FD4"
    FG_TRY = "#D6336C"

    def __init__(self, parent, on_cell_changed=None, on_cell_selected=None):
        self.parent = parent
        self.entries = []
        self.entry_positions = {}

        self.on_cell_changed = on_cell_changed
        self.on_cell_selected = on_cell_selected

        self.selected_vertex = -1

       
        self.values = [0] * 81
        self.kinds = [EMPTY] * 81
        self._vars = []
        self._transient = set()

        self.frame = tk.Frame(parent)
        self.frame.pack(padx=10, pady=10)

        self.status_label = tk.Label(
            parent,
            text="Sudoku: Ready",
            font=("Arial", 12, "bold"),
            fg="green"
        )
        self.status_label.pack(pady=5)

        self.create_board()

    def create_board(self):
        for row in range(9):
            entry_row = []

            for col in range(9):
                var = tk.StringVar()

                entry = tk.Entry(
                    self.frame,
                    width=3,
                    font=("Arial", 18),
                    justify="center",
                    relief="solid",
                    bd=1,
                    textvariable=var,
                    readonlybackground=self.BG_NORMAL
                )

                
                validate_cmd = (
                    self.frame.register(self.validate_input),
                    "%P",
                    "%W"
                )

                entry.config(
                    validate="key",
                    validatecommand=validate_cmd
                )

                entry.grid(
                    row=row,
                    column=col,
                    padx=(2 if col % 3 == 0 else 0),
                    pady=(2 if row % 3 == 0 else 0),
                    ipady=5
                )

                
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
            fg="orange"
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
        if self.kinds[vertex] == SOLVER:
            self._paint(vertex, self.BG_SOLVER, self.FG_SOLVER)
        else:
            self._paint(vertex, self.BG_NORMAL, self.FG_GIVEN)

    def _restore(self, vertex):
        value = self.values[vertex]
        self._vars[vertex].set(str(value) if value else "")
        self._apply_look(vertex)

    def _mark(self, vertex, bg, fg=None, text=None):
        self._transient.add(vertex)
        self._paint(vertex, bg, fg)

        if text is not None:
            self._vars[vertex].set(text)

    def set_status(self, text, color="green"):
        self.status_label.config(text=text, fg=color)

    
    def clear_transient(self):
        for vertex in self._transient:
            self._restore(vertex)

        self._transient.clear()

    def show_current(self, vertex, neighbors=()):
        for neighbor in neighbors:
            self._mark(neighbor, self.BG_CONTEXT)

        self._mark(vertex, self.BG_CURRENT)

    def show_trying(self, vertex, value, conflict_vertex=-1):
        self._mark(vertex, self.BG_TRY, self.FG_TRY, str(value))

        if conflict_vertex >= 0:
            self._mark(conflict_vertex, self.BG_BAD)

    def show_deadend(self, vertex):
        self._mark(vertex, self.BG_BAD)

    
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
        conflict_count = 0

        for row in range(9):
            for col in range(9):
                vertex = row * 9 + col

                if self.get_value(row, col) == "" or self.is_valid_cell(row, col):
                    self._apply_look(vertex)
                else:
                    self._paint(vertex, self.BG_CONFLICT)
                    conflict_count += 1

        if conflict_count > 0:
            self.set_status(
                f"Conflict: Phát hiện {conflict_count} ô bị trùng!",
                "red"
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

        
        for neighbor in neighbors:
            self._mark(neighbor, self.BG_NEIGHBOR)

       
        self._mark(vertex, self.BG_SELECTED)
