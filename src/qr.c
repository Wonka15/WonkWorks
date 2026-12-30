/* 🟢 HOW IT WORKS: turns the short text of a QR code into a small black and white picture.
 * 🔴 DEBUG: tests/test_qr.py compares the result with tools/qr.py, square by square. */
#include "qr.h"

#include <stdlib.h>
#include <string.h>

/* The number behind one letter: 0 to 15, or -1. */
static int four_squares(char c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    return -1;
}

/* Reads the text and paints a black dot for every black square. */
int qr_picture(const char *text, unsigned char *rgba) {
    const char *squares = text ? strchr(text, ':') : NULL;
    if (!squares) return 0;
    squares++;
    int n = atoi(text), w = n + 2 * QR_BORDER;
    if (n < 21 || n > QR_MAX || (int)strlen(squares) != (n * n + 3) / 4) return 0;
    memset(rgba, 0xFF, w * w * 4);
    for (int i = 0; i < n * n; i++) {
        int four = four_squares(squares[i / 4]);
        if (four < 0) return 0;
        if (four >> (3 - i % 4) & 1)
            memset(rgba + ((i / n + QR_BORDER) * w + i % n + QR_BORDER) * 4, 0, 3);
    }
    return w;
}
