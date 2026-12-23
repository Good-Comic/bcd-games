// PORT-ONLY STRIP-D3D12-UNIX
// The SA-MP edition ships no Direct3D 12. These two symbols stay so that
// winemetal_unix.c and ContentView.swift still link.

int madeira_ir_convert(void *args)
{
    (void)args;
    return (int)0xC0000002; // STATUS_NOT_IMPLEMENTED
}

int madeira_d3d12_canary_run_log(const char *fixture_dir, const char *dylib_path,
                                 void (*sink)(const char *),
                                 const char *log_path, const char *build_id)
{
    (void)fixture_dir; (void)dylib_path; (void)sink;
    (void)log_path; (void)build_id;
    return 1;
}
