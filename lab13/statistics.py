from concurrent.futures import (
    ThreadPoolExecutor,
    ProcessPoolExecutor
)

from time import perf_counter


def run_blocks(blocks, worker, pool=None, max_workers=1):

    if pool is None:
        parts = list(map(worker, blocks))

    else:
        with pool(max_workers=max_workers) as executor:
            parts = list(executor.map(worker, blocks))

    from workers import combine_results

    return combine_results(parts)


def measure(blocks, worker, pool=None, max_workers=1):

    times = []

    for _ in range(3):

        start = perf_counter()

        result = run_blocks(
            blocks, worker, pool, max_workers
        )

        end = perf_counter()

        times.append(end - start)

    sorted_times = sorted(times)
    middle = sorted_times[1]

    return result, times, middle


def compare(blocks, worker):

    for workers in (1, 2, 4):

        result, times, med = measure(
            blocks, worker, ThreadPoolExecutor, workers
        )

        print("\nРаботников:", workers)
        print("Результат:", result)
        print("Времена:", times)
        print("Медиана:", round(med, 5), "секунд") 