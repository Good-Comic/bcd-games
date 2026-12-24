/* sampcheck: does this Wine do what SA-MP and game mods ask of it? 32-bit. Run it on a working
 * PC and on the phone; every line that differs is a bug to fix. Writes sampcheck.txt. */
#include <windows.h>
#include <tlhelp32.h>
#include <stdio.h>
#include <string.h>

static FILE *out;
static void res(const char *name, int ok)
{
    DWORD e = GetLastError();
    printf("%s %s (err %lu)\n", ok ? "PASS" : "FAIL", name, ok ? 0 : e);
    if (out) { fprintf(out, "%s %s (err %lu)\n", ok ? "PASS" : "FAIL", name, ok ? 0 : e); fflush(out); }
    fflush(stdout);
}
/* clears the last error, so a FAIL that set none shows 0 and not an older test's code */
static void step(const char *s) { if (out) { fprintf(out, "... %s\n", s); fflush(out); } SetLastError(0); }
static void info(const char *fmt, unsigned long a, unsigned long b)
{
    DWORD e = GetLastError();
    if (out) { fprintf(out, "    "); fprintf(out, fmt, a, b); fprintf(out, " (err %lu)\n", e); fflush(out); }
    SetLastError(e);
}

static volatile LONG spins;
static DWORD WINAPI spinner(void *a) { for (;;) InterlockedIncrement(&spins); return 0; }

static BYTE *av_page;
static LONG CALLBACK veh(EXCEPTION_POINTERS *ep)
{
    DWORD old;
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_ACCESS_VIOLATION && av_page &&
        ep->ExceptionRecord->ExceptionInformation[1] == (ULONG_PTR)av_page) {
        VirtualProtect(av_page, 4096, PAGE_READWRITE, &old);
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_SINGLE_STEP) {
        ep->ContextRecord->Dr7 = 0;
        ep->ContextRecord->Dr0 = 0;
        spins = -12345;
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    return EXCEPTION_CONTINUE_SEARCH;
}
static __attribute__((noinline)) void bp_target(void) { __asm__ volatile("nop"); }

static BYTE *page(DWORD prot) { return VirtualAlloc(0, 4096, MEM_COMMIT | MEM_RESERVE, prot); }

static void local_tests(void)
{
    BYTE *p; DWORD old = 0, o2; int (*fn)(void); HANDLE t; LONG a, b; CONTEXT c; BOOL ok; SIZE_T n;

    step("protect, old value inside the range");
    p = page(PAGE_READWRITE);
    ok = VirtualProtect(p, 4096, PAGE_EXECUTE_READ, (DWORD *)(p + 64));
    res("protect_oldptr_inside", ok && *(DWORD *)(p + 64) == PAGE_READWRITE);

    step("protect, old value in another read-only page");
    ok = VirtualProtect(page(PAGE_READWRITE), 4096, PAGE_EXECUTE_READ, (DWORD *)(p + 128));
    info("old value stored=%lx want=%lx", *(DWORD *)(p + 128), PAGE_READWRITE);
    res(ok ? "protect_oldptr_readonly returns TRUE" : "protect_oldptr_readonly returns FALSE", 1);

    step("self-modifying code");
    p = page(PAGE_EXECUTE_READWRITE);
    memcpy(p, "\xB8\x01\x00\x00\x00\xC3", 6);
    fn = (int (*)(void))p;
    ok = fn() == 1; p[1] = 2; FlushInstructionCache(GetCurrentProcess(), p, 6);
    res("self_modifying_code", ok && fn() == 2);

    step("patch read-execute code with WriteProcessMemory");
    VirtualProtect(p, 4096, PAGE_EXECUTE_READ, &old);
    ok = WriteProcessMemory(GetCurrentProcess(), p + 1, "\x03", 1, &n);
    res("patch_rx_code", ok && fn() == 3);

    step("exception handler fixes a fault");
    AddVectoredExceptionHandler(1, veh);
    av_page = page(PAGE_READONLY);
    *(volatile BYTE *)av_page = 7;
    res("exception_handler_resume", av_page[0] == 7);

    step("suspend a running thread");
    t = CreateThread(0, 0, spinner, 0, 0, 0);
    Sleep(200);
    ok = SuspendThread(t) != (DWORD)-1;
    Sleep(50); a = spins; Sleep(200); b = spins;
    info("suspend ok=%lu counter moved by %lu", ok, (unsigned long)(b - a));
    res("suspend_really_stops", ok && a == b);
    SetLastError(0);
    memset(&c, 0, sizeof c); c.ContextFlags = CONTEXT_FULL;
    ok = GetThreadContext(t, &c);
    info("GetThreadContext=%lu Eip=%08lx", ok, c.Eip);
    res("get_thread_context", ok && c.Eip);
    TerminateThread(t, 0);

    step("hardware breakpoint");
    memset(&c, 0, sizeof c); c.ContextFlags = CONTEXT_DEBUG_REGISTERS;
    c.Dr0 = (DWORD)bp_target; c.Dr7 = 1; spins = 0;
    ok = SetThreadContext(GetCurrentThread(), &c);
    bp_target();
    info("SetThreadContext=%lu handler_ran=%lu", ok, spins == -12345);
    res("hardware_breakpoint", ok && spins == -12345);
    (void)o2;
}

static int has_module(DWORD pid, const char *name)
{
    HANDLE s = CreateToolhelp32Snapshot(TH32CS_SNAPMODULE, pid);
    MODULEENTRY32 m; int found = 0;
    if (s == INVALID_HANDLE_VALUE) return 0;
    m.dwSize = sizeof m;
    if (Module32First(s, &m)) do if (!lstrcmpiA(m.szModule, name)) found = 1; while (Module32Next(s, &m));
    CloseHandle(s);
    return found;
}

static void launcher_tests(void)
{
    char self[MAX_PATH], cl[MAX_PATH + 16], back[16] = {0};
    STARTUPINFOA si = { sizeof si }; PROCESS_INFORMATION pi;
    HANDLE ran, t; void *mem; SIZE_T n; DWORD code = 0, old; BOOL ok;

    ran = CreateEventA(0, TRUE, FALSE, "sampcheck_child_ran");
    GetModuleFileNameA(0, self, MAX_PATH);
    snprintf(cl, sizeof cl, "\"%s\" -c", self);
    step("start suspended");
    if (!CreateProcessA(self, cl, 0, 0, FALSE, CREATE_SUSPENDED, 0, 0, &si, &pi)) { res("create_suspended", 0); return; }
    res("create_suspended", WaitForSingleObject(ran, 1000) == WAIT_TIMEOUT);

    step("allocate and write in the other process");
    mem = VirtualAllocEx(pi.hProcess, 0, 4096, MEM_COMMIT | MEM_RESERVE, PAGE_EXECUTE_READWRITE);
    res("virtualallocex", mem != 0);
    res("writeprocessmemory", mem && WriteProcessMemory(pi.hProcess, mem, "version.dll", 12, &n));
    SetLastError(0);
    ok = mem && ReadProcessMemory(pi.hProcess, mem, back, 12, &n);
    info("ReadProcessMemory=%lu text_matches=%lu", ok, !strcmp(back, "version.dll"));
    res("readprocessmemory", ok && !strcmp(back, "version.dll"));
    res("virtualprotectex", mem && VirtualProtectEx(pi.hProcess, mem, 4096, PAGE_EXECUTE_READWRITE, &old));
    res("flushinstructioncache_other", mem && FlushInstructionCache(pi.hProcess, mem, 12));

    step("remote LoadLibrary");
    t = CreateRemoteThread(pi.hProcess, 0, 0, (LPTHREAD_START_ROUTINE)
                           GetProcAddress(GetModuleHandleA("kernel32"), "LoadLibraryA"), mem, 0, 0);
    res("createremotethread", t != 0);
    code = t ? WaitForSingleObject(t, 30000) : WAIT_FAILED;
    info("wait=%08lx thread=%lu", code, t != 0);
    ok = t && code == WAIT_OBJECT_0;
    code = 0;
    res("remote_thread_finishes", ok);
    res("remote_dll_loaded", ok && GetExitCodeThread(t, &code) && code);
    res("module_list_shows_dll", has_module(pi.dwProcessId, "version.dll"));

    step("resume");
    res("resumethread", ResumeThread(pi.hThread) == 1);
    res("child_runs_after_resume", WaitForSingleObject(ran, 30000) == WAIT_OBJECT_0);
    TerminateProcess(pi.hProcess, 0);
}

int main(int argc, char **argv)
{
    if (argc > 1 && !strcmp(argv[1], "-c")) {
        HANDLE ran = OpenEventA(EVENT_MODIFY_STATE, FALSE, "sampcheck_child_ran");
        if (ran) SetEvent(ran);
        Sleep(60000);
        return 0;
    }
    out = fopen("sampcheck.txt", "w");
    launcher_tests();
    local_tests();
    step("done");
    MessageBoxA(0, "Finished. Results are in sampcheck.txt", "sampcheck", MB_OK);
    return 0;
}
