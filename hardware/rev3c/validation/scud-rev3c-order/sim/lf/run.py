"""Simulate load and open-circuit controls in ngspice."""
import csv
import ctypes
from pathlib import Path
import tempfile
from itertools import product

import numpy as np
import matplotlib.pyplot as plt

folder = Path(__file__).resolve().parent
lib = ctypes.CDLL('/Applications/KiCad/KiCad.app/Contents/Frameworks/libngspice.0.dylib')
messages = []
@ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_void_p)
def log(message, _ident, _data):
    messages.append(message.decode())
    return 0
lib.ngSpice_Init(log, None, None, None, None, None, None)
lib.ngSpice_Command.argtypes = [ctypes.c_char_p]
deck = (folder/'lf-rev3c.cir').read_text()
cases = [('nominal', 0, 1, .5, 4.2, 20, 17)]
cases += [(f'corner_{sign:+}_{hys:g}_{seed}',sign*.0001,sign,sign*8,hys,50,seed)
          for sign,hys,seed in product((-1,1),(1.2,14),(29,107))]
rows = []
plots = {}
with tempfile.TemporaryDirectory() as scratch:
    work = Path(scratch)
    for name, eps, sign, offset, hys, noise, seed in cases:
        for loaded in (True, False):
            src = (deck.replace('RTEST=4.7k', f'RTEST={4700 if loaded else 1e12}')
                   .replace('EPS=0 OSGN=1', f'EPS={eps} OSGN={sign}')
                   .replace('CVOS=0.5m HYS=4.2m',f'CVOS={offset}m HYS={hys}m')
                   .replace('NENV=20u',f'NENV={noise}u'))
            cir, data = work/'case.cir', work/'case.tsv'
            cir.write_text(src)
            data.unlink(missing_ok=True)
            messages.clear()
            for command in (f'setseed {seed}',f'source {cir}','run','set wr_singlescale',
                            f'wrdata {data} v(load_ctrl) v(cmp_out) v(lf_compin) v(lf_sense) v(amp_out)',
                            'destroy all'):
                lib.ngSpice_Command(command.encode())
            if not data.exists():
                raise RuntimeError('\n'.join(messages[-25:]))
            trace = np.loadtxt(data)
            assert trace[-1,0] >= .0103999, '\n'.join(messages[-30:])
            trace = trace[(trace[:,0] >= .00895)]
            t, load, cmp_out, gpio, adc, amp = trace.T
            high = gpio > 1.65
            starts = np.flatnonzero(~high[:-1] & high[1:])+1
            stops = np.flatnonzero(high[:-1] & ~high[1:])+1
            wanted = np.array([.009,.0095,.010])
            delay = 1e6*(t[starts]-wanted) if len(starts)==3 else np.array([])
            passed = (len(starts)==len(stops)==3 and np.all((delay>=0)&(delay<160))) if loaded else len(starts)==len(stops)==0
            rows.append([name, loaded, len(starts), len(stops), gpio.min(), gpio.max(),
                         cmp_out.max(), adc.min(), adc.max(),
                         ' '.join(f'{d:.1f}' for d in delay), passed])
            if name=='nominal':
                plots[loaded] = trace
            print(name, loaded, len(starts), len(stops), passed, flush=True)

with (folder/'summary.csv').open('w',newline='') as stream:
    writer=csv.writer(stream)
    writer.writerow(('case','load_4k7','rising','falling','gpio_min_V','gpio_max_V',
                     'cmp_max_V','adc_min_V','adc_max_V','detection_delay_us','pass'))
    writer.writerows(rows)

figure, axes = plt.subplots(3, 1, figsize=(9, 6), sharex=True, layout='constrained')
t, load, cmp_out, gpio, adc, amp = plots[True].T
axes[0].plot(t*1000, load, color='tab:gray')
axes[0].set_ylabel('Ключ 4,7 кОм')
axes[1].plot(t*1000, amp)
axes[1].set_ylabel('После ×80, В')
axes[2].plot(t*1000, gpio, label='Нагрузка 4,7 кОм')
axes[2].plot(plots[False][:,0]*1000, plots[False][:,3], linestyle='--',label='Без нагрузки')
axes[2].set(xlabel='Время, мс',ylabel='LF_COMPIN, В')
axes[2].legend()
for ax in axes:
    ax.grid(alpha=.22)
figure.savefig(folder/'lf-comparator.png', dpi=150)
assert all(row[-1] for row in rows), 'One or more circuit cases failed'
