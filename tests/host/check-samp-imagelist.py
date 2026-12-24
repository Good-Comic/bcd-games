#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""ios_samp_imagelist.h: the range test, the gta_sa.exe -c gate and the one-byte restore."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[2]
header = root / 'build/ntdll-unix/ios_samp_imagelist.h'
assert (root / 'build/ntdll-unix/virtual_ios.c').read_text().count('ios_samp_keep_imagelist( (uintptr_t)base, size )') == 2

harness = r'''
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>
typedef uint64_t mach_vm_size_t, mach_vm_address_t; typedef uintptr_t vm_offset_t;
#define KERN_SUCCESS 0
#define mach_task_self() 0
static uint8_t mem = 0xc3; static int samp = 1, writable = 1;
static int ios_keep_suspend_for_samp( void ) { return samp; }
static int mach_vm_read_overwrite( int t, uint64_t a, uint64_t n, uint64_t out, uint64_t *got )
{ (void)t; assert( a == 0x7200408000ULL + 0x3c0 ); *(uint8_t *)(uintptr_t)out = mem; *got = n; return 0; }
static int mach_vm_write( int t, uint64_t a, uintptr_t p, int n )
{ (void)t; (void)a; (void)n; if (!writable) return 1; mem = *(uint8_t *)p; return 0; }
#include "HEADER"
int main( void )
{
    assert( !ios_samp_keep_imagelist( 0x7200409000ULL, 0x1000 ) );
    assert( !ios_samp_keep_imagelist( 0x408000, 0x1000 ) );
    samp = 0; assert( !ios_samp_keep_imagelist( 0x7200408000ULL, 0x1000 ) ); samp = 1;
    writable = 0; assert( !ios_samp_keep_imagelist( 0x7200408000ULL, 0x1000 ) && mem == 0xc3 ); writable = 1;
    assert( ios_samp_keep_imagelist( 0x7200408000ULL, 0x1000 ) && mem == 0xb8 );
    assert( !ios_samp_keep_imagelist( 0x7200408000ULL, 0x1000 ) );
    return 0;
}
'''.replace('HEADER', str(header))

cc = shutil.which('clang') or shutil.which('cc')
if not cc:
    print('skip: no C compiler'); sys.exit(0)
with tempfile.TemporaryDirectory() as d:
    c, exe = Path(d, 't.c'), Path(d, 't')
    c.write_text(harness)
    subprocess.run([cc, '-Wall', '-Werror', str(c), '-o', str(exe)], check=True)
    subprocess.run([str(exe)], check=True)
print('PASS: samp-imagelist')
