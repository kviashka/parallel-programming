import os
import subprocess
from pathlib import Path
import numpy as np

lab3_dir = Path(__file__).resolve().parent.parent
os.chdir(lab3_dir)

os.makedirs("data", exist_ok=True)
os.makedirs("result", exist_ok=True)
os.makedirs("build", exist_ok=True)

subprocess.run(["cmake", "-S", ".", "-B", "build", "-DCMAKE_BUILD_TYPE=Release"], check=True)
subprocess.run(["cmake", "--build", "build", "--config", "Release"], check=True)

exe_path = Path("build/matrix_mult_mpi")
if os.name == "nt":
    exe_path = Path("build/Release/matrix_mult_mpi.exe")

log_path = Path("benchmark_log.csv")
log_path.write_text("N,processes,time_sec,time_ms,speedup,efficiency_pct,max_diff,is_valid\n", encoding="utf-8")

sizes = [200, 400, 800, 1200, 1600, 2000]
procs_list = [1, 2, 4, 8, 16]
t1_by_n = {}

for np_cnt in procs_list:
    for n in sizes:
        subprocess.run(["mpirun", "--oversubscribe", "-np", str(np_cnt), str(exe_path), str(n)], check=True)

        mat_a = np.loadtxt("data/matrix_A.txt", skiprows=1)
        mat_b = np.loadtxt("data/matrix_B.txt", skiprows=1)
        mat_c = np.loadtxt("result/matrix_C.txt", skiprows=1)

        expected_c = np.dot(mat_a, mat_b)
        max_diff = float(np.max(np.abs(mat_c - expected_c)))
        is_valid = bool(max_diff < 1e-5)

        lines = log_path.read_text(encoding="utf-8").strip().splitlines()
        _, _, t_sec_str, t_ms_str = lines[-1].split(",")
        t_sec = float(t_sec_str)
        t_ms = float(t_ms_str)

        if np_cnt == 1:
            t1_by_n[n] = t_sec

        speedup = t1_by_n[n] / t_sec
        eff = (speedup / np_cnt) * 100.0
        lines[-1] = f"{n},{np_cnt},{t_sec:.6f},{t_ms:.3f},{speedup:.2f},{eff:.1f},{max_diff:.2e},{is_valid}"
        log_path.write_text("\n".join(lines) + "\n", encoding="utf-8")