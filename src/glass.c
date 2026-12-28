/* 🟢 HOW IT WORKS: draws the see-through boxes, the glow, the bars and the icons. glass.h explains the idea. */
/* 🟣 BEGINNER TIP: to make the glass clearer or stronger, change the last numbers in glass_rect. */
#include "glass.h"

#include <math.h>

#define RADIUS 24      /* The corner size in the pictures. The biggest corner on screen. */
#define ICON_SIZE 32
#define ICON_COUNT 25
#define WALL_H 640.f   /* The wallpaper is taller than the screen, so it can move a little when you scroll. */
#define RGB(c) ((c) & 0x00FFFFFF)
#define IS(c, name) (RGB(c) == RGB(name))

static vita2d_texture *wall, *solid, *pane, *rim, *ring, *shadow, *glow[2], *icon_sheet;
static int over;
static float wall_y;

int glass_init(void) {
    wall = tex_load("app0:data/tex/wallpaper.wrt", 0);
    solid = tex_load("app0:data/tex/glass_solid.wrt", 0);
    pane = tex_load("app0:data/tex/glass_pane.wrt", 0);
    rim = tex_load("app0:data/tex/glass_rim.wrt", 0);
    ring = tex_load("app0:data/tex/glass_ring.wrt", 0);
    shadow = tex_load("app0:data/tex/glass_shadow.wrt", 0);
    glow[0] = tex_load("app0:data/tex/glass_glow16.wrt", 0);
    glow[1] = tex_load("app0:data/tex/glass_glow28.wrt", 0);
    icon_sheet = tex_load("app0:data/tex/icons.wrt", 0);
    return wall && solid && pane && rim && ring && shadow && glow[0] && glow[1] && icon_sheet ? 0 : -1;
}

void glass_layer(int layer) { over = layer; }

/* 🟢 HOW IT WORKS: cuts a small picture in nine. Corners keep their shape, the rest stretches to any size.
 * out is how far the picture reaches outside the box (shadows and glows). */
static void nine(vita2d_texture *t, float out, float x, float y, float w, float h, unsigned c) {
    if (!t || !(c >> 24) || w < 2 || h < 2 || x > SCR_W + out || y > SCR_H + out || x + w + out < 0 || y + h + out < 0) return;
    float r = fminf(RADIUS, fminf(w, h) / 2), s = r / RADIUS;
    float cut = out + RADIUS, size = vita2d_texture_get_width(t), side = cut * s, reach = out * s;
    float px[3] = {x - reach, x + r, x + w - r}, py[3] = {y - reach, y + r, y + h - r};
    float pw[3] = {side, w - 2 * r, side}, ph[3] = {side, h - 2 * r, side};
    /* 🔴 DEBUG: the middle is read from the inner dots only. Reading its edge would smear the corners into it. */
    int empty = t == rim || t == ring || t == glow[0] || t == glow[1]; /* nothing in the middle: don't draw it */
    float tx[3] = {0, size / 2 - 1, size - cut}, tw[3] = {cut, 2, cut};
    for (int j = 0; j < 3; j++)
        for (int i = 0; i < 3; i++)
            if (pw[i] > .01f && ph[j] > .01f && !(empty && i == 1 && j == 1))
                vita2d_draw_texture_tint_part_scale(t, px[i], py[j], tx[i], tx[j], tw[i], tw[j], pw[i] / tw[i], ph[j] / tw[j], c);
}

/* A picture cut to round corners, as a fan of triangles. u and v choose which part of the picture is used. */
static void fan(vita2d_texture *t, float x, float y, float w, float h, float top, float bottom,
                float u0, float v0, float u1, float v1, unsigned tint) {
    enum { STEPS = 6, COUNT = 4 * (STEPS + 1) + 2 };
    if (!t || w < 2 || h < 2 || x > SCR_W || y > SCR_H || x + w < 0 || y + h < 0) return;
    /* 🔴 DEBUG: the graphics chip reads these after we return, so they must live in vita2d's memory, not on the stack. */
    vita2d_texture_vertex *v = vita2d_pool_memalign(COUNT * sizeof(*v), sizeof(*v));
    if (!v) return;
    float limit = fminf(w, h) / 2;
    top = fminf(top, limit);
    bottom = fminf(bottom, limit);
    float cx[4] = {x + w - top, x + w - bottom, x + bottom, x + top}, cy[4] = {y + top, y + h - bottom, y + h - bottom, y + top};
    int n = 0;
    v[n].x = x + w / 2;
    v[n++].y = y + h / 2;
    for (int corner = 0; corner < 4; corner++) {
        float r = corner == 0 || corner == 3 ? top : bottom;
        for (int i = 0; i <= STEPS; i++) {
            float a = 1.5707963f * (corner + (float)i / STEPS);
            v[n].x = cx[corner] + r * sinf(a);
            v[n++].y = cy[corner] - r * cosf(a);
        }
    }
    v[n].x = v[1].x;
    v[n++].y = v[1].y;
    for (int i = 0; i < n; i++) {
        v[i].z = .5f;
        v[i].u = u0 + (u1 - u0) * (v[i].x - x) / w;
        v[i].v = v0 + (v1 - v0) * (v[i].y - y) / h;
    }
    vita2d_draw_array_textured(t, SCE_GXM_PRIMITIVE_TRIANGLE_FAN, v, n, tint);
}

void glass_picture(vita2d_texture *t, float x, float y, float w, float h, float top, float bottom, unsigned tint) {
    fan(t, x, y, w, h, top, bottom, 0, 0, 1, 1, tint);
}

void glass_wallpaper(float scroll, float alpha) {
    wall_y = fmaxf(0, fminf(WALL_H - SCR_H, scroll * .07f));
    if (!wall) return;
    float w = vita2d_texture_get_width(wall), h = vita2d_texture_get_height(wall);
    vita2d_draw_texture_tint_part_scale(wall, 0, 0, 0, wall_y * h / WALL_H, w, h * SCR_H / WALL_H, SCR_W / w, WALL_H / h,
                                        col_alpha(C_WHITE, alpha));
}

/* The same bit of wallpaper that is behind this box, so a popup looks see-through but hides the text under it. */
static void frost(float x, float y, float w, float h, float alpha) {
    float r = fminf(RADIUS, fminf(w, h) / 2) - .5f;
    fan(wall, x, y, w, h, r, r, x / SCR_W, (y + wall_y) / WALL_H, (x + w) / SCR_W, (y + h + wall_y) / WALL_H, col_alpha(C_WHITE, alpha));
}

/* 🟢 HOW IT WORKS: the color says what a box is made of, so the rest of the app only has to say what it wants:
 * C_PANEL card or popup, C_DARK or C_BTN control, C_NIGHT label on a picture, C_LINE thin line, C_SH1 and C_SH2 nothing
 * (glass has a soft shadow of its own), and any other color is a plain filled shape.
 * 🟣 BEGINNER TIP: the last number in each RGBA8 below is how strong the glass is, from 0 to 255. */
void glass_rect(float x, float y, float w, float h, unsigned c) {
    float a = (c >> 24) / 255.f;
    float small = fminf(w, h);
    if (IS(c, C_SH1) || IS(c, C_SH2) || a <= 0) return;
    if (IS(c, C_LINE) && small <= 5) {
        unsigned line = col_alpha(RGBA8(190, 215, 255, 52), a);
        if (w > h) vita2d_draw_rectangle(x, y + (int)(h / 2), w, 1, line);
        else vita2d_draw_rectangle(x + (int)(w / 2), y, 1, h, line);
        return;
    }
    if (small < 8) {
        vita2d_draw_rectangle(x, y, w, h, c);
        return;
    }
    if (IS(c, C_PANEL)) {
        nine(shadow, 28, x, y + 8, w, h, col_alpha(RGBA8(0, 4, 20, 120), a));
        if (over) frost(x, y, w, h, a);
        nine(pane, 0, x, y, w, h, col_alpha(RGBA8(150, 184, 255, 54), a));
        nine(rim, 0, x, y, w, h, col_alpha(RGBA8(222, 236, 255, 200), a));
    } else if (IS(c, C_DARK) || IS(c, C_BTN) || IS(c, C_LINE)) {
        nine(pane, 0, x, y, w, h, col_alpha(RGBA8(168, 200, 255, IS(c, C_LINE) ? 34 : 58), a));
        nine(rim, 0, x, y, w, h, col_alpha(RGBA8(222, 236, 255, 170), a));
    } else if (IS(c, C_NIGHT)) {
        nine(solid, 0, x, y, w, h, col_alpha(RGBA8(8, 20, 58, 196), a));
        nine(rim, 0, x, y, w, h, col_alpha(RGBA8(222, 236, 255, 170), a));
    } else {
        nine(solid, 0, x, y, w, h, IS(c, C_WHITE) ? col_alpha(c, .95f) : c);
    }
}

void glass_ring(float x, float y, float w, float h, unsigned c) { nine(ring, 0, x, y, w, h, c); }

/* The box here includes the glow around it: 28 dots on each side when big, else 16. */
void glass_glow(float x, float y, float w, float h, int big, float alpha) {
    float out = big ? 28 : 16;
    nine(glow[big ? 1 : 0], out, x + out, y + out, w - 2 * out, h - 2 * out, col_alpha(RGBA8(120, 184, 255, 235), alpha));
}

void glass_dim(float alpha) { vita2d_draw_rectangle(0, 0, SCR_W, SCR_H, col_alpha(RGBA8(2, 7, 24, 190), alpha)); }

/* A round progress bar. k goes from 0 to 1. */
void glass_bar(float x, float y, float w, float h, float k, unsigned c) {
    float a = (c >> 24) / 255.f;
    k = fmaxf(0, fminf(1, k));
    nine(solid, 0, x, y, w, h, col_alpha(RGBA8(4, 12, 40, 120), a));
    nine(ring, 0, x, y, w, h, col_alpha(RGBA8(190, 215, 255, 60), a));
    if (k > 0) nine(solid, 0, x, y, fmaxf(h, w * k), h, c);
}

void glass_icon(int icon, float x, float y, float size, unsigned c) {
    if (!icon_sheet || icon < 0 || icon >= ICON_COUNT) return;
    vita2d_draw_texture_tint_part_scale(icon_sheet, x, y, icon * ICON_SIZE, 0, ICON_SIZE, ICON_SIZE, size / ICON_SIZE, size / ICON_SIZE, c);
}
