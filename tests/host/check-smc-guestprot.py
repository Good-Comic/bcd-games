#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""SAMP-SMC-GUESTPROT: the emulator's write trap beside the program's own protection, 4 KB guest pages in 16 KB host pages.
The production get_unix_prot, ios_smc_trap, check_write_access, update_write_watches and ios_page_expected_prot are compiled
over a small page table; mprotect_range is modelled with real mprotect() on 16 KB units, so stores really fault.
Linux or macOS with 4 KB or 16 KB pages. The FEX half is compiled by build/fex-wow64 and is not run here.
"""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

src = (Path(__file__).resolve().parents[2] / 'build/ntdll-unix/virtual_ios.c').read_text()


def fn(head):
    i = src.index(head)
    return src[i:src.index('\n}\n', i) + 3]


defines = '\n'.join(l for l in src.splitlines() if l.startswith(('#define VPROT_', '#define MADEIRA_PAGE_SMC_')))
prod = [fn(h) for h in ('static int get_unix_prot( BYTE vprot )',
                        'static void update_write_watches( void *base, size_t size, size_t accessed_size )',
                        'static NTSTATUS check_write_access( void *base, size_t size, BOOL *has_write_watch )',
                        'int ios_page_expected_prot( const void *addr )',
                        'static NTSTATUS ios_smc_trap( char *base, SIZE_T size, BOOL arm, ULONG *had )')]

model = r'''
#include <setjmp.h>
#include <signal.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/mman.h>
typedef unsigned char BYTE; typedef int BOOL; typedef unsigned int ULONG, NTSTATUS; typedef size_t SIZE_T;
#define TRUE 1
#define FALSE 0
#define STATUS_SUCCESS 0u
#define STATUS_ACCESS_DENIED 0xc0000022u
#define STATUS_INVALID_USER_BUFFER 0xc00000e8u
#define TRACE(...) do {} while (0)
''' + defines + r'''
static const size_t page_size = 0x1000, page_mask = 0xfff, host_page_size = 0x4000, host_page_mask = 0x3fff;
#define ROUND_ADDR(a,m) ((char *)((uintptr_t)(a) & ~(uintptr_t)(m)))
#define ROUND_SIZE(a,s,m) (((size_t)(s) + ((uintptr_t)(a) & (m)) + (m)) & ~(size_t)(m))
#define NPAGES 16
static char *arena; static BYTE table[NPAGES];
static size_t idx( const void *a ) { return ((const char *)a - arena) >> 12; }
static BYTE get_page_vprot( const void *a ) { return table[idx( a )]; }
static BYTE get_host_page_vprot( const void *a )
{ size_t i = idx( ROUND_ADDR( a, 0x3fff ) ); return table[i] | table[i + 1] | table[i + 2] | table[i + 3]; }
static void set_page_vprot_bits( const void *a, size_t size, BYTE set, BYTE clear )
{ size_t i; for (i = idx( a ); i < idx( (const char *)a + size + 0xfff ); i++) table[i] = (table[i] & ~clear) | set; }
static int get_unix_prot( BYTE vprot );
static int mprotect_range( void *base, size_t size, BYTE set, BYTE clear )
{
    char *a = ROUND_ADDR( base, 0x3fff ), *e = a + ROUND_SIZE( base, size, 0x3fff );
    for (; a < e; a += 0x4000)
        if (mprotect( a, 0x4000, get_unix_prot( (get_host_page_vprot( a ) & ~clear) | set ) & ~PROT_EXEC )) return -1;
    return 0;
}
''' + ''.join(prod) + r'''
static sigjmp_buf jb;
static void on_fault( int sig ) { siglongjmp( jb, 1 ); }
static int store_faults( char *p ) { if (sigsetjmp( jb, 1 )) return 1; *(volatile char *)p = 1; return 0; }
static int fails;
static void check( int ok, const char *what ) { printf( "%s %s\n", ok ? "ok  " : "FAIL", what ); fails += !ok; }

int main(void)
{
    const BYTE RWX = VPROT_COMMITTED | VPROT_READ | VPROT_WRITE | VPROT_EXEC, RW = VPROT_COMMITTED | VPROT_READ | VPROT_WRITE,
               RO = VPROT_COMMITTED | VPROT_READ;
    ULONG had; BOOL watch; char *code, *data, *ro;
    char *map = mmap( NULL, NPAGES * 0x1000 + 0x4000, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANON, -1, 0 );

    signal( SIGSEGV, on_fault ); signal( SIGBUS, on_fault );
    arena = ROUND_ADDR( map + 0x3fff, 0x3fff );
    code = arena; data = arena + 0x1000; ro = arena + 0x2000;
    table[0] = RWX; table[1] = RW; table[2] = RO; table[3] = RWX;
    mprotect_range( arena, 0x4000, 0, 0 );
    check( !store_faults( code ), "untrapped code page is writable" );

    /* the old request: one 4 KB page recorded read-execute beside a writable neighbour */
    table[0] = RO | VPROT_EXEC; mprotect_range( code, 0x1000, 0, 0 );
    check( !store_faults( code ), "old trap (protection change) is lost on a mixed host page" );
    table[0] = RWX;

    ios_smc_trap( code, 0x1000, TRUE, &had );
    check( had == 0 && (table[0] & ~VPROT_SMCTRAP) == RWX, "trap leaves the program's protection" );
    check( store_faults( code ), "trapped page faults despite writable neighbours" );
    check( store_faults( data ), "data neighbour in the same host page faults too (handler's job)" );
    check( !(ios_page_expected_prot( data ) & PROT_WRITE), "neighbour is not reported as host-stripped" );

    watch = FALSE;
    check( check_write_access( data, 16, &watch ) == STATUS_SUCCESS && watch && !store_faults( data ),
           "kernel write to a data neighbour is let through" );
    update_write_watches( data, 16, 16 );
    check( store_faults( code ) && (table[0] & VPROT_SMCTRAP), "the trap is back after the kernel write" );
    watch = FALSE;
    check( check_write_access( code, 4, &watch ) == STATUS_INVALID_USER_BUFFER, "kernel write to the trapped page is refused" );
    watch = FALSE;
    check( check_write_access( ro, 4, &watch ) == STATUS_INVALID_USER_BUFFER, "kernel write to a read-only neighbour is refused" );
    watch = FALSE;
    check( check_write_access( data + 0xffc, 8, &watch ) == STATUS_INVALID_USER_BUFFER, "a write running into a read-only page is refused" );

    ios_smc_trap( arena, 0x4000, FALSE, &had );
    check( had == MADEIRA_PAGE_SMC_TRAP && !store_faults( code ) && !store_faults( data ), "untrap restores write" );
    check( table[0] == RWX && table[1] == RW && table[2] == RO && table[3] == RWX, "every guest protection is unchanged" );

    table[0] = table[1] = table[2] = table[3] = RO; mprotect_range( arena, 0x4000, 0, 0 );
    ios_smc_trap( arena, 0x4000, TRUE, &had ); ios_smc_trap( arena, 0x4000, FALSE, &had );
    check( store_faults( code ), "untrap never makes a read-only page writable" );
    return fails != 0;
}
'''
cc = shutil.which('clang') or shutil.which('cc')
with tempfile.TemporaryDirectory() as tmp:
    c, exe = Path(tmp) / 'm.c', Path(tmp) / 'm'
    c.write_text(model)
    subprocess.run([cc, '-std=gnu11', str(c), '-o', str(exe)], check=True)
    sys.exit(subprocess.run([str(exe)], timeout=20).returncode)
