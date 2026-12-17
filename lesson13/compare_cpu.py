"""Сколько времени займут четыре коротких и четыре длинных расчёта."""

import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from time import perf_counter


def sum_of_squares(n):
    total = 0
    for i in range(n):
        total += i * i
    return total


def compare(sizes):
    start = perf_counter()
    expected = [sum_of_squares(n) for n in sizes]
    times = [perf_counter() - start]
    for executor in (ThreadPoolExecutor, ProcessPoolExecutor):
        # Каждый раз создаём новый пул. В замер войдут и запуск, и остановка.
        start = perf_counter()
        with executor(max_workers=2) as pool:
            results = list(pool.map(sum_of_squares, sizes))
        times.append(perf_counter() - start)
        assert results == expected
    return times


def main():
    if hasattr(sys, "_is_gil_enabled"):
        print("GIL включён" if sys._is_gil_enabled() else "GIL выключен")

    sizes = [20_000, 21_000, 22_000, 23_000]
    short = compare(sizes)
    long = compare([n * 1000 for n in sizes])

    print("Время на четыре расчёта, мс")
    print(f"{'Способ':<16}{'Короткие':>12}{'Длинные':>12}")
    labels = ["По очереди", "Два потока", "Два процесса"]
    for label, small, large in zip(labels, short, long):
        print(f"{label:<16}{small * 1000:>12.1f}{large * 1000:>12.1f}")
    print("В обоих опытах все три способа дали одинаковые суммы.")


if __name__ == "__main__":
    main()
