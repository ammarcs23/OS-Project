def calculate_metrics(processes):

    results = []

    for p in processes:

        tat = p.completion - p.arrival
        wt = tat - p.burst

        results.append({
            "pid": p.pid,
            "completion": p.completion,
            "turnaround": tat,
            "waiting": wt
        })

    return results