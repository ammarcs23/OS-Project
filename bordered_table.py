import tkinter as tk

# ─── Theme palettes ───────────────────────────────────────────────────────────
DARK = {
    "card_bg":      "#1C2333",
    "panel_bg":     "#161B22",
    "dark_bg":      "#0D1117",
    "header_bg":    "#1F2D40",
    "row_odd":      "#1C2333",
    "row_even":     "#1A2030",
    "row_selected": "#1F3A5F",
    "row_best":     "#0D2A1A",
    "row_worst":    "#2A0D0D",
    "cell_border":  "#2D3748",
    "accent":       "#58A6FF",
    "green":        "#3FB950",
    "red":          "#F85149",
    "text":         "#E6EDF3",
    "del_btn":      "#F85149",
    "del_hover":    "#FF8080",
}

LIGHT = {
    "card_bg":      "#FFFFFF",
    "panel_bg":     "#F0F2F5",
    "dark_bg":      "#E8EAF0",
    "header_bg":    "#D0D8E8",
    "row_odd":      "#FFFFFF",
    "row_even":     "#F5F7FA",
    "row_selected": "#BBDDFF",
    "row_best":     "#C8EED4",
    "row_worst":    "#FADADD",
    "cell_border":  "#B0B8CC",
    "accent":       "#1565C0",
    "green":        "#1B7E34",
    "red":          "#C0392B",
    "text":         "#111111",
    "del_btn":      "#C0392B",
    "del_hover":    "#E74C3C",
}

# Active theme dict — updated by set_theme()
_theme: dict = dict(DARK)

# All live table instances — set_theme() pushes to them all
_all_tables: list = []


def set_theme(mode: str) -> None:
    """'Dark' or 'Light' — updates every BorderedTable on screen."""
    _theme.clear()
    _theme.update(DARK if mode == "Dark" else LIGHT)
    for tbl in _all_tables:
        try:
            tbl._apply_theme()
        except Exception:
            pass


# ─── BorderedTable ────────────────────────────────────────────────────────────
class BorderedTable(tk.Frame):
    """
    Canvas-based table with Excel-style cell borders.
    - Each row has a ✕ delete button on the right
    - Columns stretch to fill available width
    - Responds to set_theme('Dark'/'Light')
    """

    _DEL_W = 40   # fixed width of the delete column in pixels

    def __init__(self, parent, columns,
                 row_height: int = 30,
                 max_visible_rows: int = 8,
                 on_delete=None,
                 **kwargs):
        super().__init__(parent, bg=_theme["card_bg"], **kwargs)
        _all_tables.append(self)

        self.columns          = columns           # list of (label, any) — weight ignored
        self.row_height       = row_height
        self.max_visible      = max_visible_rows
        self.on_delete        = on_delete         # optional callback(deleted_row_idx)
        self.rows: list       = []                # [(values_tuple, tag_str), ...]
        self.selected         = None
        self._col_px: list    = []                # pixel widths computed from canvas size
        self._canvas_w: int   = 0                 # last known canvas width

        # ── Header canvas ─────────────────────────────────────────────────────
        self._hdr = tk.Canvas(self,
                              height=row_height + 8,
                              bg=_theme["header_bg"],
                              highlightthickness=1,
                              highlightbackground=_theme["cell_border"])
        self._hdr.pack(fill="x", side="top")

        # ── Body frame ────────────────────────────────────────────────────────
        self._body_fr = tk.Frame(self, bg=_theme["card_bg"])
        self._body_fr.pack(fill="both", expand=True, side="top")

        self._cv = tk.Canvas(self._body_fr,
                             height=row_height * max_visible_rows,
                             bg=_theme["card_bg"],
                             highlightthickness=1,
                             highlightbackground=_theme["cell_border"])
        self._cv.pack(side="left", fill="both", expand=True)

        self._sb = tk.Scrollbar(self._body_fr, orient="vertical",
                                bg=_theme["panel_bg"],
                                troughcolor=_theme["dark_bg"],
                                activebackground=_theme["cell_border"],
                                command=self._cv.yview)
        self._sb.pack(side="right", fill="y")
        self._cv.configure(yscrollcommand=self._sb.set)

        # Mousewheel scroll
        self._cv.bind("<MouseWheel>",
                      lambda e: self._cv.yview_scroll(
                          int(-1 * (e.delta / 120)), "units"))

        # Resize events → recompute column widths and redraw
        self._cv.bind("<Configure>",  self._on_body_resize)
        self._hdr.bind("<Configure>", self._on_hdr_resize)

        # First draw after layout is settled (after 50 ms)
        self.after(50, self._initial_draw)

    # ── Init draw ─────────────────────────────────────────────────────────────
    def _initial_draw(self):
        w = self._cv.winfo_width()
        if w > 1:
            self._canvas_w = w
            self._compute_cols(w)
        else:
            # Canvas not yet mapped — use a reasonable default
            self._compute_cols(500)
        self._draw_header()
        self._draw_rows()

    # ── Theme ─────────────────────────────────────────────────────────────────
    def _apply_theme(self):
        t = _theme
        self.configure(bg=t["card_bg"])
        self._body_fr.configure(bg=t["card_bg"])
        self._hdr.configure(bg=t["header_bg"],
                             highlightbackground=t["cell_border"])
        self._cv.configure(bg=t["card_bg"],
                            highlightbackground=t["cell_border"])
        self._sb.configure(bg=t["panel_bg"],
                           troughcolor=t["dark_bg"],
                           activebackground=t["cell_border"])
        self._draw_header()
        self._draw_rows()

    # ── Column width computation ───────────────────────────────────────────────
    def _compute_cols(self, total_w: int):
        """Split available width equally among data columns; delete col is fixed."""
        n = len(self.columns)
        if n == 0:
            self._col_px = []
            return
        data_w = max(total_w - self._DEL_W, n * 30)
        base   = data_w // n
        widths = [base] * n
        widths[-1] += data_w - sum(widths)   # remainder goes to last col
        self._col_px  = widths
        self._canvas_w = total_w

    def _on_body_resize(self, event):
        if event.width == self._canvas_w:
            return
        self._compute_cols(event.width)
        self._draw_header()
        self._draw_rows()

    def _on_hdr_resize(self, event):
        self._draw_header()

    # ── Header ────────────────────────────────────────────────────────────────
    def _draw_header(self):
        cv = self._hdr
        cv.delete("all")
        t  = _theme
        h  = self.row_height + 8

        # Sync header width to body canvas width so they align perfectly
        w_cv = self._cv.winfo_width()
        if w_cv > 1:
            cv.configure(width=w_cv)

        if not self._col_px:
            return

        cv.configure(bg=t["header_bg"])
        x = 0
        for i, (label, _) in enumerate(self.columns):
            w = self._col_px[i]
            cv.create_rectangle(x, 0, x + w, h,
                                fill=t["header_bg"],
                                outline=t["cell_border"], width=1)
            cv.create_text(x + w // 2, h // 2,
                           text=label,
                           fill=t["accent"],
                           font=("Consolas", 10, "bold"),
                           anchor="center")
            x += w

        # Delete column header
        dw = self._DEL_W
        cv.create_rectangle(x, 0, x + dw, h,
                            fill=t["header_bg"],
                            outline=t["cell_border"], width=1)
        cv.create_text(x + dw // 2, h // 2,
                       text="Del",
                       fill=t["del_btn"],
                       font=("Consolas", 9, "bold"),
                       anchor="center")

    # ── Rows ──────────────────────────────────────────────────────────────────
    def _draw_rows(self):
        cv = self._cv
        cv.delete("all")
        t  = _theme
        rh = self.row_height

        if not self._col_px:
            return

        total_content_w = sum(self._col_px) + self._DEL_W
        total_h = max(rh * len(self.rows), rh * self.max_visible)
        cv.configure(scrollregion=(0, 0, total_content_w, total_h),
                     bg=t["card_bg"])

        for ri, (values, tag) in enumerate(self.rows):
            y0 = ri * rh
            y1 = y0 + rh

            # ── Row background colour ────────────────────────────────────────
            if ri == self.selected:
                row_bg = t["row_selected"]
            elif tag == "best":
                row_bg = t["row_best"]
            elif tag == "worst":
                row_bg = t["row_worst"]
            elif ri % 2 == 0:
                row_bg = t["row_odd"]
            else:
                row_bg = t["row_even"]

            # ── Text colour ──────────────────────────────────────────────────
            txt = t["text"]
            if tag == "best":
                txt = t["green"]
            elif tag == "worst":
                txt = t["red"]

            # ── Data cells ───────────────────────────────────────────────────
            x = 0
            for ci in range(len(self.columns)):
                w   = self._col_px[ci]
                val = str(values[ci]) if ci < len(values) else ""
                cv.create_rectangle(x, y0, x + w, y1,
                                    fill=row_bg,
                                    outline=t["cell_border"], width=1)
                cv.create_text(x + w // 2, y0 + rh // 2,
                               text=val, fill=txt,
                               font=("Consolas", 10),
                               anchor="center")
                x += w

            # ── Delete cell ──────────────────────────────────────────────────
            dw = self._DEL_W
            cv.create_rectangle(x, y0, x + dw, y1,
                                fill=row_bg,
                                outline=t["cell_border"], width=1)
            del_txt = cv.create_text(x + dw // 2, y0 + rh // 2,
                                     text="✕",
                                     fill=t["del_btn"],
                                     font=("Consolas", 12, "bold"),
                                     anchor="center")
            # Invisible clickable rect over delete cell
            del_hit = cv.create_rectangle(x, y0, x + dw, y1,
                                          fill="", outline="")
            cv.tag_bind(del_hit, "<Button-1>",
                        lambda e, r=ri: self._delete_row(r))
            cv.tag_bind(del_txt, "<Button-1>",
                        lambda e, r=ri: self._delete_row(r))
            cv.tag_bind(del_hit, "<Enter>",
                        lambda e, tid=del_txt:
                            cv.itemconfig(tid, fill=t["del_hover"]))
            cv.tag_bind(del_hit, "<Leave>",
                        lambda e, tid=del_txt:
                            cv.itemconfig(tid, fill=t["del_btn"]))

            # ── Row select hit area (data cols only) ─────────────────────────
            row_hit = cv.create_rectangle(0, y0, x, y1,
                                          fill="", outline="")
            cv.tag_bind(row_hit, "<Button-1>",
                        lambda e, r=ri: self._select_row(r))

    # ── Handlers ──────────────────────────────────────────────────────────────
    def _select_row(self, idx: int):
        self.selected = idx
        self._draw_rows()

    def _delete_row(self, idx: int):
        if not (0 <= idx < len(self.rows)):
            return
        self.rows.pop(idx)
        if self.selected is not None:
            if self.selected == idx:
                self.selected = None
            elif self.selected > idx:
                self.selected -= 1
        self._draw_rows()
        if self.on_delete:
            self.on_delete(idx)

    # ── Public API ────────────────────────────────────────────────────────────
    def insert(self, values, tag: str = "normal"):
        self.rows.append((tuple(values), tag))
        self._draw_rows()

    def delete_all(self):
        self.rows.clear()
        self.selected = None
        self._draw_rows()

    def get_children(self):
        return list(range(len(self.rows)))

    def item(self, idx: int) -> dict:
        return {"values": self.rows[idx][0], "tag": self.rows[idx][1]}

    def set_row_tag(self, idx: int, tag: str):
        if 0 <= idx < len(self.rows):
            vals, _ = self.rows[idx]
            self.rows[idx] = (vals, tag)
            self._draw_rows()

    def __del__(self):
        try:
            _all_tables.remove(self)
        except ValueError:
            pass
