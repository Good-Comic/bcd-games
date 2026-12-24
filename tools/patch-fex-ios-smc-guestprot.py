#!/usr/bin/env python3
# PORT-ONLY SAMP-SMC-GUESTPROT (MAP: docs/samp-edition/ledger_maps/samp-smc-guestprot.md), FEX WoW64 module only.
# Ntdll keeps the emulator's write trap apart from the program's protection (build/ntdll-unix/virtual_ios.c, VPROT_SMCTRAP).
#   python3 tools/patch-fex-ios-smc-guestprot.py <FEX>
# Applied after the other overlays; all anchors are checked before any file is written.
import sys
from pathlib import Path

fex = Path(sys.argv[1])
MARK = 'smc-guestprot-v1'
texts = {}


def rep(name, old, new, count=1):
    s = texts.setdefault(name, (fex / name).read_text())
    if s.count(old) != count:
        sys.exit(f'smc-guestprot: anchor moved in {name} ({s.count(old)}x, want {count}): {old[:70]!r}')
    texts[name] = s.replace(old, new)


CPP = 'Source/Windows/Common/InvalidationTracker.cpp'
HDR = 'Source/Windows/Common/InvalidationTracker.h'
MOD = 'Source/Windows/WOW64/Module.cpp'

if MARK in (fex / HDR).read_text():
    print('smc-guestprot: already applied')
    sys.exit(0)

rep(HDR, '  FEXCore::HLE::ExecutableRangeInfo QueryExecutableRange(uint64_t Address);\n\nprivate:\n', f'''  FEXCore::HLE::ExecutableRangeInfo QueryExecutableRange(uint64_t Address);

  // {MARK}: the unit of write protection. The WoW64 module runs on 16 KB host pages; the guest has 4 KB pages.
#if !defined(ARCHITECTURE_arm64ec)
  static constexpr uint64_t SMCPageSize = 0x4000;
  // Blocks from this guest page must check their own code: it is hot, or a write trap cannot be used on its host page.
  bool NeedsCodeValidation(uint64_t Address);
#else
  static constexpr uint64_t SMCPageSize = FEXCore::Utils::FEX_PAGE_SIZE;
#endif

private:
#if !defined(ARCHITECTURE_arm64ec)
  // True if the host page also holds guest-writable memory that is not code: trapping it would fault plain data stores.
  // NOTE: IntervalsLock must be held.
  bool IsDataSharingHostPageLocked(uint64_t Address);
  // Drop the translations and the traps of the host pages covering the range, if they hold writable code.
  void ReleaseHostPages(uint64_t Address, uint64_t Size);
  // Remove the trap; the protection the program asked for is not touched.
  static void Untrap(uint64_t Address, uint64_t Size);
#endif
''')

rep(CPP, '''void InvalidationTracker::HandleMemoryProtectionNotification(uint64_t Address, uint64_t Size, ULONG Prot) {
''', '''#if !defined(ARCHITECTURE_arm64ec)
// smc-guestprot: private NtProtectVirtualMemory requests, served by ntdll's unix side.
static constexpr ULONG PageSMCTrap = 0x00100000;
static constexpr ULONG PageSMCUntrap = 0x00200000;

static bool SetSMCProtection(uint64_t Address, uint64_t Size, ULONG Request) {
  void* TmpAddress = reinterpret_cast<void*>(Address);
  SIZE_T TmpSize = static_cast<SIZE_T>(Size);
  ULONG TmpProt;
  return !NtProtectVirtualMemory(NtCurrentProcess(), &TmpAddress, &TmpSize, Request, &TmpProt);
}

void InvalidationTracker::Untrap(uint64_t Address, uint64_t Size) {
  SetSMCProtection(Address, Size, PageSMCUntrap);
}

bool InvalidationTracker::IsDataSharingHostPageLocked(uint64_t Address) {
  const uint64_t Base = Address & ~(SMCPageSize - 1);
  for (uint64_t Page = Base; Page < Base + SMCPageSize; Page += FEXCore::Utils::FEX_PAGE_SIZE) {
    if (RWXIntervals.Query(Page).Enclosed) {
      continue;
    }
    MEMORY_BASIC_INFORMATION Info;
    if (VirtualQuery(reinterpret_cast<LPCVOID>(Page), &Info, sizeof(Info)) && Info.State == MEM_COMMIT && !(Info.Protect & PAGE_GUARD) &&
        ProtIsWritable(Info.Protect)) {
      return true;
    }
  }
  return false;
}

bool InvalidationTracker::NeedsCodeValidation(uint64_t Address) {
  if (IsHotSMCPage(Address)) {
    return true;
  }
  std::shared_lock Lock(IntervalsLock);
  return !SMCDetectionDisabled && RWXIntervals.Query(Address).Enclosed && IsDataSharingHostPageLocked(Address);
}

void InvalidationTracker::ReleaseHostPages(uint64_t Address, uint64_t Size) {
  if (!Size || Address + Size < Address) {
    return;
  }
  const uint64_t Begin = Address & ~(SMCPageSize - 1);
  const uint64_t End = (Address + Size + SMCPageSize - 1) & ~(SMCPageSize - 1);
  {
    std::shared_lock Lock(IntervalsLock);
    if (!RWXIntervals.Intersect({Begin, End})) {
      return;
    }
  }
  std::scoped_lock CodeLock(CTX.GetCodeInvalidationMutex());
  InvalidateIntervalInternalLocked(Begin, End - Begin);
  Untrap(Begin, End - Begin);
}
#endif

void InvalidationTracker::HandleMemoryProtectionNotification(uint64_t Address, uint64_t Size, ULONG Prot) {
''')

# Before the lists change: a neighbour that turns writable (or stops being so) re-opens the decision for the host page.
rep(CPP, '''  const bool NeedsInvalidate = [&]() {
    std::unique_lock Lock(IntervalsLock);
''', '''#if !defined(ARCHITECTURE_arm64ec)
  ReleaseHostPages(AlignedBase, AlignedSize);
#endif

  const bool NeedsInvalidate = [&]() {
    std::unique_lock Lock(IntervalsLock);
''')

# Executable but no longer writable: forget that the range was writable code (a write there is an access violation).
rep(CPP, '''    const bool EagerDEP = DEPDisabled && !GuestBase;''', '''    const bool EagerDEP = DEPDisabled && !GuestBase;
    if (!ProtIsWritable(Prot) && ProtHasExec(Prot)) {
      RWXIntervals.Remove(ProtInterval);
    }''')

# DEP switched back on: lift traps without rewriting the program's protection.
rep(CPP, '''        NtProtectVirtualMemory(NtCurrentProcess(), &TmpAddress, &TmpSize, PAGE_READWRITE, &TmpProt);
      }
#endif''', '''        (void)TmpProt;
        Untrap(reinterpret_cast<uint64_t>(TmpAddress), TmpSize);
      }
#endif''')

# Decommit/release: the neighbour of writable code is gone.
rep(CPP, '''  InvalidateIntervalInternal(AlignedBase, AlignedSize);

  if (Free) {''', '''  InvalidateIntervalInternal(AlignedBase, AlignedSize);
#if !defined(ARCHITECTURE_arm64ec)
  if (Free && Address) {
    ReleaseHostPages(AlignedBase, AlignedSize);
  }
#endif

  if (Free) {''')

rep(CPP, '''                                                   bool* HotPage) {
  const auto [NeedsInvalidate, UntrapProt]''', '''                                                   bool* HotPage) {
#if !defined(ARCHITECTURE_arm64ec)
  const uint64_t HostPage = FaultAddress & ~(SMCPageSize - 1);
  {
    std::shared_lock Lock(IntervalsLock);
    if (!RWXIntervals.Intersect({HostPage, HostPage + SMCPageSize})) {
      return false;
    }
  }
  // The program's own protection decides: a page it cannot write is a real access violation.
  MEMORY_BASIC_INFORMATION Info;
  if (!VirtualQuery(reinterpret_cast<LPCVOID>(FaultAddress), &Info, sizeof(Info)) || Info.State != MEM_COMMIT ||
      (Info.Protect & PAGE_GUARD) || !ProtIsWritable(Info.Protect)) {
    return false;
  }
  if (IsHotSMCPage(FaultAddress)) {
    Untrap(HostPage, SMCPageSize);
    if (HotPage) {
      *HotPage = true;
    }
    return true;
  }
  if (CountSMCWriteFault(HostPage)) {
    static std::atomic<uint32_t> HotLogCount {0};
    if (HotLogCount.fetch_add(1, std::memory_order_relaxed) < 16) {
      LogMan::Msg::EFmt("[smc-hot] host page {:#x} took {} write faults within a second: its blocks validate their code", HostPage,
                        HotPageThreshold);
    }
  }
  {
    // Invalidate, then untrap, with the compilation lock held so that no racing compile is lost.
    std::scoped_lock Lock(CTX.GetCodeInvalidationMutex());
    InvalidateIntervalInternalLocked(HostPage, SMCPageSize);
    Untrap(HostPage, SMCPageSize);
  }
  DetectMonoBackpatcherBlock(Thread, HostPc);
  return true;
#else
  const auto [NeedsInvalidate, UntrapProt]''')

rep(CPP, '''    DetectMonoBackpatcherBlock(Thread, HostPc);
    return true;
  }
  return false;
}
''', '''    DetectMonoBackpatcherBlock(Thread, HostPc);
    return true;
  }
  return false;
#endif
}
''')

# hot pages are whole host pages
rep(CPP, '''  const auto Page = Address & FEXCore::Utils::FEX_PAGE_MASK;
  for (uint32_t i = 0; i < Used; ++i) {''', '''  const auto Page = Address & ~(SMCPageSize - 1);
  for (uint32_t i = 0; i < Used; ++i) {''')
rep(CPP, 'HotFaults[(Page >> FEXCore::Utils::FEX_PAGE_SHIFT) % HotFaultSlots]', 'HotFaults[(Page / SMCPageSize) % HotFaultSlots]')

rep(CPP, '''      NtProtectVirtualMemory(NtCurrentProcess(), &TmpAddress, &TmpSize, GetUntrapProt(Address), &TmpProt);
    }
    Address += Query.Size;
  } while (Query.Size);''', '''#if !defined(ARCHITECTURE_arm64ec)
      (void)TmpProt;
      Untrap(reinterpret_cast<uint64_t>(TmpAddress), TmpSize);
#else
      NtProtectVirtualMemory(NtCurrentProcess(), &TmpAddress, &TmpSize, GetUntrapProt(Address), &TmpProt);
#endif
    }
    Address += Query.Size;
  } while (Query.Size);''')

rep(CPP, '''  const auto End = Address + Size;
  std::shared_lock Lock(IntervalsLock);

  if (SMCDetectionDisabled) {
    return false;
  }
''', '''  const auto End = Address + Size;
  std::shared_lock Lock(IntervalsLock);

  if (SMCDetectionDisabled) {
    return false;
  }

#if !defined(ARCHITECTURE_arm64ec)
  if (ForWriteLocked) {
    // NOTE: CodeInvalidationMutex is locked by the caller
    const uint64_t HostBegin = Address & ~(SMCPageSize - 1);
    const uint64_t HostEnd = (End + SMCPageSize - 1) & ~(SMCPageSize - 1);
    if (!Size || !RWXIntervals.Intersect({HostBegin, HostEnd})) {
      return false;
    }
    InvalidateIntervalInternalLocked(HostBegin, HostEnd - HostBegin);
    Untrap(HostBegin, HostEnd - HostBegin);
    return true;
  }
  bool Hit = false;
  for (uint64_t Page = Address & FEXCore::Utils::FEX_PAGE_MASK; Page < End; Page += FEXCore::Utils::FEX_PAGE_SIZE) {
    if (!RWXIntervals.Query(Page).Enclosed) {
      continue;
    }
    Hit = true;
    if (IsHotSMCPage(Page) || IsDataSharingHostPageLocked(Page)) {
      continue; // blocks from this page check their own code (NeedsCodeValidation)
    }
    if (!SetSMCProtection(Page, FEXCore::Utils::FEX_PAGE_SIZE, PageSMCTrap)) {
      static std::atomic<uint32_t> Failed {0};
      if (Failed.fetch_add(1, std::memory_order_relaxed) < 8) {
        LogMan::Msg::EFmt("[smc-guestprot] trap request failed for {:#x}: ntdll and xtajit are out of step", Page);
      }
      void* TmpAddress = reinterpret_cast<void*>(Page);
      SIZE_T TmpSize = FEXCore::Utils::FEX_PAGE_SIZE;
      ULONG TmpProt;
      NtProtectVirtualMemory(NtCurrentProcess(), &TmpAddress, &TmpSize, GetTrapProt(Page), &TmpProt);
    }
  }
  return Hit;
#endif
''')

rep(MOD, 'return InvalidationTracker->HotSMCPagesEnabled() && InvalidationTracker->IsHotSMCPage(GuestWindow::ToHost(Address));',
    f'return InvalidationTracker->NeedsCodeValidation(GuestWindow::ToHost(Address)); // {MARK}')
rep(MOD, 'CTX->IsAddressInCurrentBlock(Thread, GuestFaultAddress & FEXCore::Utils::FEX_PAGE_MASK, FEXCore::Utils::FEX_PAGE_SIZE)',
    'CTX->IsAddressInCurrentBlock(Thread, GuestFaultAddress & ~(FEX::Windows::InvalidationTracker::SMCPageSize - 1),\n'
    '                                         FEX::Windows::InvalidationTracker::SMCPageSize)')

for name, s in texts.items():
    (fex / name).write_text(s)
print('smc-guestprot: WoW64 write trap kept apart from the program\'s protection, 16 KB host pages handled')
