/* PORT-ONLY SAMP-IMAGELIST: keep CStreaming::InitImageList (gta_sa.exe 1.0 US, 0x4083C0) working in an SA-MP launch.
 *
 * SPDX-License-Identifier: GPL-3.0-only
 *
 * samp.dll writes ret (0xC3) over its first byte (docs/samp-edition/ledger_maps/samp-crash-534134.md, 17.22). On this port
 * nothing then adds MODELS\GTA3.IMG and GTA_INT.IMG, no collision is loaded and the game stops on a NULL read at
 * 0x534134. This puts the game's own byte (0xB8) back.
 *
 * SOURCE:saco/game/patches.cpp:299-303 (SA-MP 0.3.7-R5 reconstruction, github.com/Dryxio/samp-source): samp.dll makes
 * 0x4083C0 writable, writes 0xC3, never restores the protection, and next calls VirtualProtect on 0x590099. So the
 * check runs on EVERY protection change in the 4 GB window, not only one covering 0x4083C0.
 * The game calls InitImageList later, from CGame::Init1 (gta-reversed source/game_sa/Game.cpp), at game state 8. */
#ifndef IOS_SAMP_IMAGELIST_H
#define IOS_SAMP_IMAGELIST_H

#define IOS_SAMP_INITIMAGELIST 0x4083c0u

/* base: any host address in the 32-bit window of the protection change. 1 when the byte was put back. */
static int ios_samp_keep_imagelist( uint64_t base )
{
    uint64_t at;
    uint8_t byte = 0, own = 0xb8;
    mach_vm_size_t got = 0;

    if (base < 0x100000000ULL) return 0;
    if (!ios_keep_suspend_for_samp()) return 0;     /* gta_sa.exe -c only */
    at = (base & ~0xffffffffULL) + IOS_SAMP_INITIMAGELIST;
    if (mach_vm_read_overwrite( mach_task_self(), (mach_vm_address_t)at, 1, (mach_vm_address_t)&byte, &got ) != KERN_SUCCESS
        || byte != 0xc3) return 0;
    if (mach_vm_write( mach_task_self(), (mach_vm_address_t)at, (vm_offset_t)&own, 1 ) != KERN_SUCCESS) return 0;
    dprintf( STDERR_FILENO, "[samp-imagelist] InitImageList restored at 0x%x\n", IOS_SAMP_INITIMAGELIST );
    return 1;
}

#endif
