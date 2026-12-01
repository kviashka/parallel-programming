import os
import subprocess
from pathlib import Path
import numpy as np

lab5_dir = Path(__file__).resolve().parent.parent
os.chdir(lab5_dir)

subprocess.run(["make"], check=True)

log_path = Path("benchmark_log.csv")
with open(log_path, "w", encoding="utf-8") as f:
    f.write("view,threads,serial_sec,thread_sec,speedup,mismatch_pixels\n")

def read_ppm_pixels(path: Path) -> np.ndarray:
    tokens = path.read_text(encoding="utf-8").split()
    # tokens[0] = "P3", tokens[1] = width, tokens[2] = height, tokens[3] = maxval
    vals = np.array(list(map(int, tokens[4:])), dtype=np.int32)
    return vals.reshape((-1, 3))

for view in [1, 2]:
    for threads in [1, 2, 4, 8]:
        subprocess.run(["./mandelbrot", "--view", str(view), "--threads", str(threads)], check=True)

        px_serial = read_ppm_pixels(Path("mandelbrot-serial.ppm"))
        px_thread = read_ppm_pixels(Path("mandelbrot-thread.ppm"))
        mismatches = int(np.sum(np.any(px_serial != px_thread, axis=1)))

        lines = log_path.read_text(encoding="utf-8").strip().splitlines()
        _, _, s_sec, t_sec = lines[-1].split(",")
        speedup = float(s_sec) / float(t_sec)
        lines[-1] = f"{view},{threads},{float(s_sec):.6f},{float(t_sec):.6f},{speedup:.2f},{mismatches}"
        log_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

        print(f"view={view} | threads={threads} | serial={float(s_sec):.4f}s | "
              f"thread={float(t_sec):.4f}s | speedup={speedup:.2f}x | mismatches={mismatches}")