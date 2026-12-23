#!/usr/bin/env python3
"""WoW64 thread contexts on the server side (build/wineserver/mach_ios.c); no Wine runs.

Checks that the I386_CONTEXT offsets used to read and write a WoW64 thread's CPU area match the
Windows layout (compiled against a struct written from winnt.h's field order), that the capture
and the resume-time apply are reached only for i386 processes, that the apply re-validates the
syscall frame and its fingerprint while the target is halted and never overwrites x18, and that
the 64-bit capture path is still the upstream ChpeV2 one.
"""
from pathlib import Path
import re, subprocess, tempfile

root = Path(__file__).resolve().parents[2]
src = (root / "build/wineserver/mach_ios.c").read_text()

def function(source, start):
    a = source.index(start); b = source.index("{", a); depth = 1; c = b + 1
    while depth:
        depth += (source[c] == "{") - (source[c] == "}"); c += 1
    return source[a:c]

offs = dict(re.findall(r"#define (IOS_X86_\w+)\s+(0x[0-9a-f]+)\b", src))
fields = ["FLAGS", "DR0", "FLOAT", "CR0NPX", "SEGGS", "SEGFS", "SEGES", "SEGDS", "EDI", "ESI", "EBX", "EDX",
          "ECX", "EAX", "EBP", "EIP", "SEGCS", "EFLAGS", "ESP", "SEGSS", "EXT", "CTXLEN"]
harness = r"""
#include <stddef.h>
#include <stdint.h>
typedef uint32_t DWORD; typedef uint8_t BYTE;
typedef struct { DWORD ControlWord, StatusWord, TagWord, ErrorOffset, ErrorSelector, DataOffset, DataSelector;
                 BYTE RegisterArea[80]; DWORD Cr0NpxState; } FLOATING_SAVE_AREA;
typedef struct { DWORD ContextFlags, Dr0, Dr1, Dr2, Dr3, Dr6, Dr7; FLOATING_SAVE_AREA FloatSave;
                 DWORD SegGs, SegFs, SegEs, SegDs, Edi, Esi, Ebx, Edx, Ecx, Eax, Ebp, Eip, SegCs, EFlags, Esp, SegSs;
                 BYTE ExtendedRegisters[512]; } I386_CONTEXT;
"""
names = {"FLAGS": "ContextFlags", "DR0": "Dr0", "FLOAT": "FloatSave", "CR0NPX": "FloatSave.Cr0NpxState",
         "SEGGS": "SegGs", "SEGFS": "SegFs", "SEGES": "SegEs", "SEGDS": "SegDs", "EDI": "Edi", "ESI": "Esi",
         "EBX": "Ebx", "EDX": "Edx", "ECX": "Ecx", "EAX": "Eax", "EBP": "Ebp", "EIP": "Eip", "SEGCS": "SegCs",
         "EFLAGS": "EFlags", "ESP": "Esp", "SEGSS": "SegSs", "EXT": "ExtendedRegisters"}
for f in fields:
    v = offs["IOS_X86_" + f]
    if f == "CTXLEN":
        harness += f"_Static_assert(sizeof(I386_CONTEXT) == {v}, \"{f}\");\n"
    else:
        harness += f"_Static_assert(offsetof(I386_CONTEXT, {names[f]}) == {v}, \"{f}\");\n"
harness += "int main(void) { return 0; }\n"
with tempfile.TemporaryDirectory() as t:
    c = Path(t) / "layout.c"; c.write_text(harness)
    subprocess.run(["cc", "-std=gnu11", "-Wall", str(c), "-o", str(Path(t) / "layout")], check=True)
print("PASS: I386_CONTEXT offsets match the winnt.h layout")

fill = function(src, "int ios_fill_thread_context(")
assert "if (have_native && ios_process_is_wow64( thread->process ))\n        ios_wow_capture( thread, arm.__sp, arm.__pc, (const uint64_t *)arm.__x, wow );\n" \
       "    /* --- guest x86-64 context from TEB->ChpeV2CpuAreaInfo->ContextAmd64 --- */\n    else if (wow)" in fill
apply_ = function(src, "int ios_apply_resume_context(")
assert apply_.index("if (!ios_process_is_wow64( thread->process )) return 0;") < apply_.index("thread_suspend( port )")
g = apply_.index("thread_get_state(")
chk = apply_.index("ios_wow_frame_seq( frame ) != thread->ios_ctx_seq")
assert apply_.index("thread_suspend( port )") < g < chk < apply_.index("mach_vm_write(")
assert "if (i != 18) *(uint64_t *)(f + i * 8)" in apply_
assert "thread_resume( port );" in apply_[apply_.index("done:"):]
assert "fprintf" not in apply_ and "malloc" not in apply_, "nothing that locks stdio or allocates while the target is halted"
print("PASS: i386-only capture and apply; frame and fingerprint re-checked while halted; x18 kept; no stdio while halted")

# wow-jit-context: registers from a translated block, against a fake memory
# the delta entries are written by FEX's own encoder, so the C decoder is held to its format
jit = r"""
#include "Utils/variable_length_integer.h"
#include <stdint.h>
#include <string.h>
static unsigned char mem[0x200];
static int ios_safe_read( uint64_t a, void *b, unsigned int n )
{
    if (a < 0x1000 || a + n > 0x1000 + sizeof(mem)) return 0;
    memcpy( b, mem + (a - 0x1000), n );
    return 1;
}
"""
jit += "".join(f"#define {k} {v}\n" for k, v in offs.items())
jit += re.search(r"#define IOS_X86_U32\(c, off\).*\n", src).group(0)
jit += function(src, "static uint64_t ios_wow_jit_rip(")
jit += function(src, "static int ios_wow_jit_regs(")
jit += r"""
int main(void)
{
    unsigned char c[IOS_X86_CTXLEN] = {0};
    uint64_t x[29] = {0}, block = 0x1100, size = 0x40, rip = 0x401000, i;
    uint32_t tail = 0x40;
    static const int off[8] = { IOS_X86_EAX, IOS_X86_ECX, IOS_X86_EDX, IOS_X86_EBX,
                                IOS_X86_ESP, IOS_X86_EBP, IOS_X86_ESI, IOS_X86_EDI };
    static const int reg[8] = { 4, 7, 5, 6, 8, 9, 10, 11 };
    memcpy( mem, &block, 8 );                  /* frame at 0x1000 */
    memcpy( mem + 0x100, &tail, 4 );           /* block header */
    memcpy( mem + 0x140, &size, 8 );
    memcpy( mem + 0x148, &rip, 8 );
    /* one entry of each width: (host bytes, guest bytes) deltas */
    static const int64_t delta[4][2] = { { 4, 3 }, { 8, -2 }, { 0x1000, 0x200 }, { 0x100000000ll, 5 } };
    uint32_t count = 4, entries = 0x40;        /* at tail + 0x40 = 0x1180 */
    unsigned char *enc = mem + 0x180;
    for (i = 0; i < count; i++) enc += FEXCore::Utils::vl64pair::Encode( enc, delta[i][0], delta[i][1] );
    memcpy( mem + 0x158, &count, 4 );
    memcpy( mem + 0x15c, &entries, 4 );
    {
        static const uint64_t host[5] = { 0, 4, 12, 0x100c, 0x10000100cull };
        static const uint64_t want[5] = { 0x401000, 0x401003, 0x401001, 0x401201, 0x401206 };
        for (i = 0; i < 5; i++)
            if (ios_wow_jit_rip( block, block + host[i], rip, 0x1180, count ) != want[i]) return 6;
    }
    x[28] = 0x1000;
    for (i = 0; i < 8; i++) x[reg[i]] = 0xffffffff00000000ull + i + 1;
    if (ios_wow_jit_regs( c, block - 4, x ) || ios_wow_jit_regs( c, block + size, x )) return 1;
    if (IOS_X86_U32( c, IOS_X86_EIP )) return 2;
    if (!ios_wow_jit_regs( c, block + 8, x ) || IOS_X86_U32( c, IOS_X86_EIP ) != 0x401003) return 3;
    for (i = 0; i < 8; i++) if (IOS_X86_U32( c, off[i] ) != i + 1) return 4;
    x[28] = 0;
    return ios_wow_jit_regs( c, block + 8, x ) ? 5 : 0;
}
"""
with tempfile.TemporaryDirectory() as t:
    c = Path(t) / "jit.cpp"; c.write_text(jit)
    subprocess.run(["c++", "-std=c++20", "-Wall", "-Werror", "-I", str(root / "FEX/FEXCore/include"),
                    "-I", str(root / "FEX/FEXCore/Source"), str(c), "-o", str(Path(t) / "jit")], check=True)
    subprocess.run([str(Path(t) / "jit")], check=True)
print("PASS: translated-block registers are read; a pc outside the block is refused")
