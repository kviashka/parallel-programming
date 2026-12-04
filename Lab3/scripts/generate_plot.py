import csv
from collections import defaultdict
from pathlib import Path
import matplotlib.pyplot as plt

lab3_dir = Path(__file__).resolve().parent.parent
pic_dir = lab3_dir / "pic"
pic_dir.mkdir(parents=True, exist_ok=True)

log_path = lab3_dir / "benchmark_log.csv"
by_np = defaultdict(list)

with open(log_path, "r", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        np_cnt = int(row["processes"])
        by_np[np_cnt].append((
            int(row["N"]),
            float(row["time_sec"]),
            float(row["speedup"]),
        ))

# График 1: Время выполнения от размера матрицы N для разного числа процессов MPI
plt.figure(figsize=(8.5, 5.2))
for np_cnt, pts in sorted(by_np.items()):
    pts.sort(key=lambda x: x[0])
    plt.plot([p[0] for p in pts], [p[1] for p in pts], marker="o", linewidth=2,
             label=f"MPI ({np_cnt} проц.)")

plt.title("Зависимость времени выполнения MPI-алгоритма от размера матрицы N", fontsize=12, fontweight="bold")
plt.xlabel("Размер матрицы (N)")
plt.ylabel("Время выполнения (сек)")
plt.grid(True, linestyle="--", alpha=0.6)
plt.legend(title="Число процессов MPI")
plt.tight_layout()
plt.savefig(pic_dir / "measurements_mpi_time.png", dpi=300)
plt.close()

# График 2: Ускорение от числа процессов MPI для разных размеров N
by_n = defaultdict(list)
with open(log_path, "r", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        n = int(row["N"])
        by_n[n].append((int(row["processes"]), float(row["speedup"])))

plt.figure(figsize=(8.5, 5.2))
for n in [400, 800, 1200, 1600, 2000]:
    pts = sorted(by_n[n], key=lambda x: x[0])
    plt.plot([p[0] for p in pts], [p[1] for p in pts], marker="s", linewidth=2, label=f"N = {n}")

plt.title("Ускорение MPI-алгоритма от числа процессов (СК «Сергей Королёв»)", fontsize=12, fontweight="bold")
plt.xlabel("Число процессов MPI")
plt.ylabel("Ускорение (S = T_1 / T_P)")
plt.xticks([1, 2, 4, 8, 16])
plt.grid(True, linestyle="--", alpha=0.6)
plt.legend(title="Размер матрицы")
plt.tight_layout()
plt.savefig(pic_dir / "measurements_mpi_speedup.png", dpi=300)
plt.close()