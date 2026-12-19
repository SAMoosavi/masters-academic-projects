#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <winioctl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* IOCTL code shared with the kernel driver:
   DeviceType = FILE_DEVICE_UNKNOWN (0x22), Function = 0x800, METHOD_BUFFERED (0), FILE_ANY_ACCESS (0) */
#define IOCTL_GET_PROC_HANDLE \
    CTL_CODE(FILE_DEVICE_UNKNOWN, 0x800, METHOD_BUFFERED, FILE_ANY_ACCESS)

static void print_last_error(const char *where) {
    DWORD e = GetLastError();
    char msg[256] = "";
    FormatMessageA(FORMAT_MESSAGE_FROM_SYSTEM | FORMAT_MESSAGE_IGNORE_INSERTS,
                   NULL, e, 0, msg, sizeof(msg), NULL);
    if (strlen(msg) > 1) msg[strcspn(msg, "\r\n")] = 0;
    printf("    %s: GetLastError() = %lu (0x%lx) %s\n", where, e, e, msg);
}

static void disable_se_debug(void) {
    HANDLE tok;
    LUID luid;
    TOKEN_PRIVILEGES tp;
    if (!OpenProcessToken(GetCurrentProcess(), TOKEN_ADJUST_PRIVILEGES | TOKEN_QUERY, &tok))
        return;
    if (LookupPrivilegeValueA(NULL, SE_DEBUG_NAME, &luid)) {
        tp.PrivilegeCount = 1;
        tp.Privileges[0].Luid = luid;
        tp.Privileges[0].Attributes = 0;
        if (AdjustTokenPrivileges(tok, FALSE, &tp, sizeof(tp), NULL, NULL) && GetLastError() == ERROR_SUCCESS)
            printf("[user] SeDebugPrivilege disabled (simulating an ordinary user-level process)\n");
    }
    CloseHandle(tok);
}

int main(int argc, char **argv) {
    DWORD pid = (argc > 1) ? (DWORD)strtoul(argv[1], NULL, 0) : 4;
    printf("=== Bonus 5-6: user-mode handle request (PID %lu) ===\n", pid);
    disable_se_debug();

    SetLastError(0);
    HANDLE h = OpenProcess(PROCESS_ALL_ACCESS, FALSE, pid);
    printf("[user] OpenProcess(PROCESS_ALL_ACCESS, FALSE, %lu) -> %p\n", pid, h);
    if (h == NULL)
        print_last_error("OpenProcess denied");
    else {
        printf("[user] direct OpenProcess unexpectedly succeeded\n");
        CloseHandle(h);
    }

    HANDLE dev = CreateFileA("\\\\.\\LabPidLookup", GENERIC_READ | GENERIC_WRITE,
                             0, NULL, OPEN_EXISTING, 0, NULL);
    printf("[user] CreateFileA(\\\\.\\LabPidLookup) -> %p\n", dev);
    if (dev == INVALID_HANDLE_VALUE) {
        print_last_error("CreateFileA device");
        return 1;
    }

    HANDLE out = (HANDLE)0;
    DWORD bytes = 0;
    SetLastError(0);
    BOOL ok = DeviceIoControl(dev, IOCTL_GET_PROC_HANDLE, &pid, sizeof(pid),
                              &out, sizeof(out), &bytes, NULL);
    printf("[user] DeviceIoControl(IOCTL_GET_PROC_HANDLE) -> ok=%d err=%lu bytes=%lu\n",
           ok, GetLastError(), bytes);
    if (ok && out) {
        DWORD got_pid = GetProcessId(out);
        DWORD exit_code = 0;
        BOOL q = GetExitCodeProcess(out, &exit_code);
        printf("[user] driver returned HANDLE = 0x%llx; usable in user mode\n",
               (unsigned long long)(ULONG_PTR)out);
        printf("[user] GetProcessId(handle) = %lu (expected %lu), GetExitCodeProcess ok=%d\n",
               got_pid, pid, q);
        if (pid == 4)
            printf("[user] PID 4 is System; QueryFullProcessImageName is not needed\n");
        CloseHandle(out);
    } else {
        print_last_error("DeviceIoControl");
    }
    CloseHandle(dev);
    return 0;
}
