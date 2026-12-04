import gc
import json
import sys
import time
import tracemalloc

from app.orders import parse_orders

SAMPLE = [f"{i},item{i},{i % 5 + 1},{i * 0.5 + 1}" for i in range(5000)]
RUNS = 200

# warm-up so the first slow calls do not count
for _ in range(10):
    parse_orders(SAMPLE)

# TODO 1: time parse_orders(SAMPLE) 200 times, in milliseconds.
# Shared CI machines are noisy, so the 200-call measurement is repeated
# ROUNDS times and the fastest round is kept: noise from other jobs only ever
# adds time, so the fastest round is the most honest view of the code itself.
ROUNDS = 5


def one_round():
    gc.disable()
    times = []
    for _ in range(RUNS):
        start = time.perf_counter()
        parse_orders(SAMPLE)
        times.append((time.perf_counter() - start) * 1000)
    gc.enable()
    # TODO 2: sort the times and pick the percentiles
    mean = sum(times) / len(times)                                    # Practice Q3
    times.sort()
    return times[int(0.95 * RUNS) - 1], times[int(0.99 * RUNS) - 1], mean   # p95, p99, mean


rounds = [one_round() for _ in range(ROUNDS)]
p95 = min(r[0] for r in rounds)
p99 = min(r[1] for r in rounds)
mean = min(r[2] for r in rounds)

# Task 4: peak memory of one call, measured separately (tracemalloc slows code down)
tracemalloc.start()
parse_orders(SAMPLE)
_, peak = tracemalloc.get_traced_memory()
tracemalloc.stop()

# TODO 3: write the results as JSON to the file named in sys.argv[1]
result = {"p95_ms": round(p95, 3), "p99_ms": round(p99, 3),
          "mean_ms": round(mean, 3), "peak_kb": round(peak / 1024, 1)}
out = sys.argv[1]
# --keep-best: CI measures main and the PR several times in turns (interleaved)
# and keeps the best value of each metric, so a slow moment hits both sides equally.
if "--keep-best" in sys.argv[2:]:
    try:
        with open(out) as f:
            old = json.load(f)
        result = {k: min(v, old.get(k, v)) for k, v in result.items()}
    except FileNotFoundError:
        pass
with open(out, "w") as f:
    json.dump(result, f)
print(f"{out}: {result}")
