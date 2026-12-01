import csv
from collections import defaultdict
from pathlib import Path
import matplotlib.pyplot as plt

lab5_dir = Path(__file__).resolve().parent.parent
pic_dir = lab5_dir / "pic"
pic_dir.mkdir(parents=True, exist_ok=True)

log_path = lab5_dir / "benchmark_log.csv"
by_view = defaultdict(list)

if log_path.exists():
    with open(log_path, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            v = int(row["view"])
            by_view[v].append((
                int(row["threads"]),
                float(row["thread_sec"]),
                float(row["speedup"]),
            ))

# График 1: Время выполнения от числа потоков
plt.figure(figsize=(8.0, 5.0))
for v, pts in sorted(by_view.items()):
    pts.sort(key=lambda x: x[0])
    plt.plot([p[0] for p in pts], [p[1] for p in pts], marker="o", linewidth=2, label=f"Ракурс --view {v}")

plt.title("Время генерации фрактала Мандельброта от числа потоков", fontsize=12, fontweight="bold")
plt.xlabel("Число потоков (std::thread)")
plt.ylabel("Время выполнения (сек)")
plt.grid(True, linestyle="--", alpha=0.6)
plt.legend()
plt.tight_layout()
plt.savefig(pic_dir / "measurements_mandelbrot_time.png", dpi=300)
plt.close()

# График 2: Ускорение от числа потоков
plt.figure(figsize=(8.0, 5.0))
for v, pts in sorted(by_view.items()):
    pts.sort(key=lambda x: x[0])
    plt.plot([p[0] for p in pts], [p[2] for p in pts], marker="s", linewidth=2, label=f"Ракурс --view {v}")

plt.title("Ускорение параллельной версии (std::thread) относительно последовательной", fontsize=12, fontweight="bold")
plt.xlabel("Число потоков (std::thread)")
plt.ylabel("Ускорение (S = T_seq / T_thread)")
plt.grid(True, linestyle="--", alpha=0.6)
plt.legend()
plt.tight_layout()
plt.savefig(pic_dir / "measurements_mandelbrot_speedup.png", dpi=300)
plt.close()

print(f"Графики сохранены в {pic_dir}")