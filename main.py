import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
from scheduler.algorithms import *
from scheduler.gantt import draw_gantt
from excel_export import export_to_excel
from bordered_table import BorderedTable, set_theme

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

# ─── Palette (dark defaults) ──────────────────────────────────────────────────
DARK_BG       = "#0D1117"
PANEL_BG      = "#161B22"
CARD_BG       = "#1C2333"
BORDER        = "#30363D"
ACCENT        = "#58A6FF"
ACCENT_GREEN  = "#3FB950"
ACCENT_RED    = "#F85149"
ACCENT_ORANGE = "#D29922"
TEXT_PRIMARY  = "#E6EDF3"
TEXT_MUTED    = "#8B949E"

# Light palette
L_DARK_BG  = "#F0F2F5"
L_PANEL_BG = "#E4E8F0"
L_CARD_BG  = "#FFFFFF"
L_BORDER   = "#C8CDD8"
L_TEXT     = "#0D1117"
L_MUTED    = "#5A6070"

IS_DARK = [True]   # mutable so closures can read it

# ─── Fonts ────────────────────────────────────────────────────────────────────
FONT_TITLE   = ("Consolas", 20, "bold")
FONT_HEADING = ("Consolas", 12, "bold")
FONT_BODY    = ("Consolas", 11)
FONT_SMALL   = ("Consolas", 11)
FONT_TAG     = ("Consolas", 10, "bold")
FONT_BTN     = ("Consolas", 12, "bold")

# ─── Root ─────────────────────────────────────────────────────────────────────
root = ctk.CTk()
root.title("Process Scheduling Simulator")
root.geometry("1240x860")
root.configure(fg_color=DARK_BG)

scroll_root = ctk.CTkScrollableFrame(root, fg_color=DARK_BG,
                                      scrollbar_button_color=BORDER)
scroll_root.pack(fill="both", expand=True)

# ─── Theme helpers ────────────────────────────────────────────────────────────
def _c(dark_val, light_val):
    return dark_val if IS_DARK[0] else light_val

def _darken(hex_color):
    c = hex_color.lstrip("#")
    r, g, b = int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
    return f"#{max(0,r-30):02X}{max(0,g-30):02X}{max(0,b-30):02X}"

# All widgets that need repaint on theme toggle
_theme_widgets: list = []   # (widget, attr_dict_callable)

def _reg(widget, fn):
    """Register a widget for theme refresh."""
    _theme_widgets.append((widget, fn))
    return widget

def toggle_mode():
    IS_DARK[0] = not IS_DARK[0]
    mode = "Dark" if IS_DARK[0] else "Light"
    ctk.set_appearance_mode(mode)
    set_theme(mode)  # refresh all BorderedTable instances

    bg  = DARK_BG  if IS_DARK[0] else L_DARK_BG
    pbg = PANEL_BG if IS_DARK[0] else L_PANEL_BG
    cbg = CARD_BG  if IS_DARK[0] else L_CARD_BG
    brd = BORDER   if IS_DARK[0] else L_BORDER
    txt = TEXT_PRIMARY if IS_DARK[0] else L_TEXT
    muted = TEXT_MUTED if IS_DARK[0] else L_MUTED

    root.configure(fg_color=bg)
    scroll_root.configure(fg_color=bg)
    body.configure(fg_color=bg)
    left_col.configure(fg_color=bg)
    right_col.configure(fg_color=bg)
    header.configure(fg_color=pbg)

    for widget, fn in _theme_widgets:
        try:
            fn(widget, cbg, pbg, bg, brd, txt, muted)
        except Exception:
            pass

# ─── Widget factories ─────────────────────────────────────────────────────────
def section_label(parent, text):
    row = ctk.CTkFrame(parent, fg_color="transparent")
    row.pack(fill="x", padx=20, pady=(16, 4))
    ctk.CTkLabel(row, text="▸ " + text, font=FONT_HEADING,
                 text_color=ACCENT).pack(side="left")
    ctk.CTkFrame(row, fg_color=BORDER, height=1).pack(
        side="left", fill="x", expand=True, padx=(10, 0), pady=6)

def card(parent, **kw):
    return ctk.CTkFrame(parent, fg_color=CARD_BG, corner_radius=10,
                        border_width=1, border_color=BORDER, **kw)

def make_btn(parent, text, cmd, color=ACCENT, tcolor="#000000",
             width=160, height=40):
    return ctk.CTkButton(parent, text=text, command=cmd,
                         fg_color=color, hover_color=_darken(color),
                         text_color=tcolor, font=FONT_BTN,
                         corner_radius=6, height=height, width=width)

# ══════════════════════════════════════════════════════════════════════════════
#  HEADER
# ══════════════════════════════════════════════════════════════════════════════
header = ctk.CTkFrame(scroll_root, fg_color=PANEL_BG, corner_radius=0, height=64)
header.pack(fill="x")

hL = ctk.CTkFrame(header, fg_color="transparent")
hL.pack(side="left", padx=24, pady=10)
ctk.CTkLabel(hL, text="⚙  Process Scheduling Simulator",
             font=FONT_TITLE, text_color=TEXT_PRIMARY).pack(side="left")
ctk.CTkLabel(hL, text="  v3.0  ", font=FONT_TAG,
             text_color=ACCENT, fg_color="#0D2044",
             corner_radius=4).pack(side="left", padx=8)

hR = ctk.CTkFrame(header, fg_color="transparent")
hR.pack(side="right", padx=24, pady=10)
ctk.CTkLabel(hR, text="University of Kotli  ·  OS Project",
             font=FONT_SMALL, text_color=TEXT_MUTED).pack(side="left", padx=12)

ctk.CTkButton(hR, text="◑  Theme", command=toggle_mode,
              fg_color=CARD_BG, hover_color=BORDER, border_width=1,
              border_color=BORDER, text_color=TEXT_PRIMARY,
              font=FONT_SMALL, corner_radius=6, width=110, height=34).pack(side="left")

# ══════════════════════════════════════════════════════════════════════════════
#  LAYOUT
# ══════════════════════════════════════════════════════════════════════════════
body = ctk.CTkFrame(scroll_root, fg_color=DARK_BG)
body.pack(fill="both", expand=True, padx=0, pady=0)

left_col  = ctk.CTkFrame(body, fg_color=DARK_BG)
right_col = ctk.CTkFrame(body, fg_color=DARK_BG)
left_col.pack(side="left",  fill="both", expand=True, padx=(12, 6), pady=8)
right_col.pack(side="left", fill="both", expand=True, padx=(6, 12), pady=8)

# ══════════════════════════════════════════════════════════════════════════════
#  LEFT — Input + Process Queue
# ══════════════════════════════════════════════════════════════════════════════
section_label(left_col, "PROCESS INPUT")

inp_card = card(left_col)
inp_card.pack(fill="x", padx=0, pady=(0, 8))

ig = ctk.CTkFrame(inp_card, fg_color="transparent")
ig.pack(fill="x", padx=16, pady=14)

def labeled_entry(parent, col, label, ph, width=130):
    f = ctk.CTkFrame(parent, fg_color="transparent")
    f.grid(row=0, column=col, padx=6)
    ctk.CTkLabel(f, text=label, font=FONT_SMALL,
                 text_color=TEXT_MUTED).pack(anchor="w")
    e = ctk.CTkEntry(f, placeholder_text=ph, width=width, height=38,
                     fg_color=DARK_BG, border_color=BORDER,
                     text_color=TEXT_PRIMARY, font=FONT_BODY,
                     corner_radius=6)
    e.pack()
    return e

arrival_entry  = labeled_entry(ig, 0, "Arrival Time",  "0")
burst_entry    = labeled_entry(ig, 1, "Burst Time",    "1")
priority_entry = labeled_entry(ig, 2, "Priority",      "0 (opt)")
quantum_entry  = labeled_entry(ig, 3, "Time Quantum",  "2 (RR)")

pid_counter = [1]

def add_process():
    arr = arrival_entry.get().strip()
    bst = burst_entry.get().strip()
    pri = priority_entry.get().strip()
    qnt = quantum_entry.get().strip()
    if not arr or not bst:
        messagebox.showerror("Missing Input",
                             "Arrival Time and Burst Time are required.")
        return
    try:
        arr_v = int(arr)
        bst_v = int(bst)
        pri_v = int(pri) if pri else 0
        qnt_v = int(qnt) if qnt else 0
    except ValueError:
        messagebox.showerror("Invalid Input", "Enter numeric values only.")
        return
    proc_table.insert((f"P{pid_counter[0]}", arr_v, bst_v, pri_v, qnt_v))
    pid_counter[0] += 1
    for e in (arrival_entry, burst_entry, priority_entry, quantum_entry):
        e.delete(0, "end")
    update_status(f"Process P{pid_counter[0]-1} added  ✓", ACCENT_GREEN)

btn_row = ctk.CTkFrame(inp_card, fg_color="transparent")
btn_row.pack(fill="x", padx=16, pady=(0, 14))

make_btn(btn_row, "＋  Add Process", add_process,
         color=ACCENT, tcolor="#000000", width=160, height=40).pack(side="left")

def clear_all():
    proc_table.delete_all()
    pid_counter[0] = 1
    update_status("All processes cleared", ACCENT_ORANGE)

make_btn(btn_row, "✕  Clear All", clear_all,
         color=CARD_BG, tcolor=ACCENT_RED, width=120, height=40).pack(
             side="left", padx=8)

# ─── Process Queue Table ──────────────────────────────────────────────────────
section_label(left_col, "PROCESS QUEUE")

tbl_card = card(left_col)
tbl_card.pack(fill="both", expand=True, padx=0, pady=(0, 8))

tbl_inner = tk.Frame(tbl_card, bg=CARD_BG)
tbl_inner.pack(fill="both", expand=True, padx=8, pady=8)

# Columns: (label, relative_weight) — widths computed from actual canvas width
PROC_COLS = [("PID", 1), ("Arrival", 1), ("Burst", 1),
             ("Priority", 1), ("Quantum", 1)]

proc_table = BorderedTable(tbl_inner, columns=PROC_COLS,
                            row_height=30, max_visible_rows=9)
proc_table.pack(fill="both", expand=True)

# ══════════════════════════════════════════════════════════════════════════════
#  RIGHT — Algorithm + Mode + Results
# ══════════════════════════════════════════════════════════════════════════════
section_label(right_col, "ALGORITHM & SIMULATION MODE")

algo_card = card(right_col)
algo_card.pack(fill="x", padx=0, pady=(0, 8))

algo_inner = ctk.CTkFrame(algo_card, fg_color="transparent")
algo_inner.pack(fill="x", padx=16, pady=14)

ctk.CTkLabel(algo_inner, text="CPU Scheduling Algorithm",
             font=FONT_SMALL, text_color=TEXT_MUTED).pack(anchor="w")

algo_var = ctk.StringVar(value="FCFS")
algos = ["FCFS", "SJF Non Preemptive", "SJF Preemptive (SRTF)",
         "Priority Non Preemptive", "Priority Preemptive", "Round Robin"]

algo_menu = ctk.CTkOptionMenu(algo_inner, variable=algo_var, values=algos,
                               fg_color=DARK_BG, button_color=ACCENT,
                               button_hover_color=_darken(ACCENT),
                               dropdown_fg_color=PANEL_BG,
                               dropdown_hover_color=CARD_BG,
                               text_color=TEXT_PRIMARY,
                               font=FONT_BODY, corner_radius=6,
                               width=340, height=40)
algo_menu.pack(anchor="w", pady=(4, 0))

ALGO_INFO = {
    "FCFS":                    ("Non-Preemptive", "Processes served in arrival order"),
    "SJF Non Preemptive":      ("Non-Preemptive", "Shortest burst runs first"),
    "SJF Preemptive (SRTF)":  ("Preemptive",     "Shortest remaining time first"),
    "Priority Non Preemptive": ("Non-Preemptive", "Lowest priority number runs first"),
    "Priority Preemptive":     ("Preemptive",     "Higher priority can preempt"),
    "Round Robin":             ("Preemptive",     "Time-shared — enter quantum above"),
}

info_row = ctk.CTkFrame(algo_inner, fg_color="transparent")
info_row.pack(anchor="w", pady=(6, 0))
tag_lbl  = ctk.CTkLabel(info_row, text="", font=FONT_TAG,
                         fg_color="#0D2044", text_color=ACCENT, corner_radius=4)
tag_lbl.pack(side="left", padx=(0, 8))
desc_lbl = ctk.CTkLabel(info_row, text="", font=FONT_SMALL, text_color=TEXT_MUTED)
desc_lbl.pack(side="left")

def update_algo_info(*_):
    v = algo_var.get()
    t, d = ALGO_INFO.get(v, ("", ""))
    tag_lbl.configure(text=f"  {t}  ")
    desc_lbl.configure(text=d)

algo_var.trace_add("write", update_algo_info)
update_algo_info()

# ── Simulation Mode ───────────────────────────────────────────────────────────
ctk.CTkFrame(algo_inner, fg_color=BORDER, height=1).pack(fill="x", pady=(14, 10))

ctk.CTkLabel(algo_inner, text="Simulation Mode",
             font=FONT_SMALL, text_color=TEXT_MUTED).pack(anchor="w")

sim_mode_var = ctk.StringVar(value="all")

mode_row = ctk.CTkFrame(algo_inner, fg_color="transparent")
mode_row.pack(anchor="w", pady=(6, 0))

ctk.CTkRadioButton(mode_row, text="Run All Processes",
                   variable=sim_mode_var, value="all",
                   font=FONT_SMALL, text_color=TEXT_PRIMARY,
                   radiobutton_width=18, radiobutton_height=18,
                   fg_color=ACCENT, border_color=BORDER).pack(side="left", padx=(0, 20))

ctk.CTkRadioButton(mode_row, text="Step-by-Step",
                   variable=sim_mode_var, value="step",
                   font=FONT_SMALL, text_color=TEXT_PRIMARY,
                   radiobutton_width=18, radiobutton_height=18,
                   fg_color=ACCENT_GREEN, border_color=BORDER).pack(side="left")

step_ctrl_frame = ctk.CTkFrame(algo_inner, fg_color="transparent")

step_info_lbl = ctk.CTkLabel(step_ctrl_frame, text="",
                              font=FONT_SMALL, text_color=ACCENT_ORANGE)
step_info_lbl.pack(side="left", padx=(0, 12))

step_prev_btn = make_btn(step_ctrl_frame, "◀  Prev", lambda: step_navigate(-1),
                          color=CARD_BG, tcolor=TEXT_PRIMARY, width=100, height=36)
step_next_btn = make_btn(step_ctrl_frame, "Next  ▶", lambda: step_navigate(+1),
                          color=ACCENT_GREEN, tcolor="#000000", width=100, height=36)
step_prev_btn.pack(side="left", padx=(0, 8))
step_next_btn.pack(side="left")

def on_mode_change(*_):
    if sim_mode_var.get() == "step":
        step_ctrl_frame.pack(anchor="w", pady=(8, 0))
    else:
        step_ctrl_frame.pack_forget()

sim_mode_var.trace_add("write", on_mode_change)

# ── Action Buttons ────────────────────────────────────────────────────────────
btns_frame = ctk.CTkFrame(algo_inner, fg_color="transparent")
btns_frame.pack(anchor="w", pady=(14, 0))

make_btn(btns_frame, "▶  Run Simulation", lambda: run_scheduler(),
         color=ACCENT_GREEN, tcolor="#000000", width=190, height=42).pack(side="left")
make_btn(btns_frame, "⬇  Export Excel", lambda: export_results(),
         color=CARD_BG, tcolor=ACCENT, width=160, height=42).pack(
             side="left", padx=(10, 0))

# ─── Results Table ────────────────────────────────────────────────────────────
section_label(right_col, "SIMULATION RESULTS")

res_card = card(right_col)
res_card.pack(fill="x", padx=0, pady=(0, 8))

res_inner = tk.Frame(res_card, bg=CARD_BG)
res_inner.pack(fill="both", padx=8, pady=8)

RES_COLS = [("PID", 1), ("Completion", 1), ("Turnaround", 1),
            ("Waiting", 1), ("Response", 1)]

result_table = BorderedTable(res_inner, columns=RES_COLS,
                              row_height=30, max_visible_rows=7)
result_table.pack(fill="x")

# ─── Metrics ──────────────────────────────────────────────────────────────────
section_label(right_col, "PERFORMANCE METRICS")

metrics_row = ctk.CTkFrame(right_col, fg_color="transparent")
metrics_row.pack(fill="x", padx=0, pady=(0, 8))

def metric_card(parent, title):
    f = ctk.CTkFrame(parent, fg_color=CARD_BG, corner_radius=10,
                     border_width=1, border_color=BORDER)
    f.pack(side="left", expand=True, fill="both", padx=4)
    ctk.CTkLabel(f, text=title, font=FONT_SMALL,
                 text_color=TEXT_MUTED).pack(pady=(10, 2))
    lbl = ctk.CTkLabel(f, text="—",
                       font=("Consolas", 20, "bold"), text_color=ACCENT)
    lbl.pack(pady=(0, 10))
    return lbl

avg_wait_lbl = metric_card(metrics_row, "Avg Waiting Time")
avg_turn_lbl = metric_card(metrics_row, "Avg Turnaround Time")
cpu_util_lbl = metric_card(metrics_row, "CPU Utilization")

# ─── Status Bar ───────────────────────────────────────────────────────────────
status_bar = ctk.CTkFrame(scroll_root, fg_color=PANEL_BG,
                           corner_radius=0, height=32)
status_bar.pack(fill="x", side="bottom")

status_lbl = ctk.CTkLabel(status_bar,
                           text="Ready — add processes and run simulation",
                           font=FONT_SMALL, text_color=TEXT_MUTED)
status_lbl.pack(side="left", padx=20)

algo_status_lbl = ctk.CTkLabel(status_bar, text="",
                                font=FONT_SMALL, text_color=TEXT_MUTED)
algo_status_lbl.pack(side="right", padx=20)

def update_status(msg, color=TEXT_MUTED):
    status_lbl.configure(text=msg, text_color=color)

# ══════════════════════════════════════════════════════════════════════════════
#  SIMULATION STATE
# ══════════════════════════════════════════════════════════════════════════════
_sim_timeline    = []
_sim_result_rows = []
_step_index      = 0
_algo_name       = ""


def _collect_processes():
    rows = proc_table.get_children()
    if not rows:
        messagebox.showerror("No Processes",
                             "Please add at least one process first.")
        return None, None
    processes    = []
    process_info = {}
    for i in rows:
        v       = proc_table.item(i)["values"]
        pid_num = int(str(v[0]).replace("P", ""))
        p = Process(pid=pid_num, arrival=int(v[1]),
                    burst=int(v[2]), priority=int(v[3]))
        processes.append(p)
        process_info[pid_num] = {
            "arrival":  int(v[1]),
            "burst":    int(v[2]),
            "priority": int(v[3]),
            "quantum":  int(v[4]),
        }
    return processes, process_info


def _run_algorithm(processes):
    algo = algo_var.get()
    if algo == "FCFS":
        return fcfs(processes)
    elif algo == "SJF Non Preemptive":
        return sjf_non_preemptive(processes)
    elif algo == "SJF Preemptive (SRTF)":
        return sjf_preemptive(processes)
    elif algo == "Priority Non Preemptive":
        return priority_non_preemptive(processes)
    elif algo == "Priority Preemptive":
        return priority_preemptive(processes)
    elif algo == "Round Robin":
        # Get quantum: first from quantum_entry, then from process table rows
        qv = quantum_entry.get().strip()
        if not qv:
            # Try to get from any row in process table
            rows = proc_table.get_children()
            for i in rows:
                v = proc_table.item(i)["values"]
                if int(v[4]) > 0:
                    qv = str(v[4])
                    break
        if not qv or qv == "0":
            messagebox.showerror(
                "Missing Quantum",
                "Round Robin needs a Time Quantum.\n"
                "Enter it in the Time Quantum field above,\n"
                "or set Quantum column when adding processes.")
            raise ValueError("no quantum")
        q = int(qv)
        return round_robin(processes, q)
    raise ValueError(f"Unknown algorithm: {algo}")


def _build_result_rows(result, process_info):
    rows = []
    for p in result:
        tat  = p.completion - p.arrival
        wt   = tat - p.burst
        resp = (p.start - p.arrival) if p.start is not None else wt
        info = process_info[p.pid]
        rows.append({
            "pid":        f"P{p.pid}",
            "arrival":    info["arrival"],
            "burst":      info["burst"],
            "priority":   info["priority"],
            "quantum":    info["quantum"],
            "completion": p.completion,
            "turnaround": tat,
            "waiting":    wt,
            "response":   resp,
        })
    return rows


def _populate_result_table(rows, highlight_idx=None):
    result_table.delete_all()
    if not rows:
        return
    wt_vals = [r["waiting"] for r in rows]
    min_wt  = min(wt_vals)
    max_wt  = max(wt_vals)
    multi   = len(rows) > 1

    for i, r in enumerate(rows):
        if highlight_idx is not None and i != highlight_idx:
            continue
        tag = "normal"
        if r["waiting"] == min_wt:
            tag = "best"
        elif r["waiting"] == max_wt and multi:
            tag = "worst"
        result_table.insert(
            (r["pid"], r["completion"], r["turnaround"],
             r["waiting"], r["response"]),
            tag=tag)


def _update_metrics(rows):
    if not rows or not _sim_timeline:
        return
    n       = len(rows)
    avg_wt  = sum(r["waiting"]    for r in rows) / n
    avg_tat = sum(r["turnaround"] for r in rows) / n

    total_busy = sum(e - s for _, s, e in _sim_timeline)
    total_span = (max(e for _, _, e in _sim_timeline)
                  - min(s for _, s, _ in _sim_timeline))
    util = (total_busy / total_span * 100) if total_span > 0 else 100

    avg_wait_lbl.configure(text=f"{avg_wt:.2f}")
    avg_turn_lbl.configure(text=f"{avg_tat:.2f}")
    cpu_util_lbl.configure(
        text=f"{util:.1f}%",
        text_color=ACCENT_GREEN if util >= 90 else ACCENT_ORANGE)


# ══════════════════════════════════════════════════════════════════════════════
#  RUN SCHEDULER
# ══════════════════════════════════════════════════════════════════════════════
def run_scheduler():
    global _sim_timeline, _sim_result_rows, _step_index, _algo_name

    processes, process_info = _collect_processes()
    if processes is None:
        return

    try:
        result, timeline = _run_algorithm(processes)
    except Exception as ex:
        if str(ex) != "no quantum":
            messagebox.showerror("Simulation Error", str(ex))
        return

    _sim_timeline    = timeline
    _algo_name       = algo_var.get()

    result_sorted    = sorted(result, key=lambda p: p.pid)
    _sim_result_rows = _build_result_rows(result_sorted, process_info)

    if sim_mode_var.get() == "all":
        _populate_result_table(_sim_result_rows)
        _update_metrics(_sim_result_rows)
        algo_status_lbl.configure(
            text=f"Algorithm: {_algo_name}  ·  Processes: {len(result)}")
        update_status(
            f"Simulation complete ✓  —  {len(result)} processes, {_algo_name}",
            ACCENT_GREEN)
        draw_gantt(timeline)
    else:
        _step_index = 0
        _show_step(0)
        update_status("Step-by-step mode — use Prev / Next",
                      ACCENT_ORANGE)


# ══════════════════════════════════════════════════════════════════════════════
#  STEP-BY-STEP
# ══════════════════════════════════════════════════════════════════════════════
def _show_step(idx):
    global _step_index
    _step_index = idx
    n   = len(_sim_result_rows)
    if n == 0:
        return
    row = _sim_result_rows[idx]

    _populate_result_table(_sim_result_rows, highlight_idx=idx)

    avg_wait_lbl.configure(text=str(row["waiting"]))
    avg_turn_lbl.configure(text=str(row["turnaround"]))
    cpu_util_lbl.configure(text=row["pid"], text_color=ACCENT)

    step_info_lbl.configure(text=f"Step {idx+1}/{n}  —  {row['pid']}")
    step_prev_btn.configure(state="normal" if idx > 0 else "disabled")
    step_next_btn.configure(
        text="Next  ▶" if idx < n - 1 else "✓  Done",
        state="normal")

    pid_num = int(row["pid"].replace("P", ""))
    algo_status_lbl.configure(
        text=f"{_algo_name}  ·  {row['pid']}  ·  "
             f"WT={row['waiting']}  TAT={row['turnaround']}")
    draw_gantt(_sim_timeline, highlight_pid=pid_num)


def step_navigate(direction):
    global _step_index
    n = len(_sim_result_rows)
    if n == 0:
        return
    new_idx = _step_index + direction
    if 0 <= new_idx < n:
        _show_step(new_idx)
    elif new_idx >= n:
        _populate_result_table(_sim_result_rows)
        _update_metrics(_sim_result_rows)
        step_info_lbl.configure(text=f"All {n} shown")
        step_next_btn.configure(text="Next  ▶", state="disabled")
        step_prev_btn.configure(state="normal")
        update_status("Step-by-step complete ✓", ACCENT_GREEN)
        draw_gantt(_sim_timeline)


# ══════════════════════════════════════════════════════════════════════════════
#  EXPORT
# ══════════════════════════════════════════════════════════════════════════════
def export_results():
    if not _sim_result_rows:
        messagebox.showerror("No Data", "Run the simulation first.")
        return
    awv = avg_wait_lbl.cget("text")
    atv = avg_turn_lbl.cget("text")
    try:
        awt = float(awv)
    except ValueError:
        awt = 0.0
    try:
        att = float(atv)
    except ValueError:
        att = 0.0
    ok = export_to_excel(
        result_data=_sim_result_rows,
        avg_wt=awt,
        avg_tat=att,
        algo_name=_algo_name or algo_var.get()
    )
    if ok:
        update_status("Excel exported successfully ✓", ACCENT_GREEN)


root.mainloop()