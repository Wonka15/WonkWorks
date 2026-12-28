/* 🟢 HOW IT WORKS: the store's colors, and the functions that write text and draw pictures. */
#ifndef WS_GFX_H
#define WS_GFX_H

#include <vita2d.h>

#define SCR_W 960
#define SCR_H 544

/* 🟣 BEGINNER TIP: the store's colors: red, green, blue and how solid, each from 00 to FF.
 * Some of them also choose what a box is made of. glass.c explains which. */
#define C_BG     RGBA8(0x05, 0x0D, 0x26, 0xFF)
#define C_PANEL  RGBA8(0x12, 0x24, 0x50, 0xFF)  /* cards and popups */
#define C_DARK   RGBA8(0x0B, 0x1A, 0x40, 0xFF)  /* buttons and boxes, and the text on white ones */
#define C_BTN    RGBA8(0x16, 0x2A, 0x5A, 0xFF)
#define C_NIGHT  RGBA8(0x08, 0x14, 0x3A, 0xFF)  /* labels on top of pictures */
#define C_GOLD   RGBA8(0x86, 0xC8, 0xFF, 0xFF)  /* the accent: a light sky blue */
#define C_LINE   RGBA8(0x2A, 0x44, 0x80, 0xFF)
#define C_BORDER RGBA8(0xBE, 0xD8, 0xFF, 0x34)
#define C_BTNBRD RGBA8(0xBE, 0xD8, 0xFE, 0x4C)
#define C_MUTED  RGBA8(0xA6, 0xBC, 0xE4, 0xFF)
#define C_SOFT   RGBA8(0xCE, 0xE0, 0xFF, 0xFF)
#define C_TEXT   RGBA8(0xE8, 0xF0, 0xFF, 0xFF)
#define C_WHITE  RGBA8(0xFF, 0xFF, 0xFF, 0xFF)
#define C_SHADOW RGBA8(0x02, 0x08, 0x22, 0x70)  /* under text */
#define C_SH1    RGBA8(0x01, 0x05, 0x18, 0xFF)  /* under boxes */
#define C_SH2    RGBA8(0x01, 0x05, 0x19, 0xFF)
#define C_PROGRESS_LOW  RGBA8(0xE0, 0x5A, 0x5A, 0xFF)  /* 0..39% */
#define C_PROGRESS_MID  RGBA8(0xF4, 0xC4, 0x30, 0xFF)  /* 40..79% */
#define C_PROGRESS_HIGH RGBA8(0x52, 0xC9, 0x8C, 0xFF) /* 80..100% */

static inline unsigned col_alpha(unsigned c, float a) {
    if (a >= 1.f) return c;
    if (a <= 0.f) return c & 0x00FFFFFF;
    unsigned ca = (c >> 24) & 0xFF;
    return (c & 0x00FFFFFF) | ((unsigned)(ca * a) << 24);
}

vita2d_texture *tex_load(const char *path, int pixel);
vita2d_texture *tex_from_rgba(const unsigned char *rgba, int w, int h, int pixel);
unsigned char *wrt_read(const char *path, int *w, int *h); /* RGBA8, malloc */
void tex_draw(vita2d_texture *t, float x, float y, float w, float h, unsigned tint);

int gfx_init(void);

/* Titles, in Inter SemiBold: scale 1 is 11 dots high, 2 is 18, 3 is 27 and 4 is 36. */
int title_width(const char *s, int scale);
void title_draw(const char *s, float x, float y, int scale, unsigned color);
/* Any size (for the TV turning off effect), from the corner (x, y) */
void title_draw_f(const char *s, float x, float y, float sx, float sy, unsigned color);
void title_draw_shadow(const char *s, float x, float y, int scale, unsigned color, unsigned shadow);
/* Everything else, in Inter Medium 17 */
#define BODY_LINE 26
int body_width(const char *s);
void body_draw(const char *s, float x, float y, unsigned color);
void body_draw_bold(const char *s, float x, float y, unsigned color);

/* Breaks text into lines that fit in maxw. Gives back the number of lines. Each line goes to out[i], which points
 * into buf. */
int wrap_body(const char *s, int maxw, char **out, int maxlines, char *buf, int bufsz);
int wrap_title(const char *s, int scale, int maxw, char **out, int maxlines, char *buf, int bufsz);
void upper_latin1(char *s);

void frame_rect(float x, float y, float w, float h, float t, unsigned c);
/* The soft light around whatever is selected */
void halo_draw(float x, float y, float w, float h, int big, float alpha);
void paw_draw(float x, float y, float scale, float alpha);

#endif
