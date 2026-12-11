"""Run seven Core power cases via KiCad's ngspice shared library."""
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
cases=[('old_3.7V',0,3.7,.15,.20,1),('new_3.7V',1,3.7,.15,.20,1),
       ('old_3.15V',0,3.15,.22,.20,1),('new_3.15V',1,3.15,.22,.20,1),
       ('new_3.15V_P3V3_0.25ohm',1,3.15,.22,.25,1),('new_3.0V_high_ESR',1,3.0,.30,.25,1),
       ('new_SW5_off',1,3.7,.15,.20,0)]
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
        rows.append((name,*[round(float(x),6) for x in
                     (idle[:,2].mean(),bat[:,2].min(),usb[:,2].min(),
                      bat[:,1].min(),usb[:,1].min(),bat[:,4].min(),
                      a[:,2].max(),a[:,4].max(),usb[:,7].max(),bat[:,5].max())]))
with (folder/'power-results.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(('case','esp_idle_V','esp_battery_pulse_min_V','esp_usb_pulse_min_V',
      'vin33_battery_pulse_min_V','vin33_usb_pulse_min_V','P5V_battery_pulse_min_V',
      'esp_max_V','P5V_max_V','usb_charge_peak_A','EN33_battery_pulse_max_V'));w.writerows(rows)
fig, axes=plt.subplots(2,1,sharex=True,figsize=(9,5),layout='constrained')
for name in ('old_3.7V','new_3.7V','old_3.15V','new_3.15V'):
    q=traces[name]; k=(q[:,0]>=.004)&(q[:,0]<=.014)
    style='--' if name.startswith('old') else '-'
    label=name.replace('old','до').replace('new','после')
    for axis,col in zip(axes,(1,2)):
        axis.plot(q[k,0]*1000,q[k,col],label=label,linestyle=style)
axes[0].set_ylabel('VIN TPS63020, В')
axes[1].set(xlabel='Время, мс',ylabel='Питание ESP32, В')
for axis in axes:
    axis.grid(alpha=.22);axis.legend(fontsize=8)
fig.savefig(folder/'core-pulse.png',dpi=150)
assert rows[-1][7]<.01 and rows[-1][8]<.01 and rows[-1][9]>.3
