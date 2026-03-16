import customtkinter as ctk
from tkinter import ttk, messagebox
from scheduler.algorithms import *
from scheduler.gantt import draw_gantt
from utils.excel_export import export_to_excel

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

root = ctk.CTk()
root.title("Process Scheduling Simulator")
root.geometry("1150x750")

# ================= SCROLLABLE FRAME =================

main_frame = ctk.CTkScrollableFrame(root, width=1100, height=700)
main_frame.pack(fill="both", expand=True)

# ================= HEADER =================

header = ctk.CTkFrame(main_frame)
header.pack(fill="x", pady=10)

title = ctk.CTkLabel(header, text="Process Scheduling Simulator", font=("Arial",26,"bold"),bg_color="White",text_color="black")
title.pack(expand=True, padx=30)

def toggle_mode():
    if ctk.get_appearance_mode() == "Dark":
        ctk.set_appearance_mode("Light")
    else:
        ctk.set_appearance_mode("Dark")

mode_btn = ctk.CTkButton(header,text="Dark / Light",command=toggle_mode)
mode_btn.pack(side="right", padx=20)

# ================= INPUT =================

input_frame = ctk.CTkFrame(main_frame)
input_frame.pack(pady=10)

arrival_entry = ctk.CTkEntry(input_frame,placeholder_text="Arrival Time")
arrival_entry.grid(row=0,column=0,padx=10)

burst_entry = ctk.CTkEntry(input_frame,placeholder_text="Burst Time")
burst_entry.grid(row=0,column=1,padx=10)

priority_entry = ctk.CTkEntry(input_frame,placeholder_text="Priority (Optional)")
priority_entry.grid(row=0,column=2,padx=10)

quantum_entry = ctk.CTkEntry(input_frame,placeholder_text="Quantum (Optional)")
quantum_entry.grid(row=0,column=3,padx=10)

# ================= TABLE STYLE =================

style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Treeview",
    background="white",
    foreground="black",
    rowheight=28,
    fieldbackground="white",
)

style.configure(
    "Treeview.Heading",
    font=("Arial",11,"bold")
)

# ================= PROCESS TABLE =================

table_frame = ctk.CTkFrame(main_frame)
table_frame.pack(pady=10)

columns=("PID","Arrival","Burst","Priority","Quantum")

table=ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings",
    height=8
)

for col in columns:
    table.heading(col,text=col)
    table.column(col,width=130,anchor="center")

table.pack(side="left")

scroll=ttk.Scrollbar(table_frame,orient="vertical",command=table.yview)
table.configure(yscrollcommand=scroll.set)
scroll.pack(side="right",fill="y")

# ================= AUTO PID =================

pid_counter=1

def add_process():

    global pid_counter

    arrival=arrival_entry.get()
    burst=burst_entry.get()
    priority=priority_entry.get()
    quantum=quantum_entry.get()

    if arrival=="" or burst=="":
        messagebox.showerror("Error","Arrival and Burst required")
        return

    try:
        arrival=int(arrival)
        burst=int(burst)
        priority=int(priority) if priority!="" else 0
        quantum=int(quantum) if quantum!="" else 0
    except:
        messagebox.showerror("Error","Invalid values")
        return

    table.insert(
        "",
        "end",
        values=(pid_counter,arrival,burst,priority,quantum)
    )

    pid_counter+=1

    arrival_entry.delete(0,"end")
    burst_entry.delete(0,"end")
    priority_entry.delete(0,"end")
    quantum_entry.delete(0,"end")

add_btn=ctk.CTkButton(main_frame,text="Add Process",command=add_process)
add_btn.pack(pady=10)

# ================= ALGORITHM SELECT =================

algo_var=ctk.StringVar(value="FCFS")

algos=[
"FCFS",
"SJF Non Preemptive",
"SJF Preemptive",
"Priority Non Preemptive",
"Priority Preemptive",
"Round Robin"
]

algo_menu=ctk.CTkOptionMenu(main_frame,variable=algo_var,values=algos)
algo_menu.pack(pady=10)

# ================= RESULT TABLE =================

result_frame=ctk.CTkFrame(main_frame)
result_frame.pack(pady=10)

res_cols=("PID","Completion","Turnaround","Waiting")

result_table=ttk.Treeview(
    result_frame,
    columns=res_cols,
    show="headings",
    height=6
)

for c in res_cols:
    result_table.heading(c,text=c)
    result_table.column(c,width=140,anchor="center")

result_table.pack()

# ================= METRICS BOX =================

metrics_box=ctk.CTkFrame(main_frame)
metrics_box.pack(pady=10)

avg_wait_label=ctk.CTkLabel(metrics_box,text="Average Waiting Time: -",font=("Arial",14))
avg_wait_label.pack(pady=5)

avg_turn_label=ctk.CTkLabel(metrics_box,text="Average Turnaround Time: -",font=("Arial",14))
avg_turn_label.pack(pady=5)

# ================= RUN SIMULATION =================

result_data=[]

def run_scheduler():

    global result_data

    processes=[]
    process_info={}

    for row in table.get_children():

        v=table.item(row)['values']

        p=Process(
            pid=v[0],
            arrival=v[1],
            burst=v[2],
            priority=v[3]
        )

        processes.append(p)

        process_info[v[0]]={
            "arrival":v[1],
            "burst":v[2],
            "priority":v[3],
            "quantum":v[4]
        }

    if len(processes)==0:
        messagebox.showerror("Error","Add processes first")
        return

    algo=algo_var.get()

    if algo=="FCFS":
        result,timeline=fcfs(processes)

    elif algo=="SJF Non Preemptive":
        result,timeline=sjf_non_preemptive(processes)

    elif algo=="SJF Preemptive":
        result,timeline=sjf_preemptive(processes)

    elif algo=="Priority Non Preemptive":
        result,timeline=priority_non_preemptive(processes)

    elif algo=="Priority Preemptive":
        result,timeline=priority_preemptive(processes)

    elif algo=="Round Robin":

        try:
            q=int(quantum_entry.get())
        except:
            messagebox.showerror("Error","Enter Quantum")
            return

        result,timeline=round_robin(processes,q)

    for r in result_table.get_children():
        result_table.delete(r)

    total_wt=0
    total_tat=0

    result_data=[]

    for p in result:

        tat=p.completion-p.arrival
        wt=tat-p.burst

        result_table.insert("", "end", values=(p.pid,p.completion,tat,wt))

        info=process_info[p.pid]

        result_data.append([
            p.pid,
            info["arrival"],
            info["burst"],
            info["priority"],
            info["quantum"],
            p.completion,
            tat,
            wt
        ])

        total_wt+=wt
        total_tat+=tat

    avg_wt=total_wt/len(result)
    avg_tat=total_tat/len(result)

    avg_wait_label.configure(text=f"Average Waiting Time: {avg_wt:.2f}")
    avg_turn_label.configure(text=f"Average Turnaround Time: {avg_tat:.2f}")

    draw_gantt(timeline)

run_btn=ctk.CTkButton(main_frame,text="Run Simulation",command=run_scheduler)
run_btn.pack(pady=10)

# ================= EXPORT =================

def export_results():

    if len(result_data)==0:
        messagebox.showerror("Error","Run simulation first")
        return

    avg_wt = avg_wait_label.cget("text").split(":")[1].strip()
    avg_tat = avg_turn_label.cget("text").split(":")[1].strip()

    data=[]

    data.append(["PID","Arrival","Burst","Priority","Quantum","Completion","Turnaround","Waiting"])

    for r in result_data:
        data.append(r)

    data.append([])
    data.append(["Average Waiting Time",avg_wt])
    data.append(["Average Turnaround Time",avg_tat])

    export_to_excel(data)

    messagebox.showinfo("Success","Excel exported")

export_btn=ctk.CTkButton(main_frame,text="Export to Excel",command=export_results)
export_btn.pack(pady=20)

root.mainloop()
