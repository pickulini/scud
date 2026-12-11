"""Check termination, UVLO and fuse current in the full-charge runs."""
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

output_data = Path("results.tsv")
data = np.loadtxt(output_data if output_data.exists() else "results.tsv.gz", skiprows=1)
assert data[-1, 0] == 28800
active = data[data[:, 0] >= 0.1]
time = active[:, 0]
cases = [
    ("5 В, SW5 выкл.", True),
    ("5 В, SW5 вкл.", False),
    ("4,75 В, SW5 выкл.", True),
    ("4,75 В, SW5 вкл.", False),
    ("5 В, SW5 выкл., старт 2,8 В", True),
]
figure, axes = plt.subplots(2, 1, sharex=True, figsize=(9, 6), layout="constrained")
with open("summary.csv", "w", newline="") as output:
    report = csv.writer(output)
    report.writerow(("case", "end_of_charge_h", "final_VBAT_V", "final_TP4056_mA",
                     "final_cell_mA", "min_VBUS_V", "max_F1_mA", "min_hold_margin_mA",
                     "uvlo_restarts", "max_modeled_junction_C"))
    for index, (case, expected_standby) in enumerate(cases):
        first_column = 1 + 10 * index
        bus, bat, charge, en, cell, fuse, margin, standby, ocv, junction = (
            active[:, first_column:first_column + 10].T
        )
        events = np.flatnonzero(standby > 0.5)
        restarts = np.count_nonzero((en[:-1] < 0.5) & (en[1:] >= 0.5))
        assert bool(events.size) == expected_standby
        assert np.all(en > 0.5) and margin.min() > 0
        assert bool(standby[-1] > 0.5) == expected_standby
        finish = f"{time[events[0]] / 3600:.4f}" if len(events) else ""
        metrics = (bat[-1], 1000 * charge[-1], 1000 * cell[-1], bus.min(),
                   1000 * fuse.max(), 1000 * margin.min(), restarts, junction.max())
        report.writerow((case, finish, *(f"{value:.4f}" for value in metrics)))
        style = "--" if index in (2, 3) else "-"
        axes[0].plot(time / 3600, bat, linestyle=style, label=case)
        axes[1].plot(time / 3600, 1000 * charge, linestyle=style)
axes[1].axhline(58, color="gray", linestyle=":", label="Порог завершения 58 мА")
axes[0].set(ylabel="VBAT, В", title="SCUD Core rev3c · полный заряд с новым F1")
axes[1].set(xlabel="Время, ч", ylabel="Ток TP4056, мА")
for axis in axes:
    axis.grid(alpha=0.25)
    axis.legend()
figure.savefig("full-charge.png", dpi=150)
