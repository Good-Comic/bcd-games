#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""[gta-fault] (ios_gta_fault_diag.h) over a fake 32-bit window: the model lookup, the gta_sa.exe filter and the cap."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[2]
header = root / 'build/ntdll-unix/ios_gta_fault_diag.h'
signal_src = (root / 'build/ntdll-unix/signal_arm64_ios.c').read_text()
assert signal_src.count('ios_gta_fault_diag( &state, thread_teb, req->exception, fault_addr );') == 1

harness = r'''
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <unistd.h>
#define IOS_GTAF_HOST_TEST 1
struct ios_wn32_mod { uint32_t base, size; char name[24]; };
static uint8_t *win;
static int ios_av_args_read( uint64_t a, void *b, size_t n )
{
    if (a < (uintptr_t)win + 0x10000 || a + n > (uintptr_t)win + 0x800000) return 0;
    memcpy( b, (void *)(uintptr_t)a, n ); return 1;
}
#include "HEADER"
static void w32( uint32_t a, uint32_t v ) { memcpy( win + a, &v, 4 ); }
int main( void )
{
    struct ios_wn32_mod gta = { 0x400000, 0x100000, "GTA_SA.EXE" }, other = { 0x400000, 0x100000, "speed.exe" };
    uint32_t r[8] = { 0, 0x500000, 0, 0xa2, 0x1000, 0, 0, 0 };
    uint64_t w;
    win = calloc( 1, 0x800000 ); w = (uintptr_t)win;
    assert( ios_gtaf_models( w, r ) == -1 );
    w32( 0x40cd67, 0x600000 ); w32( 0x40cd58, 20000 );
    w32( 0x600000 + 19000 * 4, 0x500000 ); w32( 0x500004, 0x12345678 );
    assert( ios_gtaf_models( w, r ) == 1 );
    assert( !ios_gtaf_report( w, &other, 1, r, 0x534134, 0 ) );
    assert( ios_gtaf_report( w, &gta, 1, r, 0x534134, 0 ) );
    assert( !ios_gtaf_report( w, &gta, 1, r, 0x534134, 0 ) );
    assert( ios_gtaf_report( w, &gta, 1, r, 1, 0 ) && ios_gtaf_report( w, &gta, 1, r, 2, 0 ) );
    assert( !ios_gtaf_report( w, &gta, 1, r, 3, 0 ) );
    return 0;
}
'''.replace('HEADER', str(header))

cc = shutil.which('clang') or shutil.which('cc')
if not cc:
    print('skip: no C compiler'); sys.exit(0)
with tempfile.TemporaryDirectory() as d:
    c, exe = Path(d, 't.c'), Path(d, 't')
    c.write_text(harness)
    subprocess.run([cc, '-Wall', '-Werror', '-D_GNU_SOURCE', str(c), '-o', str(exe)], check=True)
    out = subprocess.run([str(exe)], check=True, capture_output=True, text=True).stderr
assert 'ECX=0x00500000 is model 19000: key=0x12345678' in out and '(NO COLLISION)' in out, out
print('PASS: [gta-fault]')
