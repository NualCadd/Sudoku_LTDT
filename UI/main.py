import tkinter as tk
from tkinter import ttk, messagebox
import ctypes
from pathlib import Path
import os

from sudoku_ui import SudokuUI
from graph_ui import GraphUI
from control_panel import ControlPanel, RUNNING
from controller import SolverController, bind_solver_api


LIB_NAME = "sudoku.dll" if os.name == "nt" else "libsudoku.so"
dll_path = (
    Path(__file__).resolve().parent.parent
    / "build"
    / LIB_NAME
)

print("Python file:", Path(__file__).resolve())
print("DLL path:", dll_path)
print("DLL exists:", dll_path.exists())

if os.name == "nt":
    dll_directory = os.add_dll_directory(
        r"C:\msys64\ucrt64\bin"
    )


DLL_ERROR = ""

try:
    cpp = ctypes.CDLL(str(dll_path))
    DLL_CONNECTED = True
except OSError as error:
    cpp = None
    DLL_CONNECTED = False
    DLL_ERROR = repr(error)

    print("DLL LOAD ERROR:")
    print(DLL_ERROR)

if DLL_CONNECTED:
    cpp.SetCell.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int]
    cpp.SetCell.restype = None

    cpp.GetCell.argtypes = [ctypes.c_int, ctypes.c_int]
    cpp.GetCell.restype = ctypes.c_int

    cpp.ResetBoard.argtypes = []
    cpp.ResetBoard.restype = None

    cpp.BuildGraph.argtypes = []
    cpp.BuildGraph.restype = None

    cpp.GetVertexCount.argtypes = []
    cpp.GetVertexCount.restype = ctypes.c_int

    cpp.GetEdgeCount.argtypes = []
    cpp.GetEdgeCount.restype = ctypes.c_int

    cpp.GetNeighborCount.argtypes = [ctypes.c_int]
    cpp.GetNeighborCount.restype = ctypes.c_int

    cpp.GetNeighborAt.argtypes = [ctypes.c_int, ctypes.c_int]
    cpp.GetNeighborAt.restype = ctypes.c_int
    cpp.BuildGraph()

    try:
        bind_solver_api(cpp)
    except AttributeError:
       
        DLL_CONNECTED = False
        DLL_ERROR = (
            "sudoku.dll chua co ham Solver_*.\n"
            "Hay build lai DLL (xem build_dll.bat)."
        )
        print(DLL_ERROR)
        cpp = None


class SudokuApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sudoku Graph Coloring Visualizer")
        self.root.geometry("1200x820")
        self.root.minsize(1000, 760)

        
        title = ttk.Label(
            root,
            text="SUDOKU GRAPH COLORING",
            font=("Arial", 20, "bold")
        )
        title.pack(pady=10)

       
        self.status_label = ttk.Label(
            root,
            text="Status: Ready",
            font=("Arial", 11)
        )
        self.status_label.pack(side="bottom", pady=5)

        self.panel = ControlPanel(root)
        self.panel.frame.pack(side="bottom", fill="x", padx=10, pady=10)

        
        main_frame = ttk.Frame(root)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        
        sudoku_frame = ttk.LabelFrame(
            main_frame,
            text="Sudoku Board"
        )
        sudoku_frame.pack(side="left", fill="both", expand=True, padx=5)
        self.sudoku = SudokuUI(
            sudoku_frame,
            self.update_cpp_cell,
            self.select_vertex
        )
        
        graph_frame = ttk.LabelFrame(
            main_frame,
            text="Graph Visualization"
        )
        graph_frame.pack(side="left", fill="both", expand=True, padx=5)
        self.graph_ui = GraphUI(
            graph_frame,
            self.select_vertex
        )

        self.graph_info = ttk.Label(
            graph_frame,
            text="81 Vertices",
            font=("Arial", 12)
        )
        self.graph_info.pack(pady=5)

        

        self.controller = SolverController(
            root,
            cpp,
            self.sudoku,
            self.graph_ui,
            self.panel,
            self.set_status
        )

    def set_status(self, text):
        self.status_label.config(text=text)

    
    def update_cpp_cell(self, row, col, value):
        if DLL_CONNECTED:
            cpp.SetCell(row, col, value)

        vertex = row * 9 + col

        self.graph_ui.update_vertex_value(vertex, value)

    def select_vertex(self, vertex):
        if not DLL_CONNECTED:
            return

       
        if self.controller.state == RUNNING:
            return

        
        neighbor_count = cpp.GetNeighborCount(vertex)

        neighbors = [
            cpp.GetNeighborAt(vertex, i)
            for i in range(neighbor_count)
        ]

        
        self.sudoku.highlight_cells(
            vertex,
            neighbors
        )

        
        self.graph_ui.highlight_vertex(
            vertex,
            neighbors
        )

        
        self.set_status(
            f"Selected Vertex: {vertex} | Neighbors: {neighbor_count}"
        )


if __name__ == "__main__":
    root = tk.Tk()
    app = SudokuApp(root)
    root.mainloop()
