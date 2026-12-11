"""Summarize charger lockout and plot the coupled transient."""
import numpy as np
import matplotlib.pyplot as plt

data = np.loadtxt("coupled.tsv", skiprows=1)
time = data[:, 0]
window = time > 0.1
fig, axes = plt.subplots(2, 2, sharex=True, figsize=(11, 6), layout="constrained")
for index, case in enumerate(("Плавный рост, SW5 выкл.", "Плавный рост, SW5 вкл.",
                              "Резкий переход, SW5 выкл.", "Резкий переход, SW5 вкл.")):
    bus, battery, temp, charge, enabled, cell_current, hot = data[:, 1+7*index:8+7*index].T
    falling = np.flatnonzero(window[1:] & (enabled[:-1] > .5) & (enabled[1:] <= .5))+1
    rising = np.flatnonzero(window[1:] & (enabled[:-1] <= .5) & (enabled[1:] > .5))+1
    print(case, "disable/enable:", len(falling), len(rising),
          "first times:", time[falling[:3]], time[rising[:3]],
          "final T, VBUS, Icharge:", temp[-1], bus[-1], charge[-1],
          "min Icell:", cell_current[window].min(),
          "min headroom:", (bus-battery)[window].min())
    axis = axes.flat[index]
    axis.plot(time, 1000*charge, label="TP4056")
    axis.plot(time, 1000*cell_current, label="Аккумулятор", alpha=.75)
    axis.set(title=case, xlabel="Время, с", ylabel="Ток, мА")
    axis.grid(alpha=.22)
    axis.legend(loc="lower right")
fig.savefig("results.png", dpi=150)

fig, axes = plt.subplots(2, 1, sharex=True, figsize=(9, 5), layout="constrained")
zoom = (time >= 25.487) & (time <= 25.525)
for index, label in ((2, "SW5 выкл."), (3, "SW5 вкл.")):
    bus, battery, _, _, enabled, _, _ = data[:, 1+7*index:8+7*index].T
    milliseconds = 1000*(time[zoom]-25.487)
    axes[0].plot(milliseconds, 1000*(bus-battery)[zoom], label=label)
    axes[1].step(milliseconds, enabled[zoom] > .5, where="post", label=label)
for threshold in (30, 100):
    axes[0].axhline(threshold, color="gray", linestyle="--", linewidth=1)
axes[0].set(ylabel="VBUS − VBAT, мВ", title="Повторный запуск после перехода F1")
axes[1].set(xlabel="Время от начала фрагмента, мс", ylabel="TP4056",
            yticks=[0, 1], yticklabels=["Выкл.", "Вкл."])
for axis in axes:
    axis.grid(alpha=.22)
    axis.legend(loc="upper right")
fig.savefig("restart.png", dpi=150)
