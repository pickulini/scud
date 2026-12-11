"""Summarize ngspice sweeps and plot the NFC receive inputs."""
from itertools import product
from pathlib import Path
import csv

import matplotlib.pyplot as plt
import numpy as np

def load(stem):
    path = Path(stem + ".tsv")
    return np.loadtxt(path if path.exists() else Path(str(path) + ".gz"), skiprows=1)

ac = load("ac")
tran = load("tran")
frequency = ac[:, 0]
assert frequency[0] == 8e6 and frequency[-1] == 24e6
assert np.isclose(tran[-1, 0], 4e-6, rtol=0, atol=1e-10)
at_carrier = np.argmin(np.abs(frequency - 13.56e6))
assert frequency[at_carrier] == 13.56e6

cases = [("candidate", .94, 1.6, 8), ("existing_topology", .94, 1.6, 8)]
cases.extend((f"corner_{i}", *values) for i, values in
             enumerate(product((.80, .94, 1.08), (1, 1.6, 2.4), (4, 8, 12)), 1))

with open("summary.csv", "w", newline="") as output:
    writer = csv.writer(output)
    writer.writerow(("case", "L_uH", "Rs_ohm", "Cpar_pF", "Re_Z_at_13.56MHz_ohm",
                     "Im_Z_at_13.56MHz_ohm", "closest_zero_X_MHz", "RFI1_Vpp",
                     "RFI2_Vpp", "RFI_min_V", "RFI_max_V", "antenna_diff_Vpp"))
    for index, case in enumerate(cases):
        resistive, reactive, _, _ = ac[:, 1+4*index:5+4*index].T
        crossings = np.flatnonzero(reactive[1:] * reactive[:-1] < 0)
        nearest = min(crossings, key=lambda i: abs(frequency[i]-13.56e6))
        zero = frequency[nearest] - reactive[nearest] * (
            frequency[nearest+1] - frequency[nearest]
        ) / (reactive[nearest+1] - reactive[nearest])
        rfi1, rfi2, ant_diff = tran[:, 1+3*index:4+3*index].T
        writer.writerow((*case, *(round(x, 6) for x in
            (resistive[at_carrier], reactive[at_carrier], zero/1e6,
             np.ptp(rfi1), np.ptp(rfi2), min(rfi1.min(), rfi2.min()),
             max(rfi1.max(), rfi2.max()), np.ptp(ant_diff)))))

figure, axes = plt.subplots(1, 2, figsize=(11, 4), layout="constrained")
for index, case in enumerate(cases[2:], 2):
    axes[0].plot(frequency / 1e6, ac[:, 4+4*index], color="tab:blue", alpha=.08)
axes[0].plot(frequency / 1e6, ac[:, 4], color="tab:blue", label="Предложенная схема")
axes[0].plot(frequency / 1e6, ac[:, 8], color="tab:orange", linestyle="--",
             label="Топология платы, пробные номиналы")
axes[0].axhline(3, color="gray", linestyle=":", label="3 В пик–пик")
axes[0].axvline(13.56, color="gray", linestyle="--", linewidth=1)
axes[0].set(xlim=(11.5, 16), xlabel="Частота, МГц", ylabel="RFI1, В пик–пик",
            title="Амплитудный отклик")
sample = tran[:, 0] >= 3.65e-6
axes[1].plot(tran[sample, 0]*1e6, tran[sample, 1], label="RFI1")
axes[1].plot(tran[sample, 0]*1e6, tran[sample, 2], label="RFI2")
axes[1].set(xlabel="Время, мкс", ylabel="Напряжение, В",
            title="Предложенная схема · 13,56 МГц")
for axis in axes:
    axis.grid(alpha=.22)
    axis.legend(fontsize=8)
figure.savefig("nfc-matching.png", dpi=150)
