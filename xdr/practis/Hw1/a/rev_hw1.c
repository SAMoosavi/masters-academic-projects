#include <windows.h>
#include <stdio.h>

#define INFO_PATH "C:\\Users\\Public\\process_info.txt"

int main(void)
{
    DWORD pid = GetCurrentProcessId();
    DWORD tid = GetCurrentThreadId();

    HANDLE heap = GetProcessHeap();

    void* buffer = HeapAlloc(heap, 0, 128);

    if (buffer != NULL) {
        ZeroMemory(buffer, 128);
        HeapFree(heap, 0, buffer);
    }

    HANDLE event = CreateEventW(NULL, FALSE, FALSE, NULL);

    if (event != NULL) {
        SetEvent(event);
        WaitForSingleObject(event, 10);
        CloseHandle(event);
    }

    /* --- added: persist PID/TID so WinDbg can cross-check UniqueProcessId --- */
    {
        char line[128];
        int len = wsprintfA(line, "PID: %lu\r\nTID: %lu\r\n",
                            (unsigned long)pid, (unsigned long)tid);
        DWORD written = 0;
        HANDLE file = CreateFileA(INFO_PATH, GENERIC_WRITE, FILE_SHARE_READ, NULL,
                                  CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);

        if (file == INVALID_HANDLE_VALUE) {
            printf("CreateFile failed: %lu\n", GetLastError());
        } else {
            if (!WriteFile(file, line, (DWORD)len, &written, NULL))
                printf("WriteFile failed: %lu\n", GetLastError());
            CloseHandle(file);
        }
    }

    printf("PID: %lu\n", pid);
    printf("TID: %lu\n", tid);

    return 0;
}
