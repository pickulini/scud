"""Generate the PCB candidate, reference topology, and coil corners."""
from itertools import product
from pathlib import Path

header = """SCUD HF rev3c - differential NFC antenna and RFI circuits
* Geometry-derived estimate, not measured: L=0.94uH, R=1.6 ohm at RF, C=8pF.
* ANT coil 36 x 32 mm centerline outer turn, four turns, 0.8 mm conductor.
* RFO model: complementary 0..3.3 V square waves, 2.7 ohm per output.
* AC source magnitude per output is the square-wave fundamental peak.
* AGDC bias is a fixed 1.5 V; each RFI is modeled as 12k and 3pF.
.subckt antenna txp txn portp portn antp antn rxp rxn params: coil_l=940n coil_r=1.6 coil_c=8p current_pcb=0
Rrfo1 txp portp 2.7
Rrfo2 txn portn 2.7
Vtest1 portp inp 0
Vtest2 portn inn 0
Remc1 inp l_in_p 0.35
Remc2 inn l_in_n 0.35
Lemc1 l_in_p ep 180n
Lemc2 l_in_n en 180n
Cemc1 ep 0 {180p*(1-current_pcb)+1e-18}
Cemc2 en 0 {180p*(1-current_pcb)+1e-18}
Cseries1 ep antp 100p
Cseries2 en antn 100p
* In the routed baseline there is no series capacitor or separate EMC shunt.
Bbypass1 ep antp I={current_pcb*v(ep,antp)/0.001}
Bbypass2 en antn I={current_pcb*v(en,antn)/0.001}
Cmatch1 antp 0 150p
Cmatch2 antn 0 150p
Rdamp antp antn {2200+1e12*current_pcb}
Lcoil antp loss {coil_l}
Rcoil loss antn {coil_r}
Ccoil antp antn {coil_c}
Rdc1 antp 0 1G
Rdc2 antn 0 1G
Ctop1 antp rxp 15p
Ctop2 antn rxn 15p
Cbottom1 rxp 0 {180p*(1-current_pcb)+3p}
Cbottom2 rxn 0 {180p*(1-current_pcb)+3p}
Vagd agd 0 1.5
Rrfi1 rxp agd 12k
Rrfi2 rxn agd 12k
.ends
Vtxp txp 0 dc 0 ac 2.10084525 0 pulse(0 3.3 0 1n 1n 35.873156n 73.746313n)
Vtxn txn 0 dc 3.3 ac 2.10084525 180 pulse(3.3 0 0 1n 1n 35.873156n 73.746313n)
"""
cases = [("nominal", .94, 1.6, 8, 0), ("pcb", .94, 1.6, 8, 1)]
cases.extend((f"c{i}", l, r, c, 0) for i,(l,r,c) in
             enumerate(product((.80,.94,1.08),(1,1.6,2.4),(4,8,12)),1))
circuit=[header]
for name,l,r,c,baseline in cases:
    circuit.append(f"X{name} txp txn {' '.join(f'{name}_{n}' for n in ('pp','pn','ap','an','rp','rn'))}"
                   f" antenna coil_l={l}u coil_r={r} coil_c={c}p current_pcb={baseline}")
circuit.extend((".control","set wr_vecnames","set wr_singlescale","ac lin 4001 8Meg 24Meg"))
for name,*_ in cases:
    circuit.append(f"let z_{name} = (v({name}_pp)-v({name}_pn))/i(v.x{name}.vtest1)")
for name,*_ in cases:
    circuit.append(f"let a_{name} = 2*mag(v({name}_ap,{name}_an))")
    circuit.append(f"let r_{name} = 2*mag(v({name}_rp))")
circuit.append("wrdata ac.tsv "+" ".join(f"real(z_{name}) imag(z_{name}) a_{name} r_{name}" for name,*_ in cases))
circuit.extend(("tran 0.7n 4u 3u 0.7n",
                "wrdata tran.tsv "+" ".join(f"v({name}_rp) v({name}_rn) v({name}_ap,{name}_an)" for name,*_ in cases),
                ".endc",".end"))
Path("nfc-rev3c.cir").write_text("\n".join(circuit)+"\n")
