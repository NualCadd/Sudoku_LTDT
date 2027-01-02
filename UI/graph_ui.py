
import tkinter as tk


class GraphUI:
    def __init__(self, parent, on_vertex_selected=None):
        self.vertex_ovals = {}

        self.number_colors = {
            1: "#FF6B6B",  
            2: "#FFA94D", 
            3: "#FFD43B",  
            4: "#69DB7C",  
            5: "#38D9A9",  
            6: "#4DABF7",  
            7: "#748FFC",  
            8: "#DA77F2",  
            9: "#F783AC",  
        }
        self.selected_vertex = None
        self.highlight_lines = []
        self.vertex_values = [0] * 81
        self.empty_color = "lightblue"
        self._transient_nodes = set()
        self.parent = parent
        self.on_vertex_selected = on_vertex_selected

        self.canvas = tk.Canvas(
            parent,
            width=450,
            height=450,
            bg="white",
            highlightthickness=0
        )
        self.canvas.pack(padx=10, pady=10)

        self.vertex_positions = {}

        self.draw_vertices()


    def draw_vertices(self):
        margin = 25
        spacing = 50
        radius = 16

        
        self.vertex_ovals = {}

        for vertex in range(81):
            
            row = vertex // 9
            col = vertex % 9

            
            x = margin + col * spacing
            y = margin + row * spacing

            self.vertex_positions[vertex] = (x, y)

            
            oval = self.canvas.create_oval(
                x - radius,
                y - radius,
                x + radius,
                y + radius,
                fill="lightblue",
                outline="black",
                width=1,
                tags=f"vertex_{vertex}"
            )

            self.vertex_ovals[vertex] = oval

            
            self.canvas.create_text(
                x,
                y,
                text=str(vertex),
                font=("Arial", 8),
                tags=f"vertex_{vertex}"
            )

            self.canvas.tag_bind(
                f"vertex_{vertex}",
                "<Button-1>",
                lambda event, v=vertex: self.on_vertex_selected(v)
            )
    def update_vertex_value(self, vertex, value):
        self.vertex_values[vertex] = value

        color = self.number_colors.get(value, self.empty_color)

        self.canvas.itemconfig(
            self.vertex_ovals[vertex],
            fill=color
        )
    
    def highlight_vertex(self, vertex, neighbors):
        
        for line in self.highlight_lines:
            self.canvas.delete(line)

        self.highlight_lines.clear()

        
        if self.selected_vertex is not None:
            old_vertex = self.selected_vertex

            self.canvas.itemconfig(
                self.vertex_ovals[old_vertex],
                outline="black",
                width=1
            )

        
        self.selected_vertex = vertex

        
        x1, y1 = self.vertex_positions[vertex]

        
        for neighbor in neighbors:
            x2, y2 = self.vertex_positions[neighbor]

            line = self.canvas.create_line(
                x1, y1,
                x2, y2,
                fill="red",
                width=2
            )

            self.highlight_lines.append(line)

        
        for v in range(81):
            self.canvas.tag_raise(f"vertex_{v}")

        # Highlight vien node dang chon
        self.canvas.itemconfig(
            self.vertex_ovals[vertex],
            outline="red",
            width=3
        )


    
    CURRENT_OUTLINE = "#1971C2"
    BAD_OUTLINE = "#E03131"

    def _restore_node(self, vertex):
        fill = self.number_colors.get(
            self.vertex_values[vertex], self.empty_color
        )

        if vertex == self.selected_vertex:
            outline, width = "red", 3
        else:
            outline, width = "black", 1

        self.canvas.itemconfig(
            self.vertex_ovals[vertex],
            fill=fill,
            outline=outline,
            width=width,
            dash=""
        )

    def _mark_node(self, vertex, **options):
        self._transient_nodes.add(vertex)
        self.canvas.itemconfig(self.vertex_ovals[vertex], **options)

    def clear_transient(self):
        self.canvas.delete("transient")

        for vertex in self._transient_nodes:
            self._restore_node(vertex)

        self._transient_nodes.clear()

    def show_current(self, vertex, neighbors=()):
        x1, y1 = self.vertex_positions[vertex]

        # Cạnh nối đỉnh đang xử lý với các đỉnh kề
        for neighbor in neighbors:
            x2, y2 = self.vertex_positions[neighbor]

            self.canvas.create_line(
                x1, y1, x2, y2,
                fill="#CED4DA",
                width=1,
                tags="transient"
            )

        self.canvas.tag_lower("transient")

        self._mark_node(
            vertex,
            outline=self.CURRENT_OUTLINE,
            width=4
        )

    def show_trying(self, vertex, value, conflict_vertex=-1):
        
        fill = self.number_colors.get(value, self.empty_color)

        self._mark_node(
            vertex,
            fill=fill,
            outline=self.CURRENT_OUTLINE,
            width=4,
            dash=(4, 3)
        )

        
        if conflict_vertex >= 0:
            x1, y1 = self.vertex_positions[vertex]
            x2, y2 = self.vertex_positions[conflict_vertex]

            self.canvas.create_line(
                x1, y1, x2, y2,
                fill=self.BAD_OUTLINE,
                width=3,
                tags="transient"
            )

            self.canvas.tag_lower("transient")

            self._mark_node(
                conflict_vertex,
                outline=self.BAD_OUTLINE,
                width=4
            )

    def show_deadend(self, vertex):
        self._mark_node(
            vertex,
            fill="#FF8787",
            outline=self.BAD_OUTLINE,
            width=4
        )

    def reset_values(self, values=None):
        for vertex in range(81):
            self.update_vertex_value(
                vertex, values[vertex] if values else 0
            )

    def draw_edges(self, vertex, neighbors):
        self.canvas.delete("edge")

        x1, y1 = self.vertex_positions[vertex]

        for neighbor in neighbors:
            x2, y2 = self.vertex_positions[neighbor]

            self.canvas.create_line(
                x1, y1,
                x2, y2,
                fill="gray",
                width=2,
                tags="edge"
            )
