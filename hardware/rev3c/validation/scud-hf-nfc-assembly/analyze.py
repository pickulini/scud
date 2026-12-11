import csv
import numpy as np
from pathlib import Path
import matplotlib.pyplot as plt

cases=list(csv.DictReader(Path('equivalent.csv').open()))
ac=np.loadtxt('ac.tsv',skiprows=1)
tran=np.loadtxt('tran.tsv',skiprows=1)
f=ac[:,0]/1e6
assert f[0]==8 and f[-1]==26 and tran[-1,0]>=3.999e-6
carrier=int(np.argmin(abs(f-13.56)))
fig,ax=plt.subplots(figsize=(8,4.7),layout='constrained')
with open('summary.csv','w',newline='') as dst:
    writer=csv.writer(dst)
    writer.writerow([*cases[0], 'nearest_X_zero_MHz','shift_from_carrier_kHz','Z_real_at_carrier_ohm','Z_imag_at_carrier_ohm','RFI_Vpp'])
    for i,case in enumerate(cases):
        r,x=ac[:,2*i+1:2*i+3].T
        ix=np.flatnonzero(x[:-1]*x[1:]<0)
        zeros=f[ix]-x[ix]*(f[ix+1]-f[ix])/(x[ix+1]-x[ix])
        nearest=min(zeros,key=lambda a:abs(a-13.56),default=float('nan'))
        vpp=np.ptp(tran[:,2*i+1])
        writer.writerow([*case.values(),f'{nearest:.5f}',f'{(nearest-13.56)*1000:.1f}',
                         f'{r[carrier]:.3f}',f'{x[carrier]:.3f}',f'{vpp:.3f}'])
        if case['case'] in {'bare','metal_no_ferrite','shielded_low_L','shielded_mid_L','shielded_high_L'}:
            labels={'bare':'HF отдельно','metal_no_ferrite':'Металл без феррита',
                    'shielded_low_L':'Феррит: +5% L','shielded_mid_L':'Феррит: +15% L',
                    'shielded_high_L':'Феррит: +25% L'}
            ax.plot(f,x,label=labels[case['case']])
ax.axvline(13.56,color='black',linestyle='--',linewidth=.9)
ax.axhline(0,color='gray',linewidth=.8)
ax.set(xlim=(12.7,15.2),ylim=(-55,55),xlabel='Частота, МГц',
       ylabel='Реактивная часть входного импеданса, Ом')
ax.grid(alpha=.22)
ax.legend()
fig.savefig('reactance.png',dpi=150)
