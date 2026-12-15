/*
 * ui_probe.c – automatiserat gränssnittstest för NorthDetect Loaders referensprogram.
 *
 * Testet startar ett referensprogram (byggt med build_loader.py --reference:
 * samma fönster som programmet, men ingen shellcode och ingen lasttråd) och
 * läser av det genom Win32: titel, menyrad, statusrad, kommandon,
 * snabbtangenter, ikon, layout och skala med skärmens DPI.
 *
 * Testet vägrar att starta ett program som innehåller demolastens bytes.
 *
 *   ui_probe.exe <program.exe> <notes|sheet|calc>
 *
 * En rad per kontroll: PASS, FAIL med vad som skilde sig, eller SKIP när
 * miljön inte kan göra kontrollen (ingen interaktiv skrivbordssession, inget
 * Urklipp). Slutkoden är antalet underkända kontroller.
 */
#ifndef UNICODE
#define UNICODE
#define _UNICODE
#endif
#define _WIN32_WINNT 0x0601
#include <windows.h>
#include <commctrl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* Samma kommandonummer som i src/decoy_loader.c. */
#define ID_FILE_NEW 100
#define ID_EDIT_COPY 104
#define ID_EDIT_SELECT_ALL 107
#define ID_VIEW_STATUS 108
#define ID_HELP_ABOUT 109

/* Kalkylatorns knappar, i den ordningen de står i fönstret. */
enum { KEY_C, KEY_CE, KEY_BACK, KEY_DIV, KEY_7, KEY_8, KEY_9, KEY_MUL, KEY_4, KEY_5, KEY_6, KEY_SUB,
       KEY_1, KEY_2, KEY_3, KEY_ADD, KEY_NEG, KEY_0, KEY_COMMA, KEY_EQ, KEY_COUNT };
static const wchar_t *const KEY_LABELS[KEY_COUNT] = {
    L"C", L"CE", L"←", L"÷", L"7", L"8", L"9", L"×", L"4", L"5", L"6", L"−",
    L"1", L"2", L"3", L"+", L"±", L"0", L",", L"=",
};

#define TIMEOUT_MS 10000

typedef struct {
    const wchar_t *name;
    const wchar_t *title;
    const wchar_t *content_class;
    const wchar_t *status_start;
    const wchar_t *menus; /* menyernas namn med | emellan */
    int width; /* fönstrets bredd vid 96 DPI */
} Skin;

static const Skin SKINS[] = {
    { L"notes", L"Anteckningar", L"RICHEDIT50W", L"Rad 1, Kolumn 1",
      L"Arkiv|Redigera|Visa|Hjälp", 760 },
    { L"sheet", L"Tabell1 – Kalkylark", L"SysListView32", L"Rad 1 av 8",
      L"Arkiv|Redigera|Visa|Hjälp", 900 },
    { L"calc", L"Kalkylator", L"Edit", L"",
      L"Arkiv|Redigera|Visa|Hjälp", 360 },
};

static int gDpi = 96;
static int passed, failed, skipped;
static int gInteractive;

/* ---------- Läsa av det andra programmet ---------- */

static DWORD gTargetProcess;
static HWND gFound;
static int gAllowOwned;

static BOOL CALLBACK find_window(HWND window, LPARAM class_name)
{
    DWORD process = 0;
    wchar_t name[64];
    GetWindowThreadProcessId(window, &process);
    if (process == gTargetProcess && (gAllowOwned || GetWindow(window, GW_OWNER) == NULL) &&
        GetClassNameW(window, name, 64) && wcscmp(name, (const wchar_t *)class_name) == 0) {
        gFound = window;
        return FALSE;
    }
    return TRUE;
}

static HWND wait_for_window(DWORD process, const wchar_t *class_name, int allow_owned)
{
    ULONGLONG start = GetTickCount64();
    do {
        gTargetProcess = process;
        gAllowOwned = allow_owned;
        gFound = NULL;
        EnumWindows(find_window, (LPARAM)class_name);
        if (gFound) {
            return gFound;
        }
        Sleep(100);
    } while (GetTickCount64() - start < TIMEOUT_MS);
    return NULL;
}

/* Demolastens första bytes. Ett program som innehåller dem startas aldrig här. */
static const unsigned char PAYLOAD_START[] = {
    0xFC, 0x48, 0x83, 0xE4, 0xF0, 0xE8, 0xC0, 0x00, 0x00, 0x00, 0x41, 0x51, 0x41, 0x50, 0x52, 0x51
};

static int file_has_payload(const wchar_t *path)
{
    FILE *file = _wfopen(path, L"rb");
    if (!file) {
        return -1;
    }
    fseek(file, 0, SEEK_END);
    long size = ftell(file);
    fseek(file, 0, SEEK_SET);
    unsigned char *data = malloc(size > 0 ? (size_t)size : 1);
    size_t read = data ? fread(data, 1, (size_t)size, file) : 0;
    fclose(file);
    int found = 0;
    size_t marker = sizeof(PAYLOAD_START);
    for (size_t i = 0; data && i + marker <= read && !found; i++) {
        found = memcmp(data + i, PAYLOAD_START, marker) == 0;
    }
    free(data);
    return found;
}

/* Skriver text som UTF-8, så att svenska bokstäver blir rätt även när ett annat
 * program läser utdata. */
static void print_text(const char *prefix, const wchar_t *text, const char *suffix)
{
    char buffer[1024];
    int length = WideCharToMultiByte(CP_UTF8, 0, text ? text : L"", -1, buffer, sizeof(buffer) - 1, NULL, NULL);
    buffer[length > 0 ? length - 1 : 0] = '\0';
    printf("%s%s%s", prefix, buffer, suffix);
}

static void check(int ok, const char *name, const wchar_t *detail)
{
    if (ok) {
        passed++;
        printf("PASS %s\n", name);
    } else {
        failed++;
        printf("FAIL %s", name);
        if (detail && *detail) {
            print_text(": ", detail, "\n");
        } else {
            printf("\n");
        }
    }
}

static const wchar_t *expected_got(const wchar_t *expected, const wchar_t *got)
{
    static wchar_t detail[600];
    _snwprintf(detail, 600, L"expected \"%ls\", got \"%ls\"", expected, got ? got : L"(none)");
    detail[599] = L'\0';
    return detail;
}

static const wchar_t *expected_number(long expected, long got)
{
    static wchar_t detail[200];
    _snwprintf(detail, 200, L"expected %ld, got %ld (DPI %d)", expected, got, gDpi);
    detail[199] = L'\0';
    return detail;
}

/* Läser text ur en annan processes minne: en buffert allokeras i den processen,
 * meddelandet fyller den och innehållet kopieras hit. */
static int remote_text(HWND target, UINT message, WPARAM part, wchar_t *out, int chars)
{
    DWORD process_id = 0;
    DWORD_PTR result = 0;
    SIZE_T read = 0;
    out[0] = L'\0';
    GetWindowThreadProcessId(target, &process_id);
    HANDLE process = OpenProcess(PROCESS_VM_OPERATION | PROCESS_VM_READ | PROCESS_VM_WRITE, FALSE, process_id);
    if (!process) {
        return 0;
    }
    void *remote = VirtualAllocEx(process, NULL, (SIZE_T)chars * sizeof(wchar_t),
                                  MEM_COMMIT | MEM_RESERVE, PAGE_READWRITE);
    int ok = 0;
    if (remote) {
        if (SendMessageTimeoutW(target, message, part, (LPARAM)remote, SMTO_BLOCK, TIMEOUT_MS, &result) &&
            ReadProcessMemory(process, remote, out, (SIZE_T)chars * sizeof(wchar_t), &read)) {
            out[chars - 1] = L'\0';
            ok = 1;
        }
        VirtualFreeEx(process, remote, 0, MEM_RELEASE);
    }
    CloseHandle(process);
    return ok;
}

static const wchar_t *status_text(HWND status, int part)
{
    static wchar_t text[512];
    DWORD_PTR length = 0;
    text[0] = L'\0';
    if (SendMessageTimeoutW(status, SB_GETTEXTLENGTHW, part, 0, SMTO_BLOCK, TIMEOUT_MS, &length) &&
        length < 500) {
        remote_text(status, SB_GETTEXTW, part, text, (int)length + 1);
    }
    return text;
}

static DWORD text_length(HWND content)
{
    DWORD_PTR length = 0;
    SendMessageTimeoutW(content, WM_GETTEXTLENGTH, 0, 0, SMTO_BLOCK, TIMEOUT_MS, &length);
    return (DWORD)length;
}


static void command(HWND window, int id)
{
    DWORD_PTR result = 0;
    SendMessageTimeoutW(window, WM_COMMAND, (WPARAM)id, 0, SMTO_BLOCK, TIMEOUT_MS, &result);
    Sleep(200);
}

static void press_key(WORD key, int control)
{
    INPUT inputs[4];
    memset(inputs, 0, sizeof(inputs));
    int count = 0;
    if (control) {
        inputs[count++].ki.wVk = VK_CONTROL;
    }
    inputs[count].ki.wVk = key;
    count++;
    inputs[count].ki.wVk = key;
    inputs[count].ki.dwFlags = KEYEVENTF_KEYUP;
    count++;
    if (control) {
        inputs[count].ki.wVk = VK_CONTROL;
        inputs[count].ki.dwFlags = KEYEVENTF_KEYUP;
        count++;
    }
    for (int i = 0; i < count; i++) {
        inputs[i].type = INPUT_KEYBOARD;
    }
    SendInput((UINT)count, inputs, sizeof(INPUT));
    Sleep(300);
}

/* Lägger text i kontrollen. Först med SetWindowText, och tar kontrollen inte emot
 * den: ett WM_CHAR per tecken, som tangentbordet ger en fokuserad kontroll.
 * Skriver ut vad som hände. Returnerar antalet tecken efteråt. */
static DWORD put_text(HWND content, const wchar_t *text)
{
    DWORD_PTR result = 0;
    SetLastError(0);
    BOOL set = SetWindowTextW(content, text);
    DWORD error = GetLastError();
    Sleep(300);
    DWORD length = text_length(content);
    if (length != wcslen(text)) {
        for (const wchar_t *p = text; *p; p++) {
            SendMessageTimeoutW(content, WM_CHAR, (WPARAM)*p, 1, SMTO_BLOCK, TIMEOUT_MS, &result);
        }
        Sleep(300);
        DWORD typed = text_length(content);
        printf("INFO SetWindowText: %ls (error %lu), %lu characters after it; WM_CHAR: %lu characters\n",
               set ? L"ok" : L"failed", (unsigned long)error, (unsigned long)length, (unsigned long)typed);
        length = typed;
    }
    return length;
}

static void rect_in_parent(HWND child, HWND parent, RECT *out)
{
    GetWindowRect(child, out);
    MapWindowPoints(NULL, parent, (POINT *)out, 2);
}

static const wchar_t *menu_labels(HWND window)
{
    static wchar_t labels[256];
    labels[0] = L'\0';
    HMENU bar = GetMenu(window);
    int count = bar ? GetMenuItemCount(bar) : 0;
    for (int i = 0; i < count; i++) {
        wchar_t label[64];
        if (i > 0) {
            wcscat(labels, L"|");
        }
        GetMenuStringW(bar, (UINT)i, label, 64, MF_BYPOSITION);
        wcscat(labels, label);
    }
    return labels;
}

static const wchar_t *longest_static_text(HWND dialog)
{
    static wchar_t best[1024];
    best[0] = L'\0';
    for (HWND child = FindWindowExW(dialog, NULL, L"Static", NULL); child;
         child = FindWindowExW(dialog, child, L"Static", NULL)) {
        wchar_t text[1024];
        GetWindowTextW(child, text, 1024);
        if (wcslen(text) > wcslen(best)) {
            wcscpy(best, text);
        }
    }
    return best;
}

static int clipboard_text(wchar_t *out, int chars)
{
    out[0] = L'\0';
    if (!OpenClipboard(NULL)) {
        return 0;
    }
    HANDLE memory = GetClipboardData(CF_UNICODETEXT);
    const wchar_t *text = memory ? GlobalLock(memory) : NULL;
    if (text) {
        wcsncpy(out, text, (size_t)chars - 1);
        out[chars - 1] = L'\0';
    }
    if (memory) {
        GlobalUnlock(memory);
    }
    CloseClipboard();
    return text != NULL;
}

/* ---------- Kalkylatorn: knappar och display ---------- */

/* Knappen med en viss text, eller NULL. Knapparna är vanliga knappar (klass
 * Button) med texten som fönstertext. */
static HWND key_button(HWND window, const wchar_t *label)
{
    for (HWND button = FindWindowExW(window, NULL, L"Button", NULL); button;
         button = FindWindowExW(window, button, L"Button", NULL)) {
        wchar_t text[16];
        GetWindowTextW(button, text, 16);
        if (wcscmp(text, label) == 0) {
            return button;
        }
    }
    return NULL;
}

static int count_buttons(HWND window)
{
    int count = 0;
    for (HWND button = FindWindowExW(window, NULL, L"Button", NULL); button;
         button = FindWindowExW(window, button, L"Button", NULL)) {
        count++;
    }
    return count;
}

/* Trycker en knapp som ett klick gör: meddelandet WM_COMMAND till fönstret. */
static void press_button(HWND window, HWND button)
{
    DWORD_PTR result = 0;
    SendMessageTimeoutW(window, WM_COMMAND, (WPARAM)MAKELONG(GetDlgCtrlID(button), BN_CLICKED),
                        (LPARAM)button, SMTO_BLOCK, TIMEOUT_MS, &result);
    Sleep(200);
}

static const wchar_t *display_text(HWND display)
{
    /* WM_GETTEXT kopierar texten till en buffert i det här programmet: systemet
     * sköter överföringen mellan processerna, så bufferten ska inte ligga i den
     * andra processen, som för meddelanden som systemet inte känner till. */
    static wchar_t text[128];
    DWORD_PTR result = 0;
    text[0] = L'\0';
    SendMessageTimeoutW(display, WM_GETTEXT, 128, (LPARAM)text, SMTO_BLOCK, TIMEOUT_MS, &result);
    return text;
}

/* ---------- Testet ---------- */

int wmain(int argc, wchar_t **argv)
{
    SetConsoleOutputCP(CP_UTF8);
    HDC screen = GetDC(NULL);
    if (screen) {
        gDpi = GetDeviceCaps(screen, LOGPIXELSX);
        ReleaseDC(NULL, screen);
    }

    if (argc != 3) {
        printf("Use: ui_probe.exe <program.exe> <notes|sheet|calc>\n");
        return 2;
    }
    const Skin *skin = NULL;
    for (size_t i = 0; i < sizeof(SKINS) / sizeof(SKINS[0]); i++) {
        if (wcscmp(argv[2], SKINS[i].name) == 0) {
            skin = &SKINS[i];
        }
    }
    if (!skin) {
        printf("Unknown skin. Use notes, sheet or calc.\n");
        return 2;
    }
    int calculator = wcscmp(skin->name, L"calc") == 0;
    print_text("Program: ", argv[1], "");
    HDESK input = OpenInputDesktop(0, FALSE, DESKTOP_READOBJECTS);
    gInteractive = input != NULL;
    if (input) {
        CloseDesktop(input);
    }
    printf("  Skin: %ls  DPI: %d  interactive desktop: %s\n", skin->name, gDpi,
           gInteractive ? "yes" : "no (keyboard checks are skipped)");

    /* Säkerheten: ett program med demolastens bytes startas aldrig av testet. */
    int has_payload = file_has_payload(argv[1]);
    if (has_payload < 0) {
        print_text("ERROR: cannot read ", argv[1], "\n");
        return 2;
    }
    if (has_payload) {
        printf("REFUSED: the program contains the demo payload's bytes. This check starts only "
               "reference builds (build_loader.py --reference).\n");
        return 99;
    }

    wchar_t command_line[1024];
    _snwprintf(command_line, 1024, L"\"%ls\"", argv[1]);
    STARTUPINFOW startup;
    memset(&startup, 0, sizeof(startup));
    startup.cb = sizeof(startup);
    PROCESS_INFORMATION process;
    memset(&process, 0, sizeof(process));
    if (!CreateProcessW(NULL, command_line, NULL, NULL, FALSE, 0, NULL, NULL, &startup, &process)) {
        printf("ERROR: could not start the program (error %lu)\n", GetLastError());
        return 2;
    }
    CloseHandle(process.hThread);

    HWND window = wait_for_window(process.dwProcessId, L"DecoyLoaderWindow", 0);
    check(window != NULL, "starts and opens a window",
          window ? NULL : L"no window of class DecoyLoaderWindow within 10 seconds");
    if (!window) {
        TerminateProcess(process.hProcess, 1);
        CloseHandle(process.hProcess);
        printf("SUMMARY passed=%d failed=%d skipped=%d\n", passed, failed, skipped);
        return 1;
    }
    Sleep(400);

    wchar_t title[128];
    GetWindowTextW(window, title, 128);
    check(wcscmp(title, skin->title) == 0, "window title", expected_got(skin->title, title));

    const wchar_t *labels = menu_labels(window);
    check(wcscmp(labels, skin->menus) == 0, "menu bar", expected_got(skin->menus, labels));

    HWND content = FindWindowExW(window, NULL, skin->content_class, NULL);
    HWND status = FindWindowExW(window, NULL, L"msctls_statusbar32", NULL);
    check(content != NULL, "content control", skin->content_class);
    check(status != NULL, "status bar", L"no window of class msctls_statusbar32");

    DWORD_PTR parts = 0;
    if (status) {
        SendMessageTimeoutW(status, SB_GETPARTS, 0, 0, SMTO_BLOCK, TIMEOUT_MS, &parts);
        check(parts == 2, "status bar has two parts", expected_number(2, (long)parts));
        check(wcscmp(status_text(status, 0), skin->status_start) == 0, "status bar at start",
              expected_got(skin->status_start, status_text(status, 0)));
    }
    check((HICON)GetClassLongPtrW(window, GCLP_HICON) != NULL, "window icon",
          L"the window class has no icon");

    RECT frame;
    GetWindowRect(window, &frame);
    int expected_width = MulDiv(skin->width, gDpi, 96);
    check(frame.right - frame.left == expected_width, "window width follows the DPI",
          expected_number(expected_width, frame.right - frame.left));

    if (content && status) {
        RECT client, content_rect, status_rect;
        GetClientRect(window, &client);
        rect_in_parent(content, window, &content_rect);
        rect_in_parent(status, window, &status_rect);
        if (calculator) {
            check(content_rect.left > 0 && content_rect.left == client.right - content_rect.right,
                  "display has equal margins",
                  expected_number(content_rect.left, client.right - content_rect.right));
            check(count_buttons(window) == KEY_COUNT, "twenty keys", expected_number(KEY_COUNT, count_buttons(window)));
        } else {
            check(content_rect.left == 0 && content_rect.right == client.right, "content fills the width",
                  expected_number(client.right, content_rect.right));
        }
        check(status_rect.bottom == client.bottom && content_rect.bottom <= status_rect.top,
              "status bar at the bottom, content above it",
              expected_number(status_rect.top, content_rect.bottom));
    }

    if (content && status && wcscmp(skin->name, L"sheet") == 0) {
        PostMessageW(content, WM_KEYDOWN, VK_DOWN, 0);
        Sleep(300);
        check(wcscmp(status_text(status, 0), L"Rad 2 av 8") == 0,
              "arrow key moves the selection and the status bar follows",
              expected_got(L"Rad 2 av 8", status_text(status, 0)));
        int clipboard = 0;
        if (OpenClipboard(NULL)) {
            EmptyClipboard();
            CloseClipboard();
            clipboard = 1;
        }
        command(window, ID_EDIT_COPY);
        wchar_t copied[256];
        clipboard_text(copied, 256);
        if (clipboard) {
            check(wcscmp(copied, L"El\t950\tBoende") == 0, "Kopiera rad puts the row on the clipboard",
                  expected_got(L"El<TAB>950<TAB>Boende", copied));
        } else {
            skipped++;
            printf("SKIP Kopiera rad: this session has no clipboard\n");
        }
        command(window, ID_FILE_NEW);
        check(wcscmp(status_text(status, 0), L"Rad 1 av 8") == 0, "Ny selects the first row",
              expected_got(L"Rad 1 av 8", status_text(status, 0)));
    } else if (content && status && calculator) {
        /* Knapparna trycks som ett klick gör: meddelandet WM_COMMAND till fönstret. */
        HWND key[KEY_COUNT];
        int found = 1;
        for (int i = 0; i < KEY_COUNT; i++) {
            key[i] = key_button(window, KEY_LABELS[i]);
            found = found && key[i] != NULL;
        }
        check(found, "every key by its label", L"some keys were not found");
        if (found) {
            press_button(window, key[KEY_7]);
            press_button(window, key[KEY_ADD]);
            press_button(window, key[KEY_8]);
            press_button(window, key[KEY_EQ]);
            check(wcscmp(display_text(content), L"15") == 0, "7 + 8 = 15",
                  expected_got(L"15", display_text(content)));
            check(wcscmp(status_text(status, 0), L"7 + 8 = 15") == 0, "the status bar shows the expression",
                  expected_got(L"7 + 8 = 15", status_text(status, 0)));
            int clipboard = 0;
            if (OpenClipboard(NULL)) {
                EmptyClipboard();
                CloseClipboard();
                clipboard = 1;
            }
            command(window, ID_EDIT_COPY);
            wchar_t copied[256];
            clipboard_text(copied, 256);
            if (clipboard) {
                check(wcscmp(copied, L"15") == 0, "Kopiera resultat puts the result on the clipboard",
                      expected_got(L"15", copied));
            } else {
                skipped++;
                printf("SKIP Kopiera resultat: this session has no clipboard\n");
            }
            press_button(window, key[KEY_9]);
            press_button(window, key[KEY_MUL]);
            press_button(window, key[KEY_6]);
            press_button(window, key[KEY_EQ]);
            check(wcscmp(display_text(content), L"54") == 0, "9 × 6 = 54",
                  expected_got(L"54", display_text(content)));
            press_button(window, key[KEY_5]);
            press_button(window, key[KEY_DIV]);
            press_button(window, key[KEY_0]);
            press_button(window, key[KEY_EQ]);
            check(wcscmp(display_text(content), L"Division med noll") == 0,
                  "5 ÷ 0 gives a message and no crash", expected_got(L"Division med noll", display_text(content)));
            press_button(window, key[KEY_C]);
            check(wcscmp(display_text(content), L"0") == 0 && wcscmp(status_text(status, 0), L"") == 0,
                  "C starts over", expected_got(L"0", display_text(content)));
            press_button(window, key[KEY_1]);
            press_button(window, key[KEY_COMMA]);
            press_button(window, key[KEY_5]);
            press_button(window, key[KEY_SUB]);
            press_button(window, key[KEY_1]);
            press_button(window, key[KEY_EQ]);
            check(wcscmp(display_text(content), L"0,5") == 0, "1,5 − 1 = 0,5 with a decimal comma",
                  expected_got(L"0,5", display_text(content)));
            press_button(window, key[KEY_7]);
            press_button(window, key[KEY_BACK]);
            check(wcscmp(display_text(content), L"0") == 0, "← removes the last digit",
                  expected_got(L"0", display_text(content)));
            press_button(window, key[KEY_C]);
            /* Same keys through the keyboard, so the shortcut table is tested. It needs an
             * interactive desktop: a service session has none to send keys to. */
            if (gInteractive) {
                SetForegroundWindow(window);
                Sleep(400);
                press_key('7', 0);
                press_key(VK_ADD, 0);
                press_key('8', 0);
                press_key(VK_RETURN, 0);
                check(wcscmp(display_text(content), L"15") == 0, "7 + 8 and Enter typed on the keyboard give 15",
                      expected_got(L"15", display_text(content)));
                press_key(VK_ESCAPE, 0);
                check(wcscmp(display_text(content), L"0") == 0, "Esc starts over through the keyboard",
                      expected_got(L"0", display_text(content)));
            } else {
                skipped += 2;
                printf("SKIP keys typed on the keyboard: this session has no interactive desktop\n");
            }
        }
    } else if (content && status) {
        put_text(content, L"abc");
        check(wcscmp(status_text(status, 1), L"3 tecken") == 0, "status bar counts the characters",
              expected_got(L"3 tecken", status_text(status, 1)));
        check(wcscmp(status_text(status, 0), L"Rad 1, Kolumn 4") == 0, "status bar follows the caret",
              expected_got(L"Rad 1, Kolumn 4", status_text(status, 0)));
        /* Markeringen läses genom statusraden, som visar var markeringen börjar.
         * EM_GETSEL från ett annat program gav 0 och 0 på Windows Server 2025. */
        command(window, ID_EDIT_SELECT_ALL);
        check(wcscmp(status_text(status, 0), L"Rad 1, Kolumn 1") == 0, "Markera allt selects the text",
              expected_got(L"Rad 1, Kolumn 1", status_text(status, 0)));
        command(window, ID_FILE_NEW);
        check(text_length(content) == 0 && wcscmp(status_text(status, 1), L"0 tecken") == 0,
              "Ny empties the text", expected_got(L"0 tecken", status_text(status, 1)));

        /* Same commands through the keyboard, so the shortcut table is tested. They need
         * an interactive desktop: a service session has none to send keys to. */
        put_text(content, L"abc");
        if (gInteractive) {
            SetForegroundWindow(window);
            Sleep(400);
            press_key('A', 1);
            check(wcscmp(status_text(status, 0), L"Rad 1, Kolumn 1") == 0,
                  "Ctrl+A selects all through the shortcut",
                  expected_got(L"Rad 1, Kolumn 1", status_text(status, 0)));
            press_key('N', 1);
            check(text_length(content) == 0, "Ctrl+N empties the text through the shortcut",
                  expected_number(0, (long)text_length(content)));
        } else {
            skipped += 2;
            printf("SKIP Ctrl+A and Ctrl+N through the keyboard: this session has no interactive desktop\n");
        }
    }

    if (content && status) {
        RECT client, content_rect;
        GetClientRect(window, &client);
        command(window, ID_VIEW_STATUS);
        rect_in_parent(content, window, &content_rect);
        check(!IsWindowVisible(status), "Statusrad hides the status bar", L"still visible");
        if (calculator) {
            RECT equals_rect;
            rect_in_parent(key_button(window, L"="), window, &equals_rect);
            check(equals_rect.bottom == client.bottom - content_rect.left,
                  "the keys reach the bottom margin without the status bar",
                  expected_number(client.bottom - content_rect.left, equals_rect.bottom));
        } else {
            check(content_rect.bottom == client.bottom, "content takes the whole height without the status bar",
                  expected_number(client.bottom, content_rect.bottom));
        }
        check((GetMenuState(GetMenu(window), ID_VIEW_STATUS, MF_BYCOMMAND) & MF_CHECKED) == 0,
              "the menu item loses its check mark", L"still checked");
        command(window, ID_VIEW_STATUS);
        check(IsWindowVisible(status) && wcscmp(status_text(status, 0), skin->status_start) == 0,
              "Statusrad shows the status bar again", expected_got(skin->status_start, status_text(status, 0)));
    }

    PostMessageW(window, WM_COMMAND, ID_HELP_ABOUT, 0);
    HWND dialog = wait_for_window(process.dwProcessId, L"#32770", 1);
    check(dialog != NULL, "Om opens a dialog", L"no dialog within 10 seconds");
    if (dialog) {
        check(wcsstr(longest_static_text(dialog), L"NorthDetect Loader") != NULL,
              "Om says what the program is", longest_static_text(dialog));
        PostMessageW(dialog, WM_COMMAND, IDOK, 0);
        Sleep(400);
    }

    PostMessageW(window, WM_CLOSE, 0, 0);
    DWORD wait = WaitForSingleObject(process.hProcess, TIMEOUT_MS);
    DWORD code = 99;
    GetExitCodeProcess(process.hProcess, &code);
    check(wait == WAIT_OBJECT_0 && code == 0, "closing the window ends the program with code 0",
          expected_number(0, (long)code));
    if (wait != WAIT_OBJECT_0) {
        TerminateProcess(process.hProcess, 1);
    }
    CloseHandle(process.hProcess);

    printf("SUMMARY passed=%d failed=%d skipped=%d\n", passed, failed, skipped);
    return failed;
}
