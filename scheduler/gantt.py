import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

COLORS = [
    "#58A6FF", "#3FB950", "#D29922", "#F85149",
    "#BC8CFF", "#39C5CF", "#FF7B72", "#FFA657",
    "#79C0FF", "#56D364"
]
DIM_ALPHA = 0.18


def draw_gantt(timeline, highlight_pid=None):
    """
    Draw Gantt chart.
    highlight_pid : if set, that PID is drawn bright and all others dimmed.
    """
    if not timeline:
        return

    fig, ax = plt.subplots(figsize=(14, 3))
    fig.patch.set_facecolor("#0D1117")
    ax.set_facecolor("#161B22")

    pid_set   = sorted(set(pid for pid, _, _ in timeline))
    color_map = {pid: COLORS[i % len(COLORS)] for i, pid in enumerate(pid_set)}

    for pid, start, end in timeline:
        color = color_map[pid]
        alpha = 1.0
        if highlight_pid is not None and pid != highlight_pid:
            alpha = DIM_ALPHA

        ax.barh(y=0, width=end - start, left=start,
                height=0.55, color=color, edgecolor="#0D1117",
                linewidth=0.8, alpha=alpha)

        if (end - start) >= 1 and alpha > 0.3:
            ax.text(start + (end - start) / 2, 0, f"P{pid}",
                    ha="center", va="center",
                    color="#0D1117", fontsize=9, fontweight="bold",
                    fontfamily="Consolas")

    all_times = sorted(set(t for _, s, e in timeline for t in (s, e)))
    ax.set_xticks(all_times)
    ax.set_xticklabels([str(t) for t in all_times],
                       color="#8B949E", fontsize=8, fontfamily="Consolas")
    ax.tick_params(axis="x", colors="#8B949E", length=4)
    ax.set_yticks([])
    ax.set_xlabel("Time Units", color="#8B949E", fontsize=9,
                  fontfamily="Consolas")

    title = "Gantt Chart — Process Execution Timeline"
    if highlight_pid is not None:
        title += f"  (P{highlight_pid} highlighted)"
    ax.set_title(title, color="#E6EDF3", fontsize=11,
                 fontfamily="Consolas", fontweight="bold", pad=10)

    for spine in ax.spines.values():
        spine.set_color("#30363D")

    patches = [mpatches.Patch(color=color_map[pid], label=f"P{pid}")
               for pid in pid_set]
    ax.legend(handles=patches, loc="upper right",
              facecolor="#1C2333", edgecolor="#30363D",
              labelcolor="#E6EDF3", fontsize=8, framealpha=0.9)

    plt.tight_layout(pad=1.2)
    plt.show()
