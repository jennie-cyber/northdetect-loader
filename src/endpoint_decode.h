/*
 * endpoint_decode.h – NorthDetect Loader: lasten ur endpointens JSON.
 *
 * Tre funktioner i rent C utan Windows-anrop, så att de kan testas även på
 * Linux (tests/decode_probe.c). De används bara av ett program byggt med
 * build_loader.py --endpoint.
 */
#ifndef DECOY_ENDPOINT_DECODE_H
#define DECOY_ENDPOINT_DECODE_H

#include <stdlib.h>
#include <string.h>

/* Läser JSON-strängen som börjar på text[*position], ett citationstecken.
 * Returnerar strängens tecken i en ny buffer utan citationstecknen och med
 * flykttecknen upplösta, eller NULL om strängen är ofullständig eller har en
 * flyktsekvens som inte är giltig i base64. *position står efter det avslutande
 * citationstecknet. Minnet frigörs med free(). */
static char *json_read_string(const char *text, size_t length, size_t *position, size_t *out_length)
{
    size_t i = *position + 1, capacity = 32, n = 0;
    char *out = (char *)malloc(capacity);
    if (!out) {
        return NULL;
    }
    while (i < length && text[i] != '"') {
        char c = text[i];
        if (c == '\\') {
            if (i + 1 >= length) {
                free(out);
                return NULL;
            }
            i++;
            switch (text[i]) {
            case '"': c = '"'; break;
            case '\\': c = '\\'; break;
            case '/': c = '/'; break;
            default: free(out); return NULL; /* \\uXXXX och annat: inte base64 */
            }
        }
        if (n + 2 > capacity) {
            char *grown = (char *)realloc(out, capacity * 2);
            if (!grown) {
                free(out);
                return NULL;
            }
            out = grown;
            capacity *= 2;
        }
        out[n++] = c;
        i++;
    }
    if (i >= length) { /* inget avslutande citationstecken */
        free(out);
        return NULL;
    }
    out[n] = '\0';
    *position = i + 1;
    *out_length = n;
    return out;
}

/* Värdet av den första nyckeln `key` i JSON-texten, som en ny sträng.
 * Varje sträng i texten läses hel, så en nyckel som står inuti ett annat värde
 * räknas inte. Returnerar NULL om nyckeln saknas eller dess värde inte är en
 * sträng. Minnet frigörs med free().
 * shortcut: nyckeln söks på vilken nivå som helst och utan hänsyn till JSON:s
 * struktur, uppgradera med en riktig JSON-tolk om svaren blir mer sammansatta. */
static char *json_string_field(const char *text, size_t length, const char *key, size_t *out_length)
{
    size_t key_length = strlen(key), i = 0;
    for (;;) {
        while (i < length && text[i] != '"') {
            i++; /* nästa sträng: det mellan två strängar är JSON:s tecken, inte värden */
        }
        if (i >= length) {
            return NULL;
        }
        size_t value_length = 0, j = 0;
        char *value = json_read_string(text, length, &i, &value_length);
        if (!value) {
            return NULL;
        }
        for (j = i; j < length && (text[j] == ' ' || text[j] == '\t' || text[j] == '\n' || text[j] == '\r'); j++) {
        }
        int is_key = j < length && text[j] == ':';
        int wanted = is_key && value_length == key_length && memcmp(value, key, key_length) == 0;
        free(value);
        if (!is_key) {
            continue; /* ett värde: nästa sträng kan vara en nyckel */
        }
        for (j++; j < length && (text[j] == ' ' || text[j] == '\t' || text[j] == '\n' || text[j] == '\r'); j++) {
        }
        if (!wanted) {
            i = j; /* värdet efter en nyckel som inte är den sökta läses i nästa varv */
            continue;
        }
        if (j >= length || text[j] != '"') {
            return NULL; /* nyckeln finns, men dess värde är ingen sträng */
        }
        i = j;
        return json_read_string(text, length, &i, out_length);
    }
    return NULL;
}

static int base64_value(char c)
{
    if (c >= 'A' && c <= 'Z') {
        return c - 'A';
    }
    if (c >= 'a' && c <= 'z') {
        return c - 'a' + 26;
    }
    if (c >= '0' && c <= '9') {
        return c - '0' + 52;
    }
    if (c == '+') {
        return 62;
    }
    if (c == '/') {
        return 63;
    }
    return -1;
}

/* Avkodar base64. Blanksteg och radbrytningar hoppar över. Returnerar en ny
 * buffer med *out_length bytes, eller NULL om texten inte är base64 eller
 * ger noll bytes. Minnet frigörs med free(). */
static unsigned char *base64_decode(const char *text, size_t length, size_t *out_length)
{
    unsigned char *out = (unsigned char *)malloc(length / 4 * 3 + 4);
    unsigned int group = 0;
    int count = 0, padded = 0;
    size_t i, n = 0;
    if (!out) {
        return NULL;
    }
    for (i = 0; i < length; i++) {
        int value;
        char c = text[i];
        if (c == ' ' || c == '\t' || c == '\n' || c == '\r') {
            continue;
        }
        if (c == '=') {
            padded = 1;
            continue;
        }
        if (padded) { /* ett tecken efter utfyllnaden */
            free(out);
            return NULL;
        }
        value = base64_value(c);
        if (value < 0) {
            free(out);
            return NULL;
        }
        group = (group << 6) | (unsigned int)value;
        if (++count == 4) {
            out[n++] = (unsigned char)(group >> 16);
            out[n++] = (unsigned char)(group >> 8);
            out[n++] = (unsigned char)group;
            group = 0;
            count = 0;
        }
    }
    if (count == 1) { /* ett ensamt tecken ger ingen hel byte */
        free(out);
        return NULL;
    }
    if (count == 2) {
        group <<= 12;
    } else if (count == 3) {
        group <<= 6;
    }
    if (count >= 2) {
        out[n++] = (unsigned char)(group >> 16);
    }
    if (count == 3) {
        out[n++] = (unsigned char)(group >> 8);
    }
    if (n == 0) {
        free(out);
        return NULL;
    }
    *out_length = n;
    return out;
}

/* Adressen i filen endpoint.txt: texten när dess byteordningsmärke (EF BB BF)
 * och blanksteg och radbrytningar runt omkring tas bort. Den måste vara en
 * http://- eller https://-adress av bara ASCII från ! till ~, högst 2047
 * tecken: inget blanksteg, inget styrtecken och ingen andra rad. Returnerar en
 * pekare inuti text och ställer *out_length på dess längd, eller NULL om
 * texten inte är en sådan adress. */
#define ENDPOINT_MAX_LENGTH 2047
static const char *endpoint_address(const char *text, size_t length, size_t *out_length)
{
    if (length >= 3 && (unsigned char)text[0] == 0xEF && (unsigned char)text[1] == 0xBB
        && (unsigned char)text[2] == 0xBF) {
        text += 3;
        length -= 3;
    }
    while (length > 0 && (unsigned char)*text <= ' ') {
        text++;
        length--;
    }
    while (length > 0 && (unsigned char)text[length - 1] <= ' ') {
        length--;
    }
    if (length == 0 || length > ENDPOINT_MAX_LENGTH) {
        return NULL;
    }
    int http = length > 7 && memcmp(text, "http://", 7) == 0;
    int https = length > 8 && memcmp(text, "https://", 8) == 0;
    if (!http && !https) {
        return NULL;
    }
    for (size_t i = 0; i < length; i++) {
        if ((unsigned char)text[i] <= ' ' || (unsigned char)text[i] > '~') {
            return NULL; /* ett blanksteg, ett styrtecken eller något annat än ASCII */
        }
    }
    *out_length = length;
    return text;
}

#endif
