"""Run the coupled netlist via KiCad's libngspice and verify the outputs."""
import ctypes
import os
import sys
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
library = sys.argv[1] if len(sys.argv) > 1 else (
    "/Applications/KiCad/KiCad.app/Contents/Frameworks/libngspice.0.dylib"
)
ngspice = ctypes.CDLL(library)
callback = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_void_p)

@callback
def output(message, index, userdata):
    print(message.decode())
    return 0

ngspice.ngSpice_Init(output, None, None, None, None, None, None)
ngspice.ngSpice_Command.argtypes = [ctypes.c_char_p]
for name, end in (("full-charge", 28800),):
    result = Path(f"results.tsv")
    result.unlink(missing_ok=True)
    ngspice.ngSpice_Command(f"source {name}.cir".encode())
    assert result.exists() and float(result.read_text().splitlines()[-1].split()[0]) >= end - 1e-6
    ngspice.ngSpice_Command(b"destroy all")
