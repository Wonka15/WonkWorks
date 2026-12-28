#ifndef WS_GLASS_H
#define WS_GLASS_H

#include "gfx.h"

/* 🟢 HOW IT WORKS: the see-through look. A navy wallpaper is drawn first, and every panel is a few small pictures
 * stretched over it: a clear pane, a bright polished rim and a soft shadow. There is no live blur: the wallpaper is
 * already soft, so clear glass over it looks frosted, and the Vita has almost nothing to calculate.
 * 🟣 BEGINNER TIP: tools/make_art.py draws the pictures. The strength of the glass is in glass_rect in glass.c. */

/* Same order as icons() in tools/make_art.py. ICO_SYNC is eight pictures, for the spinning. */
enum { ICO_SYNC, ICO_DOWNLOAD = 8, ICO_SOUND, ICO_MUTE, ICO_GEAR, ICO_SEARCH, ICO_NOTE, ICO_SPARK, ICO_CROSS, ICO_CIRCLE,
       ICO_TRIANGLE, ICO_SQUARE, ICO_PAD, ICO_PLAY, ICO_LEFT, ICO_RIGHT, ICO_WARN, ICO_TROPHY };

/* What the glass lies on. PAGE is clear. OVER is for popups: they cover text, so they let less through. */
enum { GLASS_PAGE, GLASS_OVER };

int glass_init(void);
void glass_layer(int layer);
void glass_wallpaper(float scroll, float alpha);
/* Draws a box. Its color decides what it is made of: see glass.c. */
void glass_rect(float x, float y, float w, float h, unsigned c);
void glass_ring(float x, float y, float w, float h, unsigned c);
void glass_glow(float x, float y, float w, float h, int big, float alpha);
void glass_dim(float alpha);
void glass_bar(float x, float y, float w, float h, float k, unsigned c);
void glass_icon(int icon, float x, float y, float size, unsigned c);
/* A picture with round corners: top is the radius of the two upper ones, bottom of the lower ones. */
void glass_picture(vita2d_texture *t, float x, float y, float w, float h, float top, float bottom, unsigned tint);

#endif
