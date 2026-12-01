import math
import os
import subprocess
import numpy as np

sizes = [200, 400, 800, 1200, 1600, 2000]
block_configs = [
    (8, 8),
    (16, 16),
    (32, 32),
    (16, 8),
]

os.makedirs("data", exist_ok=True)
os.makedirs("result", exist_ok=True)
os.makedirs("build", exist_ok=True)

print("Сборка CUDA-проекта через CMake...")
subprocess.run(["cmake", "-S", ".", "-B", "build", "-DCMAKE_BUILD_TYPE=Release"], check=True)
subprocess.run(["cmake", "--build", "build", "--config", "Release"], check=True)

log_file = "benchmark_log.csv"
if os.path.exists(log_file):
    os.remove(log_file)

with open(log_file, "w") as f:
    f.write("N,block_x,block_y,grid_x,grid_y,time_ms,max_diff,is_valid\n")

exe_path = os.path.join("build", "matrix_mult_cuda")
if os.name == "nt":
    exe_path = os.path.join("build", "Release", "matrix_mult_cuda.exe")

results = []

for bx, by in block_configs:
    for n in sizes:
        print(f"Запуск: N={n}, block=({bx}x{by})...")
        subprocess.run([exe_path, str(n), str(bx), str(by)], check=True)

        with open("data/matrix_A.txt", "r") as f:
            lines = f.readlines()
            mat_a = np.array([[float(x) for x in line.split()] for line in lines[1:]])

        with open("data/matrix_B.txt", "r") as f:
            lines = f.readlines()
            mat_b = np.array([[float(x) for x in line.split()] for line in lines[1:]])

        with open("result/matrix_C.txt", "r") as f:
            lines = f.readlines()
            mat_c = np.array([[float(x) for x in line.split()] for line in lines[1:]])

        expected_c = np.dot(mat_a, mat_b)
        max_diff = float(np.max(np.abs(mat_c - expected_c)))
        # Для double при N=2000 накопленная погрешность может достигать ~1e-9..1e-8
        is_valid = bool(max_diff < 1e-6)

        gx = math.ceil(n / bx)
        gy = math.ceil(n / by)

        with open(log_file, "r") as f:
            last_line = f.readlines()[-1].strip().split(",")
            time_ms = float(last_line[5])

        # Перезаписываем строку с результатами верификации
        with open(log_file, "r") as f:
            all_lines = f.readlines()
        all_lines[-1] = f"{n},{bx},{by},{gx},{gy},{time_ms},{max_diff:.3e},{is_valid}\n"
        with open(log_file, "w") as f:
            f.writelines(all_lines)

        print(f"  -> Верификация: {'УСПЕШНО' if is_valid else 'ОШИБКА'} "
              f"(max_diff={max_diff:.3e}, время={time_ms:.3f} мс)")
        results.append((n, bx, by, time_ms, max_diff, is_valid))

print("\nИтоговые результаты:")
for r in results:
    print(r)