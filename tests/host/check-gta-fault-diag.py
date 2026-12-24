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
assert signal_src.count('ios_gta_fault_diag( &((ucontext_t *)sigcontext)->uc_mcontext->__ss') == 1   # BSD bus path

harness = r'''
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <unistd.h>
#include <stddef.h>
typedef struct { uint64_t __x[29], pc; } arm_thread_state64_t;
#define __darwin_arm_thread_state64_get_pc(s) ((s).pc)
#define EXC_BAD_ACCESS 1
typedef struct { char pad[0x180c]; int32_t WowTebOffset; } TEB;
#define IOS_WN32_TEB_WOWOFF offsetof( TEB, WowTebOffset )
#define IOS_WN32_TEB_PEB 0x30
static int ios_av_args_pc_is_jit( uint64_t pc ) { return pc != 0; }
struct ios_wn32_mod { uint32_t base, size; char name[24]; };
static uint8_t *win;
static int ios_av_args_read( uint64_t a, void *b, size_t n )
{
    if (a < (uintptr_t)win + 0x10000 || a + n > (uintptr_t)win + 0xd00000) return 0;
    memcpy( b, (void *)(uintptr_t)a, n ); return 1;
}
static unsigned ios_wn32_modules( uint64_t w, uint32_t peb, struct ios_wn32_mod *m, unsigned max )
{ (void)w; (void)peb; (void)m; (void)max; return 0; }
#include "HEADER"
uint64_t ios_native_rip_from_hostpc( uint64_t a, uint64_t b, const char **w ) { (void)b; (void)w; return a; }
static void w32( uint32_t a, uint32_t v ) { memcpy( win + a, &v, 4 ); }
int main( void )
{
    struct ios_wn32_mod gta = { 0x400000, 0x100000, "GTA_SA.EXE" }, other = { 0x400000, 0x100000, "speed.exe" };
    uint32_t r[8] = { 0, 0x500000, 0, 0xa2, 0x1000, 0, 0, 0 };
    uint64_t w;
    win = calloc( 1, 0xd00000 ); w = (uintptr_t)win;
    assert( ios_gtaf_models( w, r ) == -1 );
    w32( 0x40cd67, 0x600000 ); w32( 0x40cd58, 20000 );
    w32( 0x600000 + 19000 * 4, 0x500000 ); w32( 0x500004, 0x12345678 );
    assert( ios_gtaf_models( w, r ) == 1 );                    /* col pool absent: said, not fatal */
    {
        float area[4] = { 1.0f, 2.0f, 3.0f, 4.0f };
        int16_t first = 18000, last = 19500;
        w32( 0x965560, 0x700000 ); w32( 0x700000, 0x710000 ); w32( 0x700004, 0x720000 ); w32( 0x700008, 2 );
        win[0x720000] = 0x80;                                  /* slot 0 empty */
        memcpy( win + 0x71002c, area, 16 ); strcpy( (char *)win + 0x71002c + 0x10, "lan_test" );
        memcpy( win + 0x71002c + 0x22, &first, 2 ); memcpy( win + 0x71002c + 0x24, &last, 2 );
        win[0x71002c + 0x29] = 1;
    }
    assert( ios_gtaf_models( w, r ) == 1 );
    assert( !ios_gtaf_report( w, &other, 1, r, 0x534134, 0 ) );
    {
        struct ios_wn32_mod two[2] = { gta, { 0x3000000, 0x300000, "samp.dll" } };
        win[0x500ffe] = 0xe8; w32( 0x500fff, 0x3000010 - (0x500ffe + 5) );     /* a call across a page end */
        ios_gtaf_hooks( w, two, 2 );
    }
    strcpy( (char *)win + 0x8e48d8, "MODELS\\\\GTA3.IMG" ); win[0x4083c0] = 0xc3; win[0xc8d4c0] = 8;
    assert( ios_gtaf_report( w, &gta, 1, r, 0, 0 ) );          /* EIP not resolved, address 0: still reported */
    assert( !ios_gtaf_report( w, &gta, 1, r, 0, 0 ) );
    assert( ios_gtaf_report( w, &gta, 1, r, 0x534134, 0 ) && ios_gtaf_report( w, &gta, 1, r, 2, 0 ) );
    assert( !ios_gtaf_report( w, &gta, 1, r, 3, 0 ) );
    { arm_thread_state64_t st = { { 0 }, 0 }; ios_gta_fault_diag( &st, 0, EXC_BAD_ACCESS, 0 ); }   /* glue compiles and returns */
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
assert 'col pool not readable' in out, out
assert "col slot 1 'lan_test' models 18000-19500 active=0 required=1 refs=0 area=1.0,2.0,3.0,4.0" in out, out
assert 'model 19000: 1 col slots cover it (1 used, 0 loaded)' in out, out
assert 'image list: 1 of 8 used, InitImageList byte=0xc3, game state=8' in out, out
assert 'hook 0x00500ffe call samp.dll+0x10' in out and 'hooks into samp.dll: 1, unreadable pages: 0' in out, out
print('PASS: [gta-fault]')
