import matplotlib.pyplot as plt

def draw_gantt(timeline):

    fig, ax = plt.subplots()

    colors = {}

    for pid, start, end in timeline:

        if pid not in colors:
            colors[pid] = f"C{pid % 10}"

        ax.barh(
            y=0,
            width=end-start,
            left=start,
            height=0.5,
            color=colors[pid],
            edgecolor="black"
        )

        ax.text(
            start + (end-start)/2,
            0,
            f"P{pid}",
            ha='center',
            va='center',
            color='white',
            fontsize=10
        )

    ax.set_xlabel("Time")
    ax.set_yticks([])
    ax.set_title("Gantt Chart")

    plt.show()