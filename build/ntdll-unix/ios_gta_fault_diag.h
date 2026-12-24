/* PORT-ONLY SAMP-GTA-FAULT: [gta-fault], which model a NULL read of gta_sa.exe (1.0 US) is about.
 *
 * SPDX-License-Identifier: GPL-3.0-only
 *
 * SA-MP sessions stop on a NULL read at gta_sa.exe 0x534134 with a pointer into samp.dll in ECX
 * (docs/samp-edition/ledger_maps/samp-crash-534134.md). The registers alone do not name the object. This looks every
 * register up in the game's model info table and prints the model ID, its name key and its collision pointer.
 *
 * SOURCE:plugin_sa/game_sa/CModelInfo.cpp:9-10 (DK22Pac/plugin-sdk 15f15b6): the table pointer and the count are read
 * from the operands at 0x40CD67 and 0x40CD58, so a table moved by SA-MP or a limit adjuster is followed.
 * SOURCE:plugin_sa/game_sa/CBaseModelInfo.h: after the vtable, key +0x04, TXD index +0x0A, flags +0x12, colModel +0x14.
 *
 * SOURCE:plugin_sa/game_sa/CColStore.cpp:13 (plugin-sdk 15f15b6): the col pool pointer at 0x965560.
 * SOURCE:plugin_sa/game_sa/CColStore.h (ColDef offsets, 0x2C bytes) and CPool.h (objects, byte map, size).
 * A model without collision also lists the col files whose model range holds it, and whether each is loaded.
 *
 * Log only, always on, gta_sa.exe only, three reports a session, every read fault-safe.
 * Needs ios_av_args_read and struct ios_wn32_mod. */
#ifndef IOS_GTA_FAULT_DIAG_H
#define IOS_GTA_FAULT_DIAG_H

#include <strings.h>

#define IOS_GTAF_TABLE_OPERAND 0x40cd67u
#define IOS_GTAF_COUNT_OPERAND 0x40cd58u
#define IOS_GTAF_MAX_MODELS    0x10000u
#define IOS_GTAF_CHUNK         512u
#define IOS_GTAF_COL_POOL      0x965560u
#define IOS_GTAF_COLDEF_SIZE   0x2cu
#define IOS_GTAF_MAX_COLS      1024u

/* Which col files should have given model `id` its collision. */
static void ios_gtaf_colslots( uint64_t win, uint32_t id )
{
    uint32_t pool = 0, head[3], i, active = 0, used = 0, matches = 0;

    if (!ios_av_args_read( win + IOS_GTAF_COL_POOL, &pool, 4 ) || pool < 0x10000 ||
        !ios_av_args_read( win + pool, head, sizeof(head) ) || !head[2] || head[2] > IOS_GTAF_MAX_COLS)
    {
        dprintf( STDERR_FILENO, "[gta-fault]   col pool not readable (pool=0x%08x)\n", pool );
        return;
    }
    for (i = 0; i < head[2]; i++)
    {
        uint8_t flag, def[IOS_GTAF_COLDEF_SIZE];
        int16_t first, last;
        uint16_t refs;
        float area[4];

        if (!ios_av_args_read( win + head[1] + i, &flag, 1 ) || (flag & 0x80)) continue;
        if (!ios_av_args_read( win + head[0] + i * IOS_GTAF_COLDEF_SIZE, def, sizeof(def) )) continue;
        used++;
        if (def[0x28]) active++;
        memcpy( &first, def + 0x22, 2 );
        memcpy( &last, def + 0x24, 2 );
        if (first < 0 || id < (uint32_t)first || last < 0 || id > (uint32_t)last) continue;
        if (++matches > 8) continue;
        memcpy( &refs, def + 0x26, 2 );
        memcpy( area, def, sizeof(area) );
        dprintf( STDERR_FILENO, "[gta-fault]   col slot %u '%.18s' models %d-%d active=%u required=%u refs=%u "
                 "area=%.1f,%.1f,%.1f,%.1f\n", i, (const char *)def + 0x10, first, last, def[0x28], def[0x29],
                 refs, area[0], area[1], area[2], area[3] );
    }
    dprintf( STDERR_FILENO, "[gta-fault]   model %u: %u col slots cover it (%u used, %u loaded)\n",
             id, matches, used, active );
}

/* r: EAX ECX EDX EBX ESP EBP ESI EDI. Returns how many registers are model infos, -1 when the table is not readable. */
static int ios_gtaf_models( uint64_t win, const uint32_t r[8] )
{
    static const char *const names[8] = { "EAX", "ECX", "EDX", "EBX", "ESP", "EBP", "ESI", "EDI" };
    uint32_t table = 0, count = 0, page[IOS_GTAF_CHUNK], at, i, n;
    unsigned k, done = 0;
    int found = 0;

    if (!ios_av_args_read( win + IOS_GTAF_TABLE_OPERAND, &table, 4 ) || table < 0x10000 ||
        !ios_av_args_read( win + IOS_GTAF_COUNT_OPERAND, &count, 4 ) || !count || count > IOS_GTAF_MAX_MODELS)
    {
        dprintf( STDERR_FILENO, "[gta-fault]   model table not readable (table=0x%08x count=%u)\n", table, count );
        return -1;
    }
    dprintf( STDERR_FILENO, "[gta-fault]   model table 0x%08x, %u entries\n", table, count );
    for (at = 0; at < count; at += IOS_GTAF_CHUNK)
    {
        n = count - at < IOS_GTAF_CHUNK ? count - at : IOS_GTAF_CHUNK;
        if (!ios_av_args_read( win + table + at * 4, page, n * 4 )) continue;
        for (i = 0; i < n; i++)
        {
            if (page[i] < 0x10000) continue;
            for (k = 0; k < 8; k++)
            {
                uint8_t mi[0x18];
                uint32_t key, col;
                uint16_t txd, flags;

                if (r[k] != page[i] || (done & (1u << k))) continue;
                done |= 1u << k;
                if (!ios_av_args_read( win + page[i], mi, sizeof(mi) )) continue;
                memcpy( &key, mi + 0x04, 4 );
                memcpy( &txd, mi + 0x0a, 2 );
                memcpy( &flags, mi + 0x12, 2 );
                memcpy( &col, mi + 0x14, 4 );
                dprintf( STDERR_FILENO, "[gta-fault]   %s=0x%08x is model %u: key=0x%08x txd=%d flags=0x%04x col=0x%08x%s\n",
                         names[k], page[i], at + i, key, (int16_t)txd, flags, col, col ? "" : " (NO COLLISION)" );
                if (!col) ios_gtaf_colslots( win, at + i );
                found++;
            }
        }
    }
    if (!found) dprintf( STDERR_FILENO, "[gta-fault]   no register is a model info\n" );
    return found;
}

/* PORT-ONLY SAMP-GTA-FAULT: were the IMG archives registered? CStreaming::InitImageList 0x4083C0 (its first byte; samp.dll
 * writes ret there), gGameState 0xC8D4C0, and the 8 entries of 0x30 bytes at 0x8E48D8 (name[40], ..., handle +0x2C).
 * SOURCE:plugin_sa/game_sa/CStreaming.h tStreamingFileDesc (layout; address from samp-crash-534134.md). */
static void ios_gtaf_images( uint64_t win )
{
    uint8_t first = 0, state = 0, e[0x30];
    unsigned i, used = 0;

    ios_av_args_read( win + 0x4083c0, &first, 1 );
    ios_av_args_read( win + 0xc8d4c0, &state, 1 );
    for (i = 0; i < 8; i++)
    {
        int32_t handle;

        if (!ios_av_args_read( win + 0x8e48d8 + i * 0x30, e, sizeof(e) ) || !e[0]) continue;
        used++;
        memcpy( &handle, e + 0x2c, 4 );
        dprintf( STDERR_FILENO, "[gta-fault]   image %u '%.40s' handle=0x%08x\n", i, (const char *)e, (uint32_t)handle );
    }
    dprintf( STDERR_FILENO, "[gta-fault]   image list: %u of 8 used, InitImageList byte=0x%02x, game state=%u\n",
             used, first, state );
}

/* PORT-ONLY SAMP-GTA-FAULT: which calls and jumps of gta_sa.exe samp.dll redirected into itself. Every E8/E9 rel32 in the
 * 1.0 US code range whose target lies inside the module. A listed site was written; this does not show that it ran. */
static void ios_gtaf_hooks( uint64_t win, const struct ios_wn32_mod *mods, unsigned nmods )
{
    static uint8_t buf[0x1000 + 4];
    uint32_t at, i, found = 0, unread = 0;
    unsigned m;

    for (m = 0; m < nmods && strcasecmp( mods[m].name, "samp.dll" ); m++) ;
    if (m == nmods)
    {
        dprintf( STDERR_FILENO, "[gta-fault]   samp.dll not in the module list\n" );
        return;
    }
    for (at = 0x401000; at < 0x857000; at += 0x1000)
    {
        if (!ios_av_args_read( win + at, buf, sizeof(buf) )) { unread++; continue; }
        for (i = 0; i < 0x1000; i++)
        {
            uint32_t rel, to;

            if (buf[i] != 0xe8 && buf[i] != 0xe9) continue;
            memcpy( &rel, buf + i + 1, 4 );
            to = at + i + 5 + rel;
            if (to - mods[m].base >= mods[m].size) continue;
            if (++found <= 128)
                dprintf( STDERR_FILENO, "[gta-fault]   hook 0x%08x %s samp.dll+0x%x\n", at + i,
                         buf[i] == 0xe8 ? "call" : "jmp", to - mods[m].base );
        }
    }
    dprintf( STDERR_FILENO, "[gta-fault]   hooks into samp.dll: %u, unreadable pages: %u\n", found, unread );
}

/* 1 when a report was written */
static int ios_gtaf_report( uint64_t win, const struct ios_wn32_mod *mods, unsigned nmods, const uint32_t r[8],
                            uint32_t eip, uint32_t addr )
{
    static volatile int reports;
    static volatile uint32_t last_eip, last_addr;
    static volatile int seen;

    if (!nmods || strcasecmp( mods[0].name, "gta_sa.exe" )) return 0;
    if (seen && eip == last_eip && addr == last_addr) return 0;     /* the same fault delivered again */
    last_eip = eip; last_addr = addr; seen = 1;
    if (__sync_add_and_fetch( &reports, 1 ) > 3) return 0;
    dprintf( STDERR_FILENO, "[gta-fault] NULL access 0x%08x at EIP 0x%08x; EAX=0x%08x ECX=0x%08x EDX=0x%08x EBX=0x%08x "
             "ESP=0x%08x EBP=0x%08x ESI=0x%08x EDI=0x%08x\n", addr, eip, r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7] );
    ios_gtaf_models( win, r );
    ios_gtaf_images( win );
    ios_gtaf_hooks( win, mods, nmods );
    return 1;
}

/* Mach exception thread. Same x32 register mapping as ios_wow_null_diag.h. */
static __attribute__((noinline)) void ios_gta_fault_diag( const arm_thread_state64_t *st, uintptr_t thread_teb,
                                                          int exception, uintptr_t fault_addr )
{
    extern uint64_t ios_native_rip_from_hostpc( uint64_t, uint64_t, const char ** );
    uint64_t pc = __darwin_arm_thread_state64_get_pc( *st ), base = st->__x[19], teb32_host, bb = 0, eip = 0;
    static const int reg[8] = { 4, 7, 5, 6, 8, 9, 10, 11 };
    static struct ios_wn32_mod mods[128];     /* static: the Mach thread stack is small */
    unsigned nmods;
    uint32_t r[8], peb32 = 0;
    const char *why = "";
    int32_t woff = 0;
    unsigned k;

    if (exception != EXC_BAD_ACCESS || !thread_teb || !ios_av_args_pc_is_jit( pc )) return;
    if ((base & 0xffffffffULL) || base < 0x100000000ULL || fault_addr < base || fault_addr - base >= 0x10000) return;
    if (!ios_av_args_read( thread_teb + IOS_WN32_TEB_WOWOFF, &woff, 4 ) || woff <= 0) return;
    teb32_host = thread_teb + (uint64_t)woff;
    if (!ios_av_args_read( teb32_host + IOS_WN32_TEB_PEB, &peb32, 4 ) || peb32 < 0x10000) return;
    if (!(nmods = ios_wn32_modules( base, peb32, mods, 128 ))) return;     /* the first module is the program */
    for (k = 0; k < 8; k++) r[k] = (uint32_t)st->__x[reg[k]];
    /* exact EIP from FEX's block table; 0 in the report when it cannot be resolved */
    if (ios_av_args_read( st->__x[28], &bb, 8 ) && bb >= 0x10000) eip = ios_native_rip_from_hostpc( bb, pc, &why );
    ios_gtaf_report( base, mods, nmods, r, (uint32_t)eip, (uint32_t)(fault_addr - base) );
}

#endif
