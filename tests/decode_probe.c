/*
 * decode_probe.c – test av src/endpoint_decode.h. Läser texten på standardingången.
 *   decode_probe            JSON: skriver lastens bytes som hex, eller FAIL
 *   decode_probe endpoint   endpoint.txt: skriver adressen, eller FAIL
 * Byggs och körs av tests/test_build_loader.py med datorns egen C-kompilator.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "endpoint_decode.h"

int main(int argc, char **argv)
{
    char *text = NULL;
    size_t length = 0, capacity = 0, field_length = 0, size = 0;
    int c, endpoint = argc > 1 && strcmp(argv[1], "endpoint") == 0;
    while ((c = getchar()) != EOF) {
        if (length + 1 >= capacity) {
            char *grown = (char *)realloc(text, capacity ? capacity * 2 : 4096);
            if (!grown) {
                return 3;
            }
            text = grown;
            capacity = capacity ? capacity * 2 : 4096;
        }
        text[length++] = (char)c;
    }
    if (endpoint) {
        const char *address = text ? endpoint_address(text, length, &size) : NULL;
        if (!address) {
            puts("FAIL");
            return 1;
        }
        fwrite(address, 1, size, stdout);
        putchar('\n');
        return 0;
    }
    char *field = text ? json_string_field(text, length, "payload", &field_length) : NULL;
    unsigned char *bytes = field ? base64_decode(field, field_length, &size) : NULL;
    if (!bytes) {
        puts("FAIL");
        return 1;
    }
    for (size_t i = 0; i < size; i++) {
        printf("%02x", bytes[i]);
    }
    putchar('\n');
    return 0;
}
