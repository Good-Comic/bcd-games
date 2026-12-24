# Runtime map (samp-edition, 2026-12-24)

Static map. Nothing here was run on iOS or macOS.

## Pinned sources

```
a0ee52720795e6928c35aa355b2a061f22bebb8f FEX (heads/main)
0932063fbe611e4a4bb8d179cf6bd7988de62d5d dxmt (heads/main)
509aabf0cdcabf0a79e36d767adaf196e1b79b8e madeira-dock (heads/main)
72ce7c975eab8ac5fabdc3839014ea2fe36949af wine (heads/main)
```

## Components

| part | source | built by |
|---|---|---|
| 32-bit x86 CPU (`xtajit.dll`) | FEX + 17 overlays + 19 upstream patches | `tools/build-xtajit-wow64.sh` |
| Wine PE, i386 | wine, dxmt | `build/wine-i386/build.sh` |
| Unix side (ntdll, wineserver, win32u) | wine, `build/*` | `build/{ntdll-unix,wineserver,win32u-unix}/build.sh` |
| Graphics (Metal) | dxmt | `build/dxmt-ios/build.sh` and workflow steps |
| App shell | `app/Madeira` | `.github/workflows/build-ipa.yml` |

## Overlay counts

| family | total | invoked | not invoked |
|---|---|---|---|
| airconv | 9 | 9 | 0 |
| d3d11 | 4 | 0 | 4 |
| dock | 16 | 0 | 16 |
| dxgi | 6 | 0 | 6 |
| dxmt | 41 | 39 | 2 |
| fex | 48 | 18 | 30 |
| ntdll | 2 | 1 | 1 |
| nvapi | 4 | 0 | 4 |
| wine | 82 | 62 | 20 |
| winemetal | 30 | 30 | 0 |
| wineserver | 3 | 3 | 0 |
| wow64 | 1 | 0 | 1 |

Total 246, invoked 164. Workflow overlays replayed in order on the pins: 147 run, 0 failed.
FEX overlays: all 17 applied; cpuid-index and teb-tsd report the fix is already in the pin.
Not replayed: patches applied by `build/moltenvk-ios`, `build/vkd3d-msl`, `tools/build-dxcompiler.sh`.

## Invoked overlays (caller:line)

- `patch-chain.py` — build-ipa.yml:705
- `patch-wine-guest-log.py` — build-ipa.yml:2047
- `patch-wine-guest-log-tag.py` — build-ipa.yml:2054
- `patch-wine-guest-log-service.py` — build-ipa.yml:2061
- `patch-wine-guest-log-renpy.py` — build-ipa.yml:2068
- `patch-wine-guest-log-trace.py` — build-ipa.yml:2075
- `patch-wine-guest-log-redact.py` — build-ipa.yml:2082
- `patch-wine-guest-log-secrets.py` — build-ipa.yml:2090
- `patch-wine-guest-log-ring.py` — build-ipa.yml:2097
- `patch-wine-file-trace.py` — build-ipa.yml:2103
- `patch-wine-file-census.py` — build-ipa.yml:2110
- `patch-wine-globalroot.py` — build-ipa.yml:2120
- `patch-wine-gl-null-sync.py` — build-ipa.yml:2129
- `patch-wine-app-local-dll.py` — build-ipa.yml:2136
- `patch-wine-file-info-fstat.py` — build-ipa.yml:2141
- `patch-wine-hide-host-version-plist.py` — build-ipa.yml:2148
- `patch-wine-dir-storm.py` — build-ipa.yml:2155
- `patch-wine-file-xattr-one-list.py` — build-ipa.yml:2163
- `patch-trace.py` — build-ipa.yml:2300
- `patch-wine-dns-trace.py` — build-ipa.yml:2435
- `patch-wine-dns-refuse-crash.py` — build-ipa.yml:2442
- `patch-wine-d3dx9-volume-resource.py` — build-ipa.yml:2447
- `patch-wine-xaudio2-callbacks.py` — build-ipa.yml:2454
- `patch-wine-vkd3d-point-ident.py` — build-ipa.yml:2461
- `patch-wine-vkd3d-register-target.py` — build-ipa.yml:2468
- `patch-wine-vkd3d-keyword-names.py` — build-ipa.yml:2475
- `patch-wine-d3dx-hresult.py` — build-ipa.yml:2483
- `patch-wine-d3dcompile-diag.py` — build-ipa.yml:2490
- `patch-wine-vkd3d-hlsl-fail-dump.py` — build-ipa.yml:2497
- `patch-wine-vkd3d-half-arithmetic.py` — build-ipa.yml:2498
- `patch-wine-vkd3d-loop-fallback.py` — build-ipa.yml:2506
- `patch-wine-rpc-np-diag.py` — build-ipa.yml:2525
- `patch-wine-cpu-error-diag.py` — build-ipa.yml:2531
- `patch-wine-msgbox-timeout.py` — build-ipa.yml:2538
- `patch-wine-wintrust-diag.py` — build-ipa.yml:2543
- `patch-wine-wintrust-root-pin.py` — build-ipa.yml:2548
- `patch-wine-mf-session-keep-node.py` — build-ipa.yml:2555
- `patch-wine-wmreader-compressed-streams.py` — build-ipa.yml:2562
- `patch-wine-mfplat-d3d9-discard-copy.py` — build-ipa.yml:2568
- `patch-ntdll-unix-dbg-write-hook.py` — build-ipa.yml:2601
- `patch-wine-waiter-read.py` — build-ipa.yml:2604
- `patch-wine-lock-orphan.py` — build-ipa.yml:2612
- `patch-wine-lock-orphan-default.py` — build-ipa.yml:2619
- `patch-wine-orphan-safe-read.py` — build-ipa.yml:2625
- `patch-wine-yield-mode.py` — build-ipa.yml:2631
- `patch-wine-sleep-kernel-apc.py` — build-ipa.yml:2637
- `patch-wine-overlapped-system-apc.py` — build-ipa.yml:2646
- `patch-wine-woa-recheck.py` — build-ipa.yml:2653
- `patch-wine-woa-wake-order.py` — build-ipa.yml:2664
- `patch-wine-avail-phys.py` — build-ipa.yml:2672
- `patch-wine-iokit-string.py` — build-ipa.yml:2676
- `patch-wine-vulkan-wow64.py` — build-ipa.yml:2702
- `patch-wine-thread-qos.py` — build-ipa.yml:2786
- `patch-wineserver-async-cancel.py` — build-ipa.yml:2795
- `patch-wineserver-proc-log.py` — build-ipa.yml:2801
- `patch-wineserver-object-open-trace.py` — build-ipa.yml:2807
- `patch-wine-vulkan-suboptimal.py` — build-ipa.yml:3056
- `patch-wine-vulkan-frame-ring.py` — build-ipa.yml:3068
- `patch-wine-vulkan-fps-cap.py` — build-ipa.yml:3080
- `patch-wine-enumfonts-facename.py` — build-ipa.yml:3088
- `patch-fex-ios-probes.py` — build-ipa.yml:3271
- `patch-dxmt-metal-atomics.py` — build-ipa.yml:3438
- `patch-dxmt-frame-limits.py` — build-ipa.yml:3488
- `patch-dxmt-framegen.py` — build-ipa.yml:3493
- `patch-dxmt-gpu-fault-info.py` — build-ipa.yml:3497
- `patch-dxmt-b2t-aspect.py` — build-ipa.yml:3500
- `patch-dxmt-dxil-tess.py` — build-ipa.yml:3506
- `patch-dxmt-cb-short.py` — build-ipa.yml:3514
- `patch-dxmt-idx-align.py` — build-ipa.yml:3519
- `patch-dxmt-vfetch-bounds.py` — build-ipa.yml:3524
- `patch-dxmt-vb-align.py` — build-ipa.yml:3529
- `patch-dxmt-context-state-swap.py` — build-ipa.yml:3534
- `patch-dxmt-copy-structure-count.py` — build-ipa.yml:3539
- `patch-dxmt-buffer-rtv.py` — build-ipa.yml:3545
- `patch-dxmt-srv-getdesc-mips.py` — build-ipa.yml:3551
- `patch-dxmt-gsts-marshal.py` — build-ipa.yml:3557
- `patch-dxmt-d3d9-custom-driver.py` — build-ipa.yml:3562
- `patch-dxmt-layer-format.py` — build-ipa.yml:3574
- `patch-dxmt-wsi-tiny-fullscreen.py` — build-ipa.yml:3586
- `patch-dxmt-fullscreen-extent.py` — build-ipa.yml:3598
- `patch-dxmt-d9-ib-range.py` — build-ipa.yml:3610
- `patch-dxmt-d9-vb-range.py` — build-ipa.yml:3625
- `patch-dxmt-d3d9-query-park.py` — build-ipa.yml:3631
- `patch-dxmt-d9-texfmt-log.py` — build-ipa.yml:3637
- `patch-dxmt-d9-query-stuck.py` — build-ipa.yml:3643
- `patch-dxmt-d11-query-stuck.py` — build-ipa.yml:3649
- `patch-dxmt-d11-query-park.py` — build-ipa.yml:3656
- `patch-dxmt-d9-sm3-vs-interface.py` — build-ipa.yml:3668
- `patch-dxmt-d9-lock-stats.py` — build-ipa.yml:3674
- `patch-dxmt-tess-pso-failed.py` — build-ipa.yml:3686
- `patch-dxmt-d11-graphics-pso-failed.py` — build-ipa.yml:3694
- `patch-dxmt-update-subresource-staging.py` — build-ipa.yml:3701
- `patch-dxmt-d11-swapchain-rotation.py` — build-ipa.yml:3707
- `patch-dxmt-x64-swapchain-entry.py` — build-ipa.yml:3710
- `patch-dxmt-texture-limit.py` — build-ipa.yml:3717
- `patch-dxmt-internal-texture-limit.py` — build-ipa.yml:3718
- `patch-dxmt-view-private-ref.py` — build-ipa.yml:3724
- `patch-dxmt-lsfg.py` — build-ipa.yml:3745
- `patch-dxmt-frames-made.py` — build-ipa.yml:3752
- `patch-dxmt-d3d11-fault-info.py` — build-ipa.yml:3764
- `patch-airconv-sm50-lean.py` — build-ipa.yml:3861
- `patch-winemetal-layout.py` — build-ipa.yml:3871
- `patch-winemetal-ios-shared-texture.py` — build-ipa.yml:3874
- `patch-winemetal-ram-cap.py` — build-ipa.yml:3881
- `patch-airconv-float-experiments.py` — build-ipa.yml:3889
- `patch-airconv-ld-bounds.py` — build-ipa.yml:3896
- `patch-airconv-uav-store-bounds.py` — build-ipa.yml:3901
- `patch-winemetal-lum-probe.py` — build-ipa.yml:3908
- `patch-winemetal-readback-census.py` — build-ipa.yml:3914
- `patch-winemetal-probe-safe-read.py` — build-ipa.yml:3921
- `patch-winemetal-sampler-reduction.py` — build-ipa.yml:3927
- `patch-winemetal-pso-warm.py` — build-ipa.yml:3936
- `patch-winemetal-sc-native.py` — build-ipa.yml:3945
- `patch-winemetal-null-fragment.py` — build-ipa.yml:3955
- `patch-winemetal-mtl-tex-fail.py` — build-ipa.yml:3962
- `patch-winemetal-gpu-error-info.py` — build-ipa.yml:3969
- `patch-winemetal-gpu-span.py` — build-ipa.yml:3977
- `patch-airconv-gow-experiments.py` — build-ipa.yml:3988
- `patch-airconv-gs-input-siv.py` — build-ipa.yml:4001
- `patch-airconv-dec3n.py` — build-ipa.yml:4013
- `patch-airconv-d9-psize-topology.py` — build-ipa.yml:4026
- `patch-airconv-gs-instance-id.py` — build-ipa.yml:4037
- `patch-winemetal-gpu-trace.py` — build-ipa.yml:4045
- `patch-winemetal-gpu-stall.py` — build-ipa.yml:4051
- `patch-winemetal-ctl-gpu-time-wow64.py` — build-ipa.yml:4056
- `patch-winemetal-rp-lean.py` — build-ipa.yml:4063
- `patch-winemetal-fps-cap.py` — build-ipa.yml:4069
- `patch-winemetal-frame-ring.py` — build-ipa.yml:4075
- `patch-winemetal-gl-present.py` — build-ipa.yml:4086
- `patch-winemetal-rp-store.py` — build-ipa.yml:4096
- `patch-winemetal-heap-untracked.py` — build-ipa.yml:4102
- `patch-winemetal-cache-spi-weak.py` — build-ipa.yml:4114
- `patch-winemetal-framegen-ios26.py` — build-ipa.yml:4119
- `patch-winemetal-framegen-live.py` — build-ipa.yml:4131
- `patch-winemetal-pause-inactive.py` — build-ipa.yml:4142
- `patch-winemetal-present-fx.py` — build-ipa.yml:4155
- `patch-winemetal-lsfg-pacing.py` — build-ipa.yml:4161
- `patch-winemetal-vt-interp.py` — build-ipa.yml:4234
- `patch-winemetal-frames-made.py` — build-ipa.yml:4245
- `patch-wine-x64-machine.py` — build-ipa.yml:4255
- `patch-wine-veh-add-log.py` — build-ipa.yml:4264
- `patch-wine-veh-next-handler.py` — build-ipa.yml:4274
- `patch-wine-msvcrt-initdiag.py` — build-ipa.yml:4282
- `patch-wine-heap-exec-flush.py` — build-ipa.yml:4291
- `patch-wine-loader-import-diag.py` — build-ipa.yml:4298
- `patch-wine-loader-import-appdir.py` — build-ipa.yml:4302
- `patch-wine-dinput-cdecl-callbacks.py` — build-ipa.yml:4308
- `patch-fex-ios-cpuid-index.py` — build-xtajit-wow64.sh:45
- `patch-fex-ios-teb-tsd.py` — build-xtajit-wow64.sh:46
- `patch-fex-ios-wow-threads-ctor.py` — build-xtajit-wow64.sh:48
- `patch-fex-ios-op82-alias.py` — build-xtajit-wow64.sh:49
- `patch-fex-ios-thread-init-nomem.py` — build-xtajit-wow64.sh:50
- `patch-fex-ios-wow-smc-log.py` — build-xtajit-wow64.sh:51
- `patch-fex-ios-inval-null-thread.py` — build-xtajit-wow64.sh:53
- `patch-fex-ios-section-skip.py` — build-xtajit-wow64.sh:55
- `patch-fex-ios-processorid.py` — build-xtajit-wow64.sh:57
- `patch-fex-ios-moffs-rip.py` — build-xtajit-wow64.sh:59
- `patch-fex-ios-cpuid-classic.py` — build-xtajit-wow64.sh:61
- `patch-fex-ios-split-lock.py` — build-xtajit-wow64.sh:64
- `patch-fex-ios-wow-recursive-tcm.py` — build-xtajit-wow64.sh:67
- `patch-fex-ios-pool-alloc-null.py` — build-xtajit-wow64.sh:70
- `patch-fex-ios-dep-promote-stale.py` — build-xtajit-wow64.sh:72
- `patch-fex-ios-repne-bit-ops.py` — build-xtajit-wow64.sh:74
- `patch-fex-ios-smc-guestprot.py` — build-xtajit-wow64.sh:76

## Not invoked by this edition

- `patch-d3d11-src-all-arch.py`
- `patch-d3d11-src-lsfg-bridge.py`
- `patch-d3d11-src-metallib.py`
- `patch-d3d11-src-small-rings.py`
- `patch-dock-ceg-already-prepared.py`
- `patch-dock-ceg-retry.py`
- `patch-dock-ceg-scm-restart.py`
- `patch-dock-ceg-service-restart.py`
- `patch-dock-ceg-service-start.py`
- `patch-dock-game-scm.py`
- `patch-dock-install-dir-events.py`
- `patch-dock-keep-alive-tree.py`
- `patch-dock-keep-alive.py`
- `patch-dock-licence-ask.py`
- `patch-dock-licence-wait.py`
- `patch-dock-registry-create.py`
- `patch-dock-registry-events.py`
- `patch-dock-steam-readback.py`
- `patch-dock-steam-views.py`
- `patch-dock-user-args.py`
- `patch-dxgi-budget-events.py`
- `patch-dxgi-composition.py`
- `patch-dxgi-factory7.py`
- `patch-dxgi-modes-any-bpp.py`
- `patch-dxgi-umd-version.py`
- `patch-dxgi-x64-entry.py`
- `patch-dxmt-bc-half.py`
- `patch-dxmt-nvapi.py`
- `patch-fex-ios-alias-capacity.py`
- `patch-fex-ios-alias-full-quiet.py`
- `patch-fex-ios-alias-retire-jit.py`
- `patch-fex-ios-alias-xlate-bounds.py`
- `patch-fex-ios-allocwatch-clear.py`
- `patch-fex-ios-avx.py`
- `patch-fex-ios-branch-history.py`
- `patch-fex-ios-callret-8mb.py`
- `patch-fex-ios-callret-elide.py`
- `patch-fex-ios-callret-lean.py`
- `patch-fex-ios-callret-small.py`
- `patch-fex-ios-ec-bitmap-cache.py`
- `patch-fex-ios-ec-exit-lean.py`
- `patch-fex-ios-ec-exit-pool.py`
- `patch-fex-ios-ec-ret-direct.py`
- `patch-fex-ios-ec-ret.py`
- `patch-fex-ios-ec-teardown-ctx.py`
- `patch-fex-ios-exec-recheck.py`
- `patch-fex-ios-exit-runaway.py`
- `patch-fex-ios-intervals-reentry.py`
- `patch-fex-ios-ircap-tls.py`
- `patch-fex-ios-launcher-smc.py`
- `patch-fex-ios-lookup-cache-nomem.py`
- `patch-fex-ios-mapview-selfshared.py`
- `patch-fex-ios-mono-bp-unlocked-miss.py`
- `patch-fex-ios-notify-nocpuarea.py`
- `patch-fex-ios-process-term.py`
- `patch-fex-ios-rpmalloc-span8.py`
- `patch-fex-ios-smc-store-fastpath.py`
- `patch-fex-ios-threadterm-clear-area.py`
- `patch-ntdll-rtcs-null-area.py`
- `patch-nvapi-driver-version.py`
- `patch-nvapi-gpu-info.py`
- `patch-nvapi-strings.py`
- `patch-nvapi-trace.py`
- `patch-wine-combase-implicit-mta.py`
- `patch-wine-d2d1-dc-readback.py`
- `patch-wine-dcomp-null.py`
- `patch-wine-dxdiagn-directshow.py`
- `patch-wine-kernel32-usd-direct.py`
- `patch-wine-kernelbase-fibertrace.py`
- `patch-wine-mfasfsrcsnk-winedmo.py`
- `patch-wine-msvcrt-datasync.py`
- `patch-wine-ntdll-cxx-diag.py`
- `patch-wine-ntdll-rtcs-area.py`
- `patch-wine-ntdll-sync.py`
- `patch-wine-ntdll-xsec.py`
- `patch-wine-sechost-notify.py`
- `patch-wine-setupapi-devinst-lock.py`
- `patch-wine-shell32-navpane-null.py`
- `patch-wine-ucrtbase-x64-math.py`
- `patch-wine-wgi-host-pads.py`
- `patch-wine-wow64-token-null-sid.py`
- `patch-wine-xinput-vibration.py`
- `patch-wine-zero-mitigation-diag.py`
- `patch-wow64-token-null-sid.py`

## Host checks (dxmt, fex, moltenvk, wine groups): 30 fail, identical on base 3ae0eb63

| cause | checks |
|---|---|
| pass with the 7a93306d workflow, so caused by this edition's workflow edits | check-dxmt-buffer-rtv, check-dxmt-copy-structure-count, check-dxmt-d11-graphics-pso-failed, check-dxmt-d11-swapchain-rotation, check-dxmt-d9-ib-range, check-dxmt-d9-vb-range, check-dxmt-fresh, check-dxmt-layer-format, check-dxmt-srv-getdesc, check-dxmt-tess-pso-failed, check-dxmt-texture-limit, check-dxmt-update-subresource-staging, check-dxmt-view-private-ref, check-fex-ec-exit-pool, check-wine-mf-patches, check-wineserver-async-cancel |
| need FEX commit 3bec2ac4, which could not be fetched | check-fex-alias-xlate-bounds, check-fex-callret-elide, check-fex-callret-small, check-fex-ec-bitmap-cache, check-fex-ec-exit-lean, check-fex-ec-ret, check-fex-ec-ret-direct |
| need `xcrun` (macOS) | check-fex-zero-file, check-wine-exit-code, check-wine-mono |
| host compiler rejects the harness | check-fex-sha-off, check-wineserver-fatal |
| not diagnosed | check-fex-wow-threads-ctor, check-moltenvk-patched |
