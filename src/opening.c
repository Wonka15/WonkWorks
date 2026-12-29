/* 🟢 HOW IT WORKS: the candy factory you see when the store opens. The factory is one picture. Sweets and stars fly out
 * of its four chimneys and turn slowly, and two gears spin next to the pipe. Our own design, drawn by tools/make_art.py.
 * 🟣 BEGINNER TIP: SWEETS is how many fly at once. RISE is how many seconds one needs to reach the top. */
#include "opening.h"
#include "gfx.h"

#include <math.h>

#define SWEETS 20
#define RISE 7.0
#define SIZE 64 /* each little picture in candy.wrt is this wide */
#define GEAR 7  /* the last picture in candy.wrt */

static vita2d_texture *factory, *candy;

/* Loads both pictures. Without them the opening still works, only plainer. */
void opening_init(void) {
    factory = tex_load("app0:data/tex/opening.wrt", 0);
    candy = tex_load("app0:data/tex/candy.wrt", 0);
}

/* Draws one little picture around the point x, y. */
static void sweet(int picture, float x, float y, float scale, float turn, float alpha) {
    if (alpha <= 0.f) return;
    vita2d_draw_texture_part_tint_scale_rotate(candy, x, y, picture * SIZE, 0, SIZE, SIZE, scale, scale, turn,
                                               col_alpha(C_WHITE, alpha));
}

void opening_draw(double t, float alpha) {
    /* Where the chimneys end on the screen: across, down. */
    static const float chimney[4][2] = {{77, 292}, {158, 340}, {888, 276}, {806, 348}};
    if (alpha <= 0.f || t < 0) return;
    if (candy) {
        for (int i = 0; i < SWEETS; i++) {
            /* Each one starts a little later. "round" counts how often it has flown, so it looks different every time. */
            double life = t / RISE - i / (double)SWEETS;
            if (life < 0) continue;
            int round = (int)life, kind = i * 5 + round * 3, from = (i + round) % 4;
            float k = (float)(life - round);
            /* From the edges they drift a little to the middle, and sway. */
            float inward = from < 2 ? 1.f : -1.f;
            float x = chimney[from][0] + inward * k * k * (60.f + (kind * 37) % 110) + sinf(k * 7.f + i) * 14.f * k;
            float y = chimney[from][1] - k * 330.f;
            float shown = fminf(1.f, k * 9.f) * fminf(1.f, (1.f - k) * 3.f);
            sweet(kind % GEAR, x, y, .34f + .26f * fminf(1.f, k * 3.f), sinf((float)t * .8f + i) * .7f, shown * alpha * .9f);
        }
    }
    if (factory) tex_draw(factory, 0, SCR_H - 300, SCR_W, 300, col_alpha(C_WHITE, alpha));
    if (candy) {
        sweet(GEAR, 462, 505, .62f, (float)t * .9f, alpha);
        sweet(GEAR, 498, 519, .46f, (float)-t * 1.2f + .4f, alpha);
    }
}
