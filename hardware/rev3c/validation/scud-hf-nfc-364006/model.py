"""Magnetoquasistatic sensitivity model for the SCUD rev3c mechanical stack."""
from pathlib import Path
import math
import csv
import numpy as np

def rectangle(x0, y0, x1, y1, z, step=.30):
    vertices = np.array([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)]) * .001
    mids, vectors = [], []
    for a,b in zip(vertices, np.roll(vertices,-1,axis=0)):
        n=math.ceil(np.linalg.norm(b-a)/(.001*step))
        mids.extend(a+((np.arange(n)+.5)/n)[:,None]*(b-a))
        vectors.extend([(b-a)/n]*n)
    return np.array(mids),np.array(vectors)

def mutual(a,b):
    p,dp=a
    q,dq=b
    return 1e-7*np.sum((dp@dq.T)/np.linalg.norm(p[:,None]-q,axis=2))

# Mechanical x/y origin is Core. HF outer turn spans 4..40, 5..37 mm.
# z is relative to F.Cu of HF. Each metal surface is approximated by a single
# eddy-current loop; loop R and effective conductor radius are model assumptions.
antenna=[rectangle(4+1.5*i,5+1.5*i,40-1.5*i,37-1.5*i,0) for i in range(4)]
objects=[
    ('battery', (1.4,3.6,26.8,44,3.08), 1.0, .05),
    ('core', (1,1,43,69,11.98), 1.0, .04),
    ('lf_pcb', (27.5,9.5,43.5,28.5,5.58), .7, .05),
    ('lf_coil_short_proxy', (8,8.4,36,36.4,1.25), 1.0, .05),
]
for i,(x,y) in enumerate([(5.18,43.78),(38.78,43.78),(24.4,46.6),(41.2,2.8),(16.6,65.6)]):
    objects.append((f'fastener_{i+1}',(x-1.4,y-1.4,x+1.4,y+1.4,1.5 if i<2 else 4), .3,.04))
w=2*math.pi*13.56e6
deltas={}
with open('metal-proxies.csv','w',newline='') as f:
    writer=csv.writer(f)
    writer.writerow(['object','x0_mm','y0_mm','x1_mm','y1_mm','z_mm','M_nH','proxy_L_nH','delta_L_nH','delta_R_ohm'])
    for name,box,radius,r in objects:
        loop=rectangle(*box)
        m=sum(mutual(t,loop) for t in antenna)
        # Diagonal regularization represents a finite-width current path.
        p,dp=loop
        distances=np.sqrt(np.sum((p[:,None]-p)**2,axis=2)+(radius*.001)**2)
        inductance=1e-7*np.sum((dp@dp.T)/distances)
        dz=(w*m)**2/complex(r,w*inductance)
        deltas[name]=complex(dz.real,dz.imag/w)
        writer.writerow([name,*box,m*1e9,inductance*1e9,dz.imag/w*1e9,dz.real])

metal=sum(v for name,v in deltas.items() if name!='lf_coil_short_proxy')
coil=deltas['lf_coil_short_proxy']
# 364006: 0.30 mm magnetic layer, 0.05 mm adhesive toward LF coil,
# 0.03 mm PET toward battery. Image plane is at the ferrite front surface.
mu=120-2j
thickness=.00030
interface=(mu-1)/(mu+1)
image=[(points + [0,0,.00510], vectors) for points,vectors in antenna]
image_m=sum(mutual(turn,reflected) for turn in antenna for reflected in image)
# Independent-loop metal model. Apply the slab transmission to the battery
# and Core, which sit behind its footprint. Keep LF PCB and fastener
# corrections at their unshielded values as a geometric simplification.
behind=deltas['battery']+deltas['core']
other=metal-behind
configs=[('bare',0j,0,8),('metal_no_ferrite',metal,0,8)]
for k in (30,60,120,180):
    e=math.exp(-2*k*thickness)
    reflection=interface*(1-e)/(1-interface**2*e)
    transmission=(1-interface**2)/(1-interface**2*e)
    for coverage in (.5,1.0):
        # Coverage factor interpolates between no sheet and a plane slab.
        # It is a sensitivity parameter for finite-size edge fields.
        correction=other+behind*((1-coverage)+coverage*abs(transmission)**2)
        lift=coverage*reflection*image_m
        delta=correction+complex(-w*lift.imag,lift.real)
        configs.append((f'WE364006_k{k}_coverage{coverage:g}'.replace('.','p'),delta,0,8))
src=Path('../scud-hf-antenna-check/nfc-rev3c.cir').read_text()
header=src.split('\nXnominal ',1)[0].replace('SCUD HF rev3c - differential NFC antenna and RFI circuits','SCUD HF rev3c - assembly sensitivity')
cases=[]
net=[header]
for name,d,h,c in configs:
    l=.94*(1+h)+d.imag*1e6
    r=1.6+d.real
    assert l>0 and r>0
    cases.append((name,l,r,c))
    nets=' '.join(f'{name}_{n}' for n in ('pp','pn','ap','an','rp','rn'))
    net.append(f'X{name} txp txn {nets} antenna coil_l={l}u coil_r={r} coil_c={c}p')
net.extend(['.control','set wr_vecnames','set wr_singlescale','ac lin 4501 8Meg 26Meg'])
for name,*_ in cases:
    net.append(f'let z_{name}=(v({name}_pp)-v({name}_pn))/i(v.x{name}.vtest1)')
net.append('wrdata ac.tsv '+' '.join(f'real(z_{n}) imag(z_{n})' for n,*_ in cases))
net.extend(['tran 0.7n 4u 3u 0.7n','wrdata tran.tsv '+' '.join(f'v({n}_rp) v({n}_rn)' for n,*_ in cases),'.endc','.end'])
Path('nfc-rev3c.cir').write_text('\n'.join(net)+'\n')
with open('equivalent.csv','w',newline='') as f:
    writer=csv.writer(f)
    writer.writerow(['case','L_uH','R_ohm','C_pF'])
    writer.writerows(cases)
