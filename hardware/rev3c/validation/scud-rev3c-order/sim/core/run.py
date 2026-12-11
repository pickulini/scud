"""Compare original and reinforced P3V3 via KiCad's ngspice shared library."""
from pathlib import Path
import tempfile, ctypes, csv
import numpy as np
import matplotlib.pyplot as plt

folder=Path(__file__).resolve().parent
deck=(folder/'core-power.cir').read_text()
lib=ctypes.CDLL('/Applications/KiCad/KiCad.app/Contents/Frameworks/libngspice.0.dylib')
messages=[]
@ctypes.CFUNCTYPE(ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_void_p)
def log(msg, idx, arg):
    messages.append(msg.decode())
    return 0
lib.ngSpice_Init(log,None,None,None,None,None,None)
lib.ngSpice_Command.argtypes=[ctypes.c_char_p]
# 35 µm copper, 62.171 mm × 0.50 mm. Allow 3 mΩ each for
# two new vias and two existing via transitions used by the new branch.
branch = .000493 * 62.171 / .50 + 4 * .003
shared_old = .000493 * 2.35 / .25
shared_new = .000493 * 2.35 / .50
def reinforced(old):
    return shared_new + 1 / (1 / (old - shared_old) + 1 / branch)

cases = [
    (f"{state}_{cell}V_Rold{old}", 1, cell, esr,
     old if state == 'before' else reinforced(old), 1)
    for cell, esr in [(3.7, .15), (3.15, .22)]
    for old in [.10, .20, .25]
    for state in ['before', 'after']
]
rows=[]
traces={}
with tempfile.TemporaryDirectory() as temp:
    temp=Path(temp)
    for name,new,cell,esr,trace,sw in cases:
        netlist=(deck.replace('NEW=1',f'NEW={new}').replace('CELL=3.7',f'CELL={cell}')
                 .replace('RBAT=0.15',f'RBAT={esr}').replace('R33TRACE=0.20',f'R33TRACE={trace}')
                 .replace('SWON=1',f'SWON={sw}'))
        circuit, data = temp/'case.cir', temp/'trace.tsv'
        circuit.write_text(netlist)
        data.unlink(missing_ok=True)
        for command in (f'source {circuit}','run','set wr_singlescale',
                        f'wrdata {data} v(vin33) v(esp3v3) v(p3v3) v(p5v) v(en33) i(VSW_SENSE) i(VCHG_SENSE)',
                        'destroy all'):
            lib.ngSpice_Command(command.encode())
        a=np.loadtxt(data)
        assert a[-1,0] >= .08499, messages[-20:]
        traces[name]=a
        t=a[:,0]
        bat=a[(t>=.00802)&(t<.011)]
        usb=a[(t>=.03002)&(t<.033)]
        idle=a[(t>=.005)&(t<.0068)]
        rows.append((name,round(trace,6),*[round(float(x),6) for x in
                     (idle[:,2].mean(),bat[:,2].min(),usb[:,2].min(),
                      bat[:,1].min(),usb[:,1].min(),bat[:,4].min(),
                      a[:,2].max(),a[:,4].max(),usb[:,7].max(),bat[:,5].max())]))
with (folder/'power-results.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(('case','p3v3_path_ohm','esp_idle_V','esp_battery_pulse_min_V','esp_usb_pulse_min_V',
      'vin33_battery_pulse_min_V','vin33_usb_pulse_min_V','P5V_battery_pulse_min_V',
      'esp_max_V','P5V_max_V','usb_charge_peak_A','EN33_battery_pulse_max_V'));w.writerows(rows)
fig, axes = plt.subplots(2, 1, sharex=True, figsize=(9, 5), layout='constrained')
for axis, lo, hi, title in zip(axes, (6, 28), (13, 35),
                               ('Аккумулятор 3,7 В', 'USB-C подключён')):
    for state, label, style in [('before', 'Исходная дорожка', '--'),
                                 ('after', 'Усиленная дорожка', '-')]:
        q = traces[f'{state}_3.7V_Rold0.2']
        k = (q[:, 0] >= lo / 1000) & (q[:, 0] <= hi / 1000)
        axis.plot(q[k, 0] * 1000 - lo, q[k, 2], label=label, linestyle=style)
    axis.set(title=title, ylabel='На ESP32, В')
    axis.grid(alpha=.22)
    axis.legend(fontsize=8, loc='lower right')
axes[-1].set_xlabel('Время от начала окна, мс')
fig.savefig(folder/'core-pulse.png', dpi=150)
