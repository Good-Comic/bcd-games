#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""SAMP-OLDPROT: NtProtectVirtualMemory with an OldProtect variable in a page without write access
(SA-MP's BASS.dll). The production ios_store_old_prot() is compiled with mach_vm_region/mach_vm_protect
modelled by mprotect; the redirect and both write-outs are read from the production function.
"""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

src = (Path(__file__).resolve().parents[2] / 'build/ntdll-unix/virtual_ios.c').read_text()
fn = src[src.index('NTSTATUS WINAPI NtProtectVirtualMemory( HANDLE process'):]
fn = fn[:fn.index('\n}\n')]
helper = src[src.index('static int ios_store_old_prot( ULONG *ptr, ULONG value )'):]
helper = helper[:helper.index('\n}\n') + 3]
failures = 0


def check(cond, what):
    global failures
    print(('ok   ' if cond else 'FAIL ') + what)
    failures += 0 if cond else 1


redirect = fn.index('old_prot = &ios_old_prot_local;')
check(redirect < fn.index('status = set_protection( view, base, size, new_prot );'),
      'a read-only OldProtect is redirected to a local before the change')
after = fn[redirect:]
call = 'ios_store_old_prot( ios_user_old_prot, ios_old_prot_local )'
check(after.count(call) == after.count('return status;') == 2, 'the value is written out before every later return')
check(after.rindex(call) > after.rindex('else *old_prot = PAGE_NOACCESS;'), 'also after a failed change')

model = r'''
#include <stdint.h>
#include <stdio.h>
#include <sys/mman.h>
#include <unistd.h>
typedef unsigned int ULONG, mach_port_t, mach_msg_type_number_t;
typedef uint64_t mach_vm_address_t, mach_vm_size_t;
typedef struct { int protection; } vm_region_basic_info_data_64_t;
typedef int *vm_region_info_t;
#define KERN_SUCCESS 0
#define MACH_PORT_NULL 0
#define VM_REGION_BASIC_INFO_COUNT_64 1
#define VM_REGION_BASIC_INFO_64 1
#define VM_PROT_READ PROT_READ
#define VM_PROT_WRITE PROT_WRITE
#define FALSE 0
#define mach_task_self() 0
#define dprintf(fd, ...) 0
static uintptr_t host_page_mask;
static uint64_t the_page;
static int prot_now;
static int mach_vm_region( int t, mach_vm_address_t *a, mach_vm_size_t *len, int f, vm_region_info_t i,
                           mach_msg_type_number_t *c, mach_port_t *o )
{ *a = the_page; *len = host_page_mask + 1; ((vm_region_basic_info_data_64_t *)i)->protection = prot_now; return 0; }
static int mach_vm_protect( int t, mach_vm_address_t a, mach_vm_size_t len, int m, int p )
{ prot_now = p; return mprotect( (void *)(uintptr_t)a, len, p ); }
''' + helper + r'''
int main(void)
{
    long pg = sysconf(_SC_PAGESIZE);
    char *p = mmap(NULL, pg, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANON, -1, 0);
    ULONG *var = (ULONG *)(p + 64);
    int ok;
    host_page_mask = pg - 1;
    the_page = (uintptr_t)p;
    mprotect(p, pg, PROT_READ); prot_now = PROT_READ;
    ok = ios_store_old_prot(var, 0x40);
    printf("ro %d %#x %d\n", ok, *var, prot_now == PROT_READ);
    mprotect(p, pg, PROT_NONE); prot_now = PROT_NONE;
    ok = ios_store_old_prot(var, 0x20);
    printf("none %d %d\n", ok, prot_now == PROT_NONE);
    return 0;
}
'''
cc = shutil.which('clang') or shutil.which('cc')
with tempfile.TemporaryDirectory() as tmp:
    c, exe = Path(tmp) / 'm.c', Path(tmp) / 'm'
    c.write_text(model)
    subprocess.run([cc, '-std=gnu11', str(c), '-o', str(exe)], check=True)
    out = subprocess.run([str(exe)], capture_output=True, text=True, timeout=20).stdout
check('ro 1 0x40 1' in out, 'model: a read-only page gets the value and stays read-only')
check('none 0 1' in out, 'model: a no-access page is left alone')
print('PASS: OldProtect store' if not failures else f'FAILED: {failures}')
sys.exit(1 if failures else 0)
