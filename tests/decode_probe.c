/*
 * decode_probe.c – test av src/endpoint_decode.h: läser JSON på standardingången
 * och skriver lasten som hex, eller FAIL när svaret inte går att läsa.
 * Byggs och körs av tests/test_build_loader.py med datorns egen C-kompilator.
 */
#include <stdio.h>
#include <stdlib.h>

#include "endpoint_decode.h"

int main(void)
{
    char *text = NULL;
    size_t length = 0, capacity = 0, field_length = 0, size = 0;
    int c;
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
