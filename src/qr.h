/* 🟢 HOW IT WORKS: reads a QR code from the catalog. tools/qr.py makes the code on GitHub and writes it as "29:fe83...":
 * how many squares wide, then four squares in every letter. So the Vita only has to draw it. */
#ifndef WS_QR_H
#define WS_QR_H

#define QR_MAX 41     /* the widest code that tools/qr.py makes */
#define QR_BORDER 4   /* white squares on every side. Without them many phones see nothing */
#define QR_PICTURE (QR_MAX + 2 * QR_BORDER)

/* Turns the text into a black and white picture with its white border, one dot for each square (red, green, blue, solid).
 * rgba needs room for QR_PICTURE * QR_PICTURE * 4. Gives back how many dots wide the picture is, or 0 if the text is wrong. */
int qr_picture(const char *text, unsigned char *rgba);

#endif
