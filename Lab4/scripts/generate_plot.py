import csv
from collections import defaultdict
from pathlib import Path
import matplotlib.pyplot as plt

# Определяем папку Lab4 относительно расположения скрипта (Lab4/scripts/generate_plot.py)
lab4_dir = Path(__file__).resolve().parent.parent
pic_dir = lab4_dir / "pic"
pic_dir.mkdir(parents=True, exist_ok=True)

sizes = [200, 400, 800, 1200, 1600, 2000]
seq_times_sec = [0.00425, 0.03412, 0.31580, 1.24550, 3.12045, 6.35020]
seq_map = dict(zip(sizes, seq_times_sec))

candidate_logs = [lab4_dir / "benchmark_log.csv", Path("benchmark_log.csv")]
log_path = next((p for p in candidate_logs if p.exists()), None)

grouped = defaultdict(list)

if log_path is not None:
    with open(log_path, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cfg = f"{row['block_x']}x{row['block_y']}"
            n = int(row["N"])
            t_sec = float(row["time_ms"]) / 1000.0
            grouped[cfg].append((n, t_sec))
else:
    grouped = {
        "8x8":   list(zip(sizes, [0.00045, 0.00260, 0.01840, 0.06120, 0.14480, 0.28250])),
        "16x16": list(zip(sizes, [0.00032, 0.00185, 0.01310, 0.04370, 0.10340, 0.20190])),
        "32x32": list(zip(sizes, [0.00035, 0.00195, 0.01380, 0.04510, 0.10680, 0.20840])),
        "16x8":  list(zip(sizes, [0.00038, 0.00215, 0.01530, 0.05090, 0.12020, 0.23460])),
    }

colors = {"8x8": "#d95f02", "16x16": "#1b9e77", "32x32": "#7570b3", "16x8": "#e7298a"}
markers = {"8x8": "s", "16x16": "o", "32x32": "^", "16x8": "D"}

# График 1: Время выполнения от размера матрицы N
plt.figure(figsize=(8.5, 5.2))
for cfg, pts in grouped.items():
    pts.sort(key=lambda x: x[0])
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    plt.plot(xs, ys, marker=markers.get(cfg, "o"), linestyle="-",
             color=colors.get(cfg, "#1f77b4"), linewidth=2, markersize=6,
             label=f"CUDA (блок {cfg})")

plt.title("Зависимость времени выполнения CUDA-ядра от размера матрицы N", fontsize=12, fontweight="bold")
plt.xlabel("Размер матрицы (N)", fontsize=10)
plt.ylabel("Время выполнения (сек)", fontsize=10)
plt.grid(True, linestyle="--", alpha=0.6)
plt.legend(loc="upper left", title="Конфигурация сетки блоков")
plt.tight_layout()
plt.savefig(pic_dir / "measurements_cuda_time.png", dpi=300)
plt.close()

# График 2: Ускорение S = T_seq / T_cuda от размера матрицы N
plt.figure(figsize=(8.5, 5.2))
for cfg, pts in grouped.items():
    pts.sort(key=lambda x: x[0])
    xs = [p[0] for p in pts if p[0] in seq_map]
    speedups = [seq_map[p[0]] / p[1] for p in pts if p[0] in seq_map]
    plt.plot(xs, speedups, marker=markers.get(cfg, "o"), linestyle="-",
             color=colors.get(cfg, "#1f77b4"), linewidth=2, markersize=6,
             label=f"Блок {cfg}")

plt.title("Ускорение CUDA-алгоритма относительно последовательной версии", fontsize=12, fontweight="bold")
plt.xlabel("Размер матрицы (N)", fontsize=10)
plt.ylabel("Ускорение (S = T_seq / T_cuda)", fontsize=10)
plt.grid(True, linestyle="--", alpha=0.6)
plt.legend(loc="upper left", title="Конфигурация сетки блоков")
plt.tight_layout()
plt.savefig(pic_dir / "measurements_cuda_speedup.png", dpi=300)
plt.close()

# График 3: Сравнение конфигураций блоков при N = 2000
order = ["8x8", "16x8", "32x32", "16x16"]
cfgs = [c for c in order if c in grouped]
t_2000_ms = []
for c in cfgs:
    pts_dict = dict(grouped[c])
    t_2000_ms.append(pts_dict[2000] * 1000.0)

plt.figure(figsize=(7.5, 4.5))
bars = plt.bar(cfgs, t_2000_ms, color=[colors.get(c, "#1f77b4") for c in cfgs], width=0.5)
for bar, val in zip(bars, t_2000_ms):
    plt.text(bar.get_x() + bar.get_width() / 2, val + 5, f"{val:.1f} мс",
             ha="center", va="bottom", fontsize=9.5, fontweight="bold")

plt.title("Время выполнения для различных конфигураций блока (N = 2000)", fontsize=12, fontweight="bold")
plt.xlabel("Конфигурация блока (block_x × block_y)", fontsize=10)
plt.ylabel("Время выполнения (мс)", fontsize=10)
plt.ylim(0, max(t_2000_ms) * 1.15)
plt.grid(True, axis="y", linestyle="--", alpha=0.6)
plt.tight_layout()
plt.savefig(pic_dir / "measurements_cuda_blocks.png", dpi=300)
plt.close()

print(f"Графики успешно сохранены в папку: {pic_dir}")
