/* 🟢 HOW IT WORKS: loads pictures, writes text, and breaks long text into lines. The glass is in glass.c. */
#include "gfx.h"
#include "glass.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

/* Titles come in three sizes, so each one is sharp. Scale 3 shrinks the biggest. */
typedef struct {
    vita2d_texture *t;
    unsigned char width[224];
    int cell_w, cell_h;
} Letters;
static Letters titles[3];
static vita2d_texture *t_body, *t_paw;
static unsigned char body_w[224];

unsigned char *wrt_read(const char *path, int *w, int *h) {
    FILE *f = fopen(path, "rb");
    if (!f) return NULL;
    unsigned char hd[8];
    if (fread(hd, 1, 8, f) != 8 || memcmp(hd, "WRT1", 4)) {
        fclose(f);
        return NULL;
    }
    *w = hd[4] | hd[5] << 8;
    *h = hd[6] | hd[7] << 8;
    size_t n = (size_t)*w * *h * 4;
    unsigned char *px = malloc(n);
    if (px && fread(px, 1, n, f) != n) {
        free(px);
        px = NULL;
    }
    fclose(f);
    return px;
}

vita2d_texture *tex_from_rgba(const unsigned char *rgba, int w, int h, int pixel) {
    vita2d_texture *t = vita2d_create_empty_texture_format(w, h, SCE_GXM_TEXTURE_FORMAT_U8U8U8U8_ABGR);
    if (!t) return NULL;
    unsigned char *dst = vita2d_texture_get_datap(t);
    unsigned stride = vita2d_texture_get_stride(t);
    for (int y = 0; y < h; y++) memcpy(dst + y * stride, rgba + (size_t)y * w * 4, (size_t)w * 4);
    if (pixel) vita2d_texture_set_filters(t, SCE_GXM_TEXTURE_FILTER_POINT, SCE_GXM_TEXTURE_FILTER_POINT);
    else vita2d_texture_set_filters(t, SCE_GXM_TEXTURE_FILTER_LINEAR, SCE_GXM_TEXTURE_FILTER_LINEAR);
    return t;
}

vita2d_texture *tex_load(const char *path, int pixel) {
    int w, h;
    unsigned char *px = wrt_read(path, &w, &h);
    if (!px) return NULL;
    vita2d_texture *t = tex_from_rgba(px, w, h, pixel);
    free(px);
    return t;
}

void tex_draw(vita2d_texture *t, float x, float y, float w, float h, unsigned tint) {
    if (!t || !isfinite(x) || !isfinite(y) || !isfinite(w) || !isfinite(h) || w<=0 || h<=0) return;
    float tw=vita2d_texture_get_width(t), th=vita2d_texture_get_height(t);
    if (tw<=0 || th<=0) return;
    /* Crop destination and UVs together before submitting an off-screen quad. */
    float left=fmaxf(0,x), top=fmaxf(0,y);
    float right=fminf(SCR_W,x+w), bottom=fminf(SCR_H,y+h);
    if (right<=left || bottom<=top) return;
    vita2d_draw_texture_tint_part_scale(t,left,top,(left-x)*tw/w,(top-y)*th/h,
        (right-left)*tw/w,(bottom-top)*th/h,w/tw,h/th,tint);
}

static void read_widths(const char *path, unsigned char *out) {
    FILE *f = fopen(path, "rb");
    if (!f || fread(out, 1, 224, f) != 224) memset(out, 10, 224);
    if (f) fclose(f);
}

int gfx_init(void) {
    static const int scale[3] = {1, 2, 4};
    for (int i = 0; i < 3; i++) {
        char path[64];
        snprintf(path, sizeof(path), "app0:data/tex/font_t%d.wrt", scale[i]);
        titles[i].t = tex_load(path, 0);
        if (!titles[i].t) return -1;
        titles[i].cell_w = vita2d_texture_get_width(titles[i].t) / 16;
        titles[i].cell_h = vita2d_texture_get_height(titles[i].t) / 14;
        snprintf(path, sizeof(path), "app0:data/tex/font_t%d.wid", scale[i]);
        read_widths(path, titles[i].width);
    }
    t_body = tex_load("app0:data/tex/font_body.wrt", 0);
    t_paw = tex_load("app0:data/tex/paw4.wrt", 0);
    read_widths("app0:data/tex/font_body.wid", body_w);
    return t_body ? glass_init() : -1;
}

/* ------------------------------------------------------------ text */

static int glyph(unsigned char c) { return c < 32 ? 0 : c - 32; }

/* Which size of letters to use, and how much to stretch them. */
static const Letters *letters_for(float scale, float *stretch) {
    int i = scale <= 1 ? 0 : scale <= 2 ? 1 : 2;
    *stretch = scale / (i == 0 ? 1 : i == 1 ? 2 : 4);
    return &titles[i];
}

int title_width(const char *s, int scale) {
    float k, w = 0;
    const Letters *l = letters_for(scale, &k);
    for (const unsigned char *p = (const unsigned char *)s; *p; p++) w += l->width[glyph(*p)] * k;
    return (int)ceilf(w);
}

void title_draw_f(const char *s, float x, float y, float sx, float sy, unsigned color) {
    float kx, ky;
    const Letters *l = letters_for(sx, &kx);
    if (!l->t || sx <= 0 || sy <= 0) return;
    ky = kx * sy / sx;
    for (const unsigned char *p = (const unsigned char *)s; *p; p++) {
        int g = glyph(*p);
        /* The first three lines of a cell are room for accents on capitals. */
        if (*p != ' ')
            vita2d_draw_texture_tint_part_scale(l->t, x - kx, y - 3 * sy, (g % 16) * l->cell_w, (g / 16) * l->cell_h,
                                                l->cell_w, l->cell_h, kx, ky, color);
        x += l->width[g] * kx;
    }
}

void title_draw(const char *s, float x, float y, int scale, unsigned color) {
    title_draw_f(s, (int)x, (int)y, scale, scale, color);
}

void title_draw_shadow(const char *s, float x, float y, int scale, unsigned color, unsigned shadow) {
    title_draw(s, x, y + scale, scale, shadow);
    title_draw(s, x, y, scale, color);
}

int body_width(const char *s) {
    int w = 0;
    for (const unsigned char *p = (const unsigned char *)s; *p; p++) w += body_w[glyph(*p)];
    return w;
}

void body_draw(const char *s, float x, float y, unsigned color) {
    x = (int)x; /* whole dots keep small text sharp */
    y = (int)y;
    for (const unsigned char *p = (const unsigned char *)s; *p; p++) {
        int g = glyph(*p);
        if (*p != ' ')
            vita2d_draw_texture_tint_part_scale(t_body, x - 1, y, (g % 16) * 24, (g / 16) * 24, 24, 24, 1, 1, color);
        x += body_w[g];
    }
}

void body_draw_bold(const char *s, float x, float y, unsigned color) {
    body_draw(s, x, y, color);
    body_draw(s, x + 1, y, color);
}

void upper_latin1(char *s) {
    for (unsigned char *p = (unsigned char *)s; *p; p++) {
        if (*p >= 'a' && *p <= 'z') *p -= 32;
        else if (*p >= 0xE0 && *p <= 0xFE && *p != 0xF7) *p -= 32;
    }
}

typedef int (*measure_fn)(const char *s, int arg);
static int m_body(const char *s, int arg) { (void)arg; return body_width(s); }
static int m_title(const char *s, int arg) { return title_width(s, arg); }

static int wrap(const char *s, int maxw, char **out, int maxlines, char *buf, int bufsz, measure_fn m, int arg) {
    int n = 0, used = 0;
    const char *p = s;
    while (*p == ' ') p++;
    while (*p && n < maxlines) {
        /* junta palavras enquanto couberem; a primeira entra sempre */
        const char *best = NULL, *q = p;
        char tmp[512];
        for (;;) {
            const char *e = q;
            while (*e && *e != ' ') e++;
            int len = (int)(e - p);
            if (len >= (int)sizeof(tmp)) len = sizeof(tmp) - 1;
            memcpy(tmp, p, len);
            tmp[len] = 0;
            if (best && m(tmp, arg) > maxw) break;
            best = e;
            if (!*e) break;
            q = e + 1;
        }
        int len = (int)(best - p);
        /* one word that is wider than the line: cut it by letter */
        if (len > 0 && len < 512) {
            char tmp[512];
            memcpy(tmp, p, len);
            tmp[len] = 0;
            while (len > 1 && m(tmp, arg) > maxw) tmp[--len] = 0;
            best = p + len;
        }
        if (used + len + 4 > bufsz) break;
        memcpy(buf + used, p, len);
        buf[used + len] = 0;
        out[n++] = buf + used;
        used += len + 1;
        p = best;
        while (*p == ' ') p++;
    }
    /* text left over: dots at the end of the last line */
    if (*p && n > 0) {
        char *last = out[n - 1];
        int len = (int)strlen(last);
        char tmp[520];
        for (;;) {
            snprintf(tmp, sizeof(tmp), "%.*s...", len, last);
            if (m(tmp, arg) <= maxw || len == 0) break;
            while (len > 0 && last[len - 1] != ' ') len--;
            while (len > 0 && last[len - 1] == ' ') len--;
        }
        if (last + strlen(tmp) < buf + bufsz) {
            memcpy(last, tmp, strlen(tmp) + 1);
            /* the line got longer. That is safe only because it is the last one written to the buffer */
        }
    }
    return n;
}

int wrap_body(const char *s, int maxw, char **out, int maxlines, char *buf, int bufsz) {
    return wrap(s, maxw, out, maxlines, buf, bufsz, m_body, 0);
}

int wrap_title(const char *s, int scale, int maxw, char **out, int maxlines, char *buf, int bufsz) {
    return wrap(s, maxw, out, maxlines, buf, bufsz, m_title, scale);
}

/* ------------------------------------------------------------ formas */

void frame_rect(float x, float y, float w, float h, float t, unsigned c) {
    if (w >= 20 && h >= 20) {
        glass_ring(x, y, w, h, c);
        return;
    }
    vita2d_draw_rectangle(x, y, w, t, c);
    vita2d_draw_rectangle(x, y + h - t, w, t, c);
    vita2d_draw_rectangle(x, y + t, t, h - 2 * t, c);
    vita2d_draw_rectangle(x + w - t, y + t, t, h - 2 * t, c);
}

void halo_draw(float x, float y, float w, float h, int big, float alpha) { glass_glow(x, y, w, h, big, alpha); }

void paw_draw(float x, float y, float scale, float alpha) {
    if (!t_paw) return;
    float w = vita2d_texture_get_width(t_paw), h = vita2d_texture_get_height(t_paw);
    vita2d_draw_texture_tint_part_scale(t_paw, x, y, 0, 0, w, h, scale, scale, col_alpha(C_WHITE, alpha));
}
