"""Benchmark three access patterns over a fixed array of 8-byte double values.

Run with ``python3 random_access_benchmark.py --help`` to see the options.
The benchmark writes measurements to CSV and three dependency-free SVG plots.
"""

import argparse
import array
import csv
import random
import time
from pathlib import Path


def measurement_sizes(n, points):
    start = min(100, n)
    if start == n:
        return [n]

    ratio = (n / start) ** (1 / (points - 1))
    sizes = {start, n}
    sizes.update(round(start * ratio**index) for index in range(1, points - 1))
    return sorted(sizes)


def benchmark(data, sizes, repeats, rng):
    results = {"forward": [], "backward": [], "random": []}
    for k in sizes:
        orders = {
            "forward": range(k),
            "backward": range(k - 1, -1, -1),
            "random": list(range(k)),
        }
        rng.shuffle(orders["random"])

        for name, indices in orders.items():
            elapsed = 0.0
            for _ in range(repeats):
                total = 0.0
                start = time.perf_counter()
                for index in indices:
                    total += data[index]
                elapsed += time.perf_counter() - start

            average_seconds = elapsed / repeats
            results[name].append((k, average_seconds))
            print(
                f"k={k:>10,}  {name:>8}: "
                f"среднее время={average_seconds:.6f} с"
            )

    return results


def write_csv(path, results):
    with path.open("w", newline="", encoding="utf-8") as output:
        writer = csv.writer(output)
        writer.writerow(
            (
                "k",
                "forward_seconds",
                "backward_seconds",
                "random_seconds",
            )
        )
        for row_index, (k, _) in enumerate(results["forward"]):
            writer.writerow(
                (
                    k,
                    *(f"{results[name][row_index][1]:.9f}" for name in results),
                )
            )


def write_svg(path, results, title):
    width, height = 900, 520
    left, right, top, bottom = 90, 30, 55, 85
    plot_width = width - left - right
    plot_height = height - top - bottom
    max_k = results[-1][0]
    max_seconds = max(seconds for _, seconds in results) or 1.0

    def point(k, seconds):
        x = left + plot_width * k / max_k
        y = top + plot_height * (1 - seconds / max_seconds)
        return x, y

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<g font-family="sans-serif" fill="#222">',
        f'<text x="{width / 2}" y="28" text-anchor="middle" font-size="18">{title}</text>',
    ]

    for tick in range(5):
        fraction = tick / 4
        y = top + plot_height * (1 - fraction)
        value = max_seconds * fraction
        lines.extend(
            (
                f'<line x1="{left}" y1="{y:.1f}" x2="{width - right}" y2="{y:.1f}" stroke="#ddd"/>',
                f'<text x="{left - 10}" y="{y + 5:.1f}" text-anchor="end" font-size="12">{value:.4g}</text>',
            )
        )
        x = left + plot_width * fraction
        k_label = round(max_k * fraction)
        lines.extend(
            (
                f'<line x1="{x:.1f}" y1="{top}" x2="{x:.1f}" y2="{height - bottom}" stroke="#eee"/>',
                f'<text x="{x:.1f}" y="{height - bottom + 22}" text-anchor="middle" font-size="12">{k_label:,}</text>',
            )
        )

    points = " ".join(
        f"{point(k, seconds)[0]:.1f},{point(k, seconds)[1]:.1f}"
        for k, seconds in results
    )
    lines.extend(
        (
            f'<polyline points="{points}" fill="none" stroke="#1769aa" stroke-width="2"/>',
        )
    )
    for k, seconds in results:
        x, y = point(k, seconds)
        lines.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="#d1495b">'
            f'<title>k={k}, среднее время={seconds:.6f} с</title></circle>'
        )

    lines.extend(
        (
            f'<line x1="{left}" y1="{top}" x2="{left}" y2="{height - bottom}" stroke="#222"/>',
            f'<line x1="{left}" y1="{height - bottom}" x2="{width - right}" y2="{height - bottom}" stroke="#222"/>',
            f'<text x="{left + plot_width / 2}" y="{height - 22}" text-anchor="middle" font-size="14">Количество обрабатываемых элементов (k)</text>',
            f'<text x="22" y="{top + plot_height / 2}" text-anchor="middle" font-size="14" transform="rotate(-90 22 {top + plot_height / 2})">Среднее время, секунды</text>',
            "</g>",
            "</svg>",
        )
    )
    path.write_text("\n".join(lines), encoding="utf-8")


def parse_args():
    parser = argparse.ArgumentParser(
        description="Измерение последовательного, обратного и случайного обхода массива double."
    )
    parser.add_argument(
        "--n",
        type=int,
        default=1_000_000,
        help="фиксированное количество элементов (по умолчанию: 1000000, около 8 МБ)",
    )
    parser.add_argument(
        "--points",
        type=int,
        default=64,
        help="количество размеров k от 100 до n (по умолчанию: 64)",
    )
    parser.add_argument(
        "--repeats",
        type=int,
        default=100,
        help="число обходов для усреднения каждого k (по умолчанию: 100)",
    )
    parser.add_argument("--seed", type=int, help="начальное значение генератора случайных чисел")
    parser.add_argument("--csv", type=Path, default=Path("random_access_results.csv"))
    parser.add_argument(
        "--plot",
        type=Path,
        default=Path("random_access_plot.svg"),
        help="основа имени трёх SVG-графиков (к ней добавляются _forward, _backward, _random)",
    )
    args = parser.parse_args()
    if args.n < 100:
        parser.error("--n должен быть не меньше 100")
    if args.points < 2:
        parser.error("--points должен быть не меньше 2")
    if args.repeats < 1:
        parser.error("--repeats должен быть положительным")
    return args


def main():
    args = parse_args()
    rng = random.Random(args.seed)
    data = array.array("d", (rng.uniform(0, 10) for _ in range(args.n)))
    if data.itemsize != 8:
        raise RuntimeError(f"Ожидался 8-байтный double, размер элемента: {data.itemsize}")

    print(
        f"Массив: {args.n:,} элементов, {data.itemsize} байт на элемент "
        f"({len(data) * data.itemsize:,} байт всего). "
        f"Повторов на каждый k: {args.repeats}."
    )
    sizes = measurement_sizes(args.n, args.points)
    results = benchmark(data, sizes, args.repeats, rng)

    write_csv(args.csv, results)
    plot_stem = args.plot.with_suffix("")
    plot_titles = {
        "forward": "Время прямого обхода массива",
        "backward": "Время обратного обхода массива",
        "random": "Время случайного обхода массива",
    }
    for name, title in plot_titles.items():
        plot_path = plot_stem.with_name(f"{plot_stem.name}_{name}.svg")
        write_svg(plot_path, results[name], title)
        print(f"График сохранён: {plot_path}")
    print(f"Данные сохранены: {args.csv}")


if __name__ == "__main__":
    main()
