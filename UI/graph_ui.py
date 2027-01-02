import tkinter as tk


class GraphUI:
    CURRENT_OUTLINE = "#38BDF8"
    BAD_OUTLINE = "#FB7185"
    SELECTED_OUTLINE = "#FACC15"

    def __init__(self, parent, on_vertex_selected=None, show_toolbar=True):
        self.parent = parent
        self.on_vertex_selected = on_vertex_selected

        self.vertex_ovals = {}
        self.vertex_texts = {}
        self.vertex_positions = {}
        self.highlight_lines = []
        self.vertex_values = [0] * 81
        self._transient_nodes = set()

        self.selected_vertex = None
        self.active_color_filter = None
        self.layout_mode = "grid"  # "grid" | "cluster"
        self.view_mode = "color"     # "color" | "heatmap"
        self.show_all_edges = False

        self.bg_color = "#141519"
        self.canvas_bg = "#1B1E26"
        self.empty_color = "#2A303D"
        self.default_outline = "#475569"

        self.number_colors = {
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

        self._neighbors_cache = self._build_sudoku_neighbors()

        self.root_frame = tk.Frame(parent, bg=self.bg_color)
        self.root_frame.pack(fill="both", expand=True, padx=8, pady=8)

        if show_toolbar:
            self._build_toolbar()

        self.canvas = tk.Canvas(
            self.root_frame,
            width=460,
            height=460,
            bg=self.canvas_bg,
            highlightthickness=1,
            highlightbackground="#2E3440",
        )
        self.canvas.pack(padx=4, pady=(4, 6))

        self._build_legend()
        self._build_inspector()

        self.draw_vertices()
        if self.show_all_edges:
            self.draw_all_constraint_edges()

    # ---------- Graph helpers (pure UI display) ----------

    @staticmethod
    def _build_sudoku_neighbors():
        neighbors = {v: set() for v in range(81)}
        for v in range(81):
            r, c = divmod(v, 9)
            br, bc = (r // 3) * 3, (c // 3) * 3
            for i in range(9):
                if i != c:
                    neighbors[v].add(r * 9 + i)
                if i != r:
                    neighbors[v].add(i * 9 + c)
            for rr in range(br, br + 3):
                for cc in range(bc, bc + 3):
                    u = rr * 9 + cc
                    if u != v:
                        neighbors[v].add(u)
        return {k: sorted(v) for k, v in neighbors.items()}

    def _compute_positions(self):
        positions = {}
        radius = 15

        if self.layout_mode == "grid":
            margin = 26
            step = 51
            block_gap = 4
            for v in range(81):
                r, c = divmod(v, 9)
                x = margin + c * step + (c // 3) * block_gap
                y = margin + r * step + (r // 3) * block_gap
                positions[v] = (x, y)
            return positions, radius

        # Cluster 3x3 layout: gom 9 cụm khối lại để dễ nhìn cấu trúc ràng buộc
        cluster_centers = [
            (92, 92),   (230, 92),   (368, 92),
            (92, 230),  (230, 230),  (368, 230),
            (92, 368),  (230, 368),  (368, 368),
        ]
        orbit_r = 42
        radius = 12
        for v in range(81):
            r, c = divmod(v, 9)
            b_idx = (r // 3) * 3 + (c // 3)
            local_idx = (r % 3) * 3 + (c % 3)
            import math
            angle = (2 * math.pi * local_idx) / 9.0 - math.pi / 2
            cx, cy = cluster_centers[b_idx]
            positions[v] = (cx + orbit_r * math.cos(angle), cy + orbit_r * math.sin(angle))
        return positions, radius

    def _heatmap_color(self, vertex):
        if self.vertex_values[vertex] != 0:
            return "#1E293B"
        used = {self.vertex_values[u] for u in self._neighbors_cache[vertex] if self.vertex_values[u] != 0}
        avail = 9 - len(used)
        palette = {
            0: "#991B1B",  # deadend / 0 màu hợp lệ
            1: "#DC2626",  # MRV cực gắt
            2: "#EA580C",
            3: "#D97706",
            4: "#65A30D",
            5: "#0D9488",
            6: "#0284C7",
            7: "#3B82F6",
            8: "#475569",
            9: "#334155",
        }
        return palette.get(avail, self.empty_color)

    def _node_fill(self, vertex):
        if self.view_mode == "heatmap":
            return self._heatmap_color(vertex)
        val = self.vertex_values[vertex]
        fill = self.number_colors.get(val, self.empty_color)
        if self.active_color_filter is not None and val != self.active_color_filter:
            return "#1E222B" if val == 0 else "#2D3340"
        return fill

    @staticmethod
    def _text_color_for_fill(hex_color):
        if not hex_color.startswith("#") or len(hex_color) != 7:
            return "#E2E8F0"
        r = int(hex_color[1:3], 16)
        g = int(hex_color[3:5], 16)
        b = int(hex_color[5:7], 16)
        luminance = 0.299 * r + 0.587 * g + 0.114 * b
        return "#0F172A" if luminance > 150 else "#F8FAFC"

    # ---------- UI bars ----------

    def _build_toolbar(self):
        bar = tk.Frame(self.root_frame, bg=self.bg_color)
        bar.pack(fill="x", padx=4, pady=(0, 4))

        btn_style = {
            "bg": "#232834",
            "fg": "#E2E8F0",
            "activebackground": "#334155",
            "activeforeground": "#FFFFFF",
            "relief": "flat",
            "padx": 8,
            "pady": 3,
            "font": ("Segoe UI", 9),
            "cursor": "hand2",
        }

        self.layout_btn = tk.Button(bar, text="Layout: Grid", command=self.toggle_layout, **btn_style)
        self.layout_btn.pack(side="left", padx=(0, 4))

        self.view_btn = tk.Button(bar, text="Mode: Colors", command=self.toggle_view_mode, **btn_style)
        self.view_btn.pack(side="left", padx=(0, 4))

        self.edges_btn = tk.Button(bar, text="All Edges: Off", command=self.toggle_all_edges, **btn_style)
        self.edges_btn.pack(side="left")

    def _build_legend(self):
        bar = tk.Frame(self.root_frame, bg=self.bg_color)
        bar.pack(fill="x", padx=4, pady=(0, 4))

        tk.Label(bar, text="1-9:", bg=self.bg_color, fg="#94A3B8", font=("Consolas", 9)).pack(side="left", padx=(0, 4))
        for n in range(1, 10):
            c = self.number_colors[n]
            lbl = tk.Label(
                bar,
                text=str(n),
                bg=c,
                fg="#0F172A",
                width=2,
                font=("Consolas", 8, "bold"),
                cursor="hand2",
            )
            lbl.pack(side="left", padx=1)
            lbl.bind("<Button-1>", lambda _e, num=n: self.toggle_color_filter(num))

    def _build_inspector(self):
        self.inspector_var = tk.StringVar(value="Node: - | Degree: 20 | Sat: - | Avail: -")
        lbl = tk.Label(
            self.root_frame,
            textvariable=self.inspector_var,
            bg="#1B1E26",
            fg="#CBD5E1",
            anchor="w",
            padx=8,
            pady=4,
            font=("Consolas", 9),
        )
        lbl.pack(fill="x", padx=4)

    # ---------- Drawing & public API ----------

    def draw_vertices(self):
        self.canvas.delete("all")
        self.vertex_ovals.clear()
        self.vertex_texts.clear()
        self.highlight_lines.clear()

        self.vertex_positions, radius = self._compute_positions()

        if self.layout_mode == "grid":
            self._draw_block_guides()

        if self.show_all_edges:
            self.draw_all_constraint_edges()

        for vertex in range(81):
            x, y = self.vertex_positions[vertex]
            fill = self._node_fill(vertex)
            outline = self.SELECTED_OUTLINE if vertex == self.selected_vertex else self.default_outline
            width = 2.5 if vertex == self.selected_vertex else 1

            oval = self.canvas.create_oval(
                x - radius, y - radius, x + radius, y + radius,
                fill=fill,
                outline=outline,
                width=width,
                tags=("vertex", f"vertex_{vertex}"),
            )
            txt = self.canvas.create_text(
                x, y,
                text=str(vertex),
                fill=self._text_color_for_fill(fill),
                font=("Consolas", 8, "bold"),
                tags=("vertex", f"vertex_{vertex}"),
            )
            self.vertex_ovals[vertex] = oval
            self.vertex_texts[vertex] = txt

            self.canvas.tag_bind(
                f"vertex_{vertex}",
                "<Button-1>",
                lambda _e, v=vertex: self._handle_vertex_click(v),
            )

        if self.selected_vertex is not None:
            self.highlight_vertex(self.selected_vertex, self._neighbors_cache[self.selected_vertex])

    def _draw_block_guides(self):
        # Vẽ khung mờ chia 9 khối 3x3 để dễ dò cấu trúc
        coords = [
            (10, 10, 163, 163), (167, 10, 320, 163), (324, 10, 477, 163),
            (10, 167, 163, 320), (167, 167, 320, 320), (324, 167, 477, 320),
            (10, 324, 163, 477), (167, 324, 320, 477), (324, 324, 477, 477),
        ]
        for x1, y1, x2, y2 in coords:
            self.canvas.create_rectangle(
                x1, y1, x2, y2,
                outline="#2B3242",
                width=1,
                tags="guide",
            )
        self.canvas.tag_lower("guide")

    def draw_all_constraint_edges(self):
        self.canvas.delete("all_edges")
        for u in range(81):
            ru, cu = divmod(u, 9)
            x1, y1 = self.vertex_positions[u]
            for v in self._neighbors_cache[u]:
                if v <= u:
                    continue
                rv, cv = divmod(v, 9)
                x2, y2 = self.vertex_positions[v]
                if ru == rv:
                    color = "#293548"
                elif cu == cv:
                    color = "#2E2A45"
                else:
                    color = "#22343A"
                self.canvas.create_line(x1, y1, x2, y2, fill=color, width=1, tags="all_edges")
        self.canvas.tag_lower("all_edges")
        self.canvas.tag_lower("guide")

    def _handle_vertex_click(self, vertex):
        self._update_inspector(vertex)
        if callable(self.on_vertex_selected):
            self.on_vertex_selected(vertex)

    def _update_inspector(self, vertex):
        r, c = divmod(vertex, 9)
        nbrs = self._neighbors_cache[vertex]
        used_colors = {self.vertex_values[u] for u in nbrs if self.vertex_values[u] != 0}
        sat = len(used_colors)
        avail = sorted(set(range(1, 10)) - used_colors)
        avail_str = "{}" if self.vertex_values[vertex] != 0 else "{" + ",".join(map(str, avail)) + "}"
        self.inspector_var.set(
            f"Node {vertex:02d} (R{r+1}C{c+1}) | Deg: {len(nbrs)} | Sat: {sat} | Avail: {avail_str}"
        )

    def toggle_layout(self):
        self.layout_mode = "cluster" if self.layout_mode == "grid" else "grid"
        if hasattr(self, "layout_btn"):
            self.layout_btn.config(text=f"Layout: {'Cluster' if self.layout_mode == 'cluster' else 'Grid'}")
        self.draw_vertices()

    def toggle_view_mode(self):
        self.view_mode = "heatmap" if self.view_mode == "color" else "color"
        if hasattr(self, "view_btn"):
            self.view_btn.config(text=f"Mode: {'MRV Heat' if self.view_mode == 'heatmap' else 'Colors'}")
        for v in range(81):
            self._restore_node(v)

    def toggle_all_edges(self):
        self.show_all_edges = not self.show_all_edges
        if hasattr(self, "edges_btn"):
            self.edges_btn.config(text=f"All Edges: {'On' if self.show_all_edges else 'Off'}")
        if self.show_all_edges:
            self.draw_all_constraint_edges()
        else:
            self.canvas.delete("all_edges")

    def toggle_color_filter(self, num):
        self.active_color_filter = None if self.active_color_filter == num else num
        for v in range(81):
            self._restore_node(v)

    def update_vertex_value(self, vertex, value):
        self.vertex_values[vertex] = value
        fill = self._node_fill(vertex)
        self.canvas.itemconfig(self.vertex_ovals[vertex], fill=fill)
        self.canvas.itemconfig(self.vertex_texts[vertex], fill=self._text_color_for_fill(fill))
        if vertex == self.selected_vertex:
            self._update_inspector(vertex)

    def highlight_vertex(self, vertex, neighbors):
        for line in self.highlight_lines:
            self.canvas.delete(line)
        self.highlight_lines.clear()

        old = self.selected_vertex
        self.selected_vertex = vertex
        if old is not None and old in self.vertex_ovals:
            self._restore_node(old)

        r1, c1 = divmod(vertex, 9)
        b1 = (r1 // 3, c1 // 3)
        x1, y1 = self.vertex_positions[vertex]

        for neighbor in neighbors:
            r2, c2 = divmod(neighbor, 9)
            b2 = (r2 // 3, c2 // 3)
            x2, y2 = self.vertex_positions[neighbor]

            if r1 == r2:
                edge_color = "#38BDF8"      # cùng hàng
            elif c1 == c2:
                edge_color = "#A78BFA"      # cùng cột
            elif b1 == b2:
                edge_color = "#34D399"      # cùng khối 3x3
            else:
                edge_color = self.BAD_OUTLINE

            line = self.canvas.create_line(x1, y1, x2, y2, fill=edge_color, width=1.8, tags="highlight_edge")
            self.highlight_lines.append(line)

        self.canvas.tag_raise("vertex")
        self.canvas.itemconfig(
            self.vertex_ovals[vertex],
            outline=self.SELECTED_OUTLINE,
            width=3,
        )
        self._update_inspector(vertex)

    def _restore_node(self, vertex):
        fill = self._node_fill(vertex)
        if vertex == self.selected_vertex:
            outline, width = self.SELECTED_OUTLINE, 3
        else:
            outline, width = self.default_outline, 1

        self.canvas.itemconfig(
            self.vertex_ovals[vertex],
            fill=fill,
            outline=outline,
            width=width,
            dash="",
        )
        self.canvas.itemconfig(
            self.vertex_texts[vertex],
            fill=self._text_color_for_fill(fill),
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
        for neighbor in neighbors:
            x2, y2 = self.vertex_positions[neighbor]
            self.canvas.create_line(x1, y1, x2, y2, fill="#64748B", width=1, tags="transient")
        self.canvas.tag_lower("transient")
        self._mark_node(vertex, outline=self.CURRENT_OUTLINE, width=4)

    def show_trying(self, vertex, value, conflict_vertex=-1):
        fill = self.number_colors.get(value, self.empty_color)
        self._mark_node(vertex, fill=fill, outline=self.CURRENT_OUTLINE, width=4, dash=(4, 3))
        self.canvas.itemconfig(self.vertex_texts[vertex], fill=self._text_color_for_fill(fill))

        if conflict_vertex >= 0:
            x1, y1 = self.vertex_positions[vertex]
            x2, y2 = self.vertex_positions[conflict_vertex]
            self.canvas.create_line(x1, y1, x2, y2, fill=self.BAD_OUTLINE, width=3, tags="transient")
            self.canvas.tag_lower("transient")
            self._mark_node(conflict_vertex, outline=self.BAD_OUTLINE, width=4)

    def show_deadend(self, vertex):
        self._mark_node(vertex, fill="#991B1B", outline=self.BAD_OUTLINE, width=4)
        self.canvas.itemconfig(self.vertex_texts[vertex], fill="#FECDD3")

    def reset_values(self, values=None):
        for vertex in range(81):
            self.update_vertex_value(vertex, values[vertex] if values else 0)

    def draw_edges(self, vertex, neighbors):
        self.canvas.delete("edge")
        x1, y1 = self.vertex_positions[vertex]
        for neighbor in neighbors:
            x2, y2 = self.vertex_positions[neighbor]
            self.canvas.create_line(x1, y1, x2, y2, fill="#64748B", width=2, tags="edge")
