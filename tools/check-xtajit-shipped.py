#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# PORT-ONLY SAMP-XTAJIT: fail when the 32-bit CPU backend about to be packaged lacks this tree's FEX changes.
"""Usage: check-xtajit-shipped.py [--stamp]

The stamp ties the shipped module to its sources: FEX revision, build script, the overlays it names and tools/fex-upstream.
--stamp records it (the build script does this after a successful build).
"""

from pathlib import Path
import hashlib
import re
import subprocess
import sys

MARKERS = (
    b'[smc-hot] wow64: hot SMC pages on',          # FEX pin, Source/Windows/WOW64/Module.cpp
    b'[smc-guestprot] trap request failed',        # tools/patch-fex-ios-smc-guestprot.py
)

ROOT = Path(__file__).resolve().parent.parent
DLL = ROOT / 'app/Madeira/aarch64-windows/xtajit.dll'
STAMP = ROOT / 'tools/xtajit-shipped.sha256'
BUILD = ROOT / 'tools/build-xtajit-wow64.sh'


def digest():
    h = hashlib.sha256()
    h.update(subprocess.check_output(['git', '-C', str(ROOT), 'rev-parse', 'HEAD:FEX']))
    names = sorted(set(re.findall(r'patch-fex-ios-[\w-]+\.py', BUILD.read_text())))
    upstream = sorted((ROOT / 'tools/fex-upstream').glob('*'))
    for path in [BUILD, *(ROOT / 'tools' / n for n in names), *upstream, DLL]:
        h.update(path.read_bytes())
    return h.hexdigest()


data = DLL.read_bytes()
missing = [m.decode() for m in MARKERS if m not in data]
if missing:
    sys.exit(f'{DLL} is stale, missing: {missing}. Run tools/build-xtajit-wow64.sh.')
if '--stamp' in sys.argv[1:]:
    STAMP.write_text(digest() + '\n')
elif not STAMP.is_file() or STAMP.read_text().strip() != digest():
    sys.exit(f'{DLL} does not match its sources. Run tools/build-xtajit-wow64.sh and commit the module and stamp.')
print(f'{DLL}: matches this tree')
