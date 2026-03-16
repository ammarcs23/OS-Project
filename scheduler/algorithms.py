from collections import deque

class Process:
    def __init__(self, pid, arrival, burst, priority=0):
        self.pid = pid
        self.arrival = arrival
        self.burst = burst
        self.remaining = burst
        self.priority = priority

        self.start = None
        self.completion = 0


# =========================
# FCFS (Non-Preemptive)
# =========================
def fcfs(processes):

    processes.sort(key=lambda x: x.arrival)

    time = 0
    timeline = []

    for p in processes:

        if time < p.arrival:
            time = p.arrival

        start = time
        end = time + p.burst

        p.start = start
        p.completion = end

        timeline.append((p.pid, start, end))

        time = end

    return processes, timeline


# =========================
# SJF (Non-Preemptive)
# =========================
def sjf_non_preemptive(processes):

    processes = sorted(processes, key=lambda x: x.arrival)

    time = 0
    completed = []
    timeline = []
    ready = []

    while len(completed) < len(processes):

        for p in processes:
            if p.arrival <= time and p not in ready and p not in completed:
                ready.append(p)

        if not ready:
            time += 1
            continue

        ready.sort(key=lambda x: x.burst)

        current = ready.pop(0)

        start = time
        end = time + current.burst

        current.start = start
        current.completion = end

        timeline.append((current.pid, start, end))

        time = end
        completed.append(current)

    return completed, timeline


# =========================
# SJF Preemptive (SRTF)
# =========================
def sjf_preemptive(processes):

    time = 0
    completed = 0
    n = len(processes)
    timeline = []
    last_pid = None
    start_time = 0

    while completed < n:

        ready = [p for p in processes if p.arrival <= time and p.remaining > 0]

        if not ready:
            time += 1
            continue

        current = min(ready, key=lambda x: x.remaining)

        if last_pid != current.pid:
            if last_pid is not None:
                timeline.append((last_pid, start_time, time))
            start_time = time
            last_pid = current.pid

        current.remaining -= 1

        if current.start is None:
            current.start = time

        time += 1

        if current.remaining == 0:
            current.completion = time
            completed += 1

    timeline.append((last_pid, start_time, time))

    return processes, timeline


# =========================
# Priority (Non-Preemptive)
# =========================
def priority_non_preemptive(processes):

    time = 0
    completed = []
    timeline = []

    while len(completed) < len(processes):

        ready = [p for p in processes if p.arrival <= time and p not in completed]

        if not ready:
            time += 1
            continue

        ready.sort(key=lambda x: x.priority)

        current = ready[0]

        start = time
        end = time + current.burst

        current.start = start
        current.completion = end

        timeline.append((current.pid, start, end))

        time = end
        completed.append(current)

    return completed, timeline


# =========================
# Priority Preemptive
# =========================
def priority_preemptive(processes):

    time = 0
    completed = 0
    n = len(processes)
    timeline = []

    last_pid = None
    start_time = 0

    while completed < n:

        ready = [p for p in processes if p.arrival <= time and p.remaining > 0]

        if not ready:
            time += 1
            continue

        current = min(ready, key=lambda x: x.priority)

        if last_pid != current.pid:
            if last_pid is not None:
                timeline.append((last_pid, start_time, time))
            start_time = time
            last_pid = current.pid

        if current.start is None:
            current.start = time

        current.remaining -= 1

        time += 1

        if current.remaining == 0:
            current.completion = time
            completed += 1

    timeline.append((last_pid, start_time, time))

    return processes, timeline


# =========================
# Round Robin
# =========================
def round_robin(processes, quantum):

    time = 0
    queue = deque()
    timeline = []

    processes.sort(key=lambda x: x.arrival)

    i = 0
    n = len(processes)

    while i < n or queue:

        while i < n and processes[i].arrival <= time:
            queue.append(processes[i])
            i += 1

        if not queue:
            time += 1
            continue

        current = queue.popleft()

        if current.start is None:
            current.start = time

        run_time = min(quantum, current.remaining)

        start = time
        end = time + run_time

        timeline.append((current.pid, start, end))

        time = end
        current.remaining -= run_time

        while i < n and processes[i].arrival <= time:
            queue.append(processes[i])
            i += 1

        if current.remaining > 0:
            queue.append(current)
        else:
            current.completion = time

    return processes, timeline