#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# PORT-ONLY SAMP-XTAJIT: fail when the 32-bit CPU backend about to be packaged lacks this tree's FEX changes.
"""Usage: check-xtajit-shipped.py [xtajit.dll]"""

from pathlib import Path
import sys

MARKERS = (
    b'[smc-hot] wow64: hot SMC pages on',          # FEX pin, Source/Windows/WOW64/Module.cpp
    b'[smc-guestprot] trap request failed',        # tools/patch-fex-ios-smc-guestprot.py
)

dll = Path(sys.argv[1] if len(sys.argv) > 1 else 'app/Madeira/aarch64-windows/xtajit.dll')
data = dll.read_bytes()
missing = [m.decode() for m in MARKERS if m not in data]
if missing:
    sys.exit(f'{dll} is stale, missing: {missing}. Run tools/build-xtajit-wow64.sh.')
print(f'{dll}: current FEX changes present')
