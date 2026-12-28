/* 🟢 HOW IT WORKS: a tiny second app that installs a new version of the store while the store is closed, then opens
 * it again. */
/* 🔴 DEBUG: It must stay small and only ever replace WonkWorks itself. */
/* WonkWorks Updater (WNKI00002). The store downloads its new version, unpacks it in ux0:data/WonkWorks/pkg (with
 * head.bin), installs this updater and opens it, which closes the store. Now the store is closed, so it can be
 * installed over and opened again. The updater of VitaShell (GPLv3) works the same way. */
#include <psp2/appmgr.h>
#include <psp2/kernel/processmgr.h>
#include <psp2/kernel/threadmgr.h>
#include <psp2/promoterutil.h>
#include <psp2/sysmodule.h>
#include <vita2d.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <psp2/io/fcntl.h>
#include <psp2/io/stat.h>
#include <stdio.h>
#include <string.h>
#include <math.h>

#define PKG "ux0:data/WonkWorks/pkg"
#define MAIN_TITLE "WNKI00001"

static volatile int busy = 1;
static vita2d_texture *brand_paw, *wall, *font[2];   /* small and big letters, from tools/make_art.py */
static unsigned char width[2][224];

static vita2d_texture *load_wrt(const char *path) {
    FILE *f = fopen(path, "rb");
    if (!f) return NULL;
    unsigned char hd[8];
    if (fread(hd, 1, 8, f) != 8 || memcmp(hd, "WRT1", 4)) { fclose(f); return NULL; }
    int w = hd[4] | hd[5] << 8, h = hd[6] | hd[7] << 8;
    size_t n = (size_t)w * h * 4;
    unsigned char *px = malloc(n);
    if (!px || fread(px, 1, n, f) != n) { free(px); fclose(f); return NULL; }
    fclose(f);
    vita2d_texture *t = vita2d_create_empty_texture_format(w, h, SCE_GXM_TEXTURE_FORMAT_U8U8U8U8_ABGR);
    if (t) {
        unsigned char *dst = vita2d_texture_get_datap(t);
        unsigned stride = vita2d_texture_get_stride(t);
        for (int y = 0; y < h; y++) memcpy(dst + y * stride, px + (size_t)y * w * 4, (size_t)w * 4);
        vita2d_texture_set_filters(t, SCE_GXM_TEXTURE_FILTER_LINEAR, SCE_GXM_TEXTURE_FILTER_LINEAR);
    }
    free(px);
    return t;
}

static void load_font(int big, const char *picture, const char *widths) {
    font[big] = load_wrt(picture);
    FILE *f = fopen(widths, "rb");
    if (!f || fread(width[big], 1, 224, f) != 224) memset(width[big], 12, 224);
    if (f) fclose(f);
}

static float brand_width(const char *s, int big) {
    float w = 0;
    for (; *s; s++) w += width[big][(unsigned char)*s - 32];
    return w;
}

static void brand_char(char c, float x, float y, int big, uint32_t color) {
    if (!font[big] || c == ' ') return;
    int g = (unsigned char)c - 32, w = vita2d_texture_get_width(font[big]) / 16, h = vita2d_texture_get_height(font[big]) / 14;
    vita2d_draw_texture_tint_part_scale(font[big], x, y, (g % 16) * w, (g / 16) * h, w, h, 1, 1, color);
}

static void brand_text(const char *s, float x, float y, int big, uint32_t color) {
    for (; *s; s++) {
        brand_char(*s, x, y, big, color);
        x += width[big][(unsigned char)*s - 32];
    }
}

static void draw_wall(void) {
    if (!wall) return;
    float w = vita2d_texture_get_width(wall), h = vita2d_texture_get_height(wall);
    vita2d_draw_texture_tint_part_scale(wall, 0, 0, 0, 0, w, h * .85f, 960 / w, 640 / h, RGBA8(255, 255, 255, 255));
}

static void draw_paw(float x, float y, float scale) {
    if (!brand_paw) return;
    float w = vita2d_texture_get_width(brand_paw), h = vita2d_texture_get_height(brand_paw);
    vita2d_draw_texture_tint_part_scale(brand_paw, x, y, 0, 0, w, h, scale, scale, RGBA8(255, 255, 255, 255));
}

static int load_paf(void) {
    /* Like VitaShell: the fourth value is {size of the struct, &result, -1, -1}. With {1, &result, 0, 0} the
     * system refuses with 0x805A10FE. */
    static uint32_t argp[] = {0x180000, -1, -1, 1, -1, -1};
    int result = -1;
    uint32_t buf[4];
    buf[0] = sizeof(buf);
    buf[1] = (uint32_t)&result;
    buf[2] = -1;
    buf[3] = -1;
    return sceSysmoduleLoadModuleInternalWithArg(SCE_SYSMODULE_INTERNAL_PAF, sizeof(argp), argp, (SceSysmoduleOpt *)buf);
}

static void unload_paf(void) {
    uint32_t buf[4] = {0, 0, 0, 0};
    sceSysmoduleUnloadModuleInternalWithArg(SCE_SYSMODULE_INTERNAL_PAF, 0, NULL, (SceSysmoduleOpt *)buf);
}

static int promote(const char *path) {
    int r = load_paf();
    if (r < 0) return r;
    r = sceSysmoduleLoadModuleInternal(SCE_SYSMODULE_INTERNAL_PROMOTER_UTIL);
    if (r >= 0) {
        r = scePromoterUtilityInit();
        if (r >= 0) {
            r = scePromoterUtilityPromotePkgWithRif(path, 1); /* like VitaShell */
            scePromoterUtilityExit();
        }
        sceSysmoduleUnloadModuleInternal(SCE_SYSMODULE_INTERNAL_PROMOTER_UTIL);
    }
    unload_paf();
    return r;
}

/* The original updater removed an old Wolff's Store here. WonkWorks must never delete another app, so it is gone. */

/* The Vita doesn't say how far an install is, so the bar only shows that something is happening. */
static int anim(SceSize a, void *b) {
    (void)a;
    (void)b;
    int f = 0;
    while (busy) {
        vita2d_start_drawing();
        vita2d_clear_screen();
        draw_wall();
        /* A 25% smaller paw, centered 22 px higher in the updater UI. */
        if (brand_paw) {
            /* Animated pulse and slight floating motion keep the logo alive. */
            const float scale = 1.5f + .06f * (1.f + sinf(f * .07f));
            float w = vita2d_texture_get_width(brand_paw);
            draw_paw((960.f - w * scale) / 2.f,
                     40.f - 3.f * sinf(f * .045f), scale);
        }
        const char *brand = "WonkWorks";
        float x = (960 - brand_width(brand, 1)) / 2;
        for (int i = 0; brand[i]; i++) {
            float wave = sinf(f * .09f - i * .5f);
            brand_char(brand[i], x, 206 - (wave > 0 ? wave * 7 : 0), 1, RGBA8(255, 255, 255, 255));
            x += width[1][(unsigned char)brand[i] - 32];
        }
        const char *status = "Installing the update...";
        brand_text(status, (960 - brand_width(status, 0)) / 2, 278, 0, RGBA8(206, 224, 255, 255));
        /* The system doesn't say how far it is, so a light slides back and forth. */
        vita2d_draw_rectangle(300, 340, 360, 4, RGBA8(190, 215, 255, 50));
        vita2d_draw_rectangle(300 + 270 * (.5f - .5f * cosf(f * .04f)), 340, 90, 4, RGBA8(134, 200, 255, 255));
        vita2d_end_drawing();
        vita2d_swap_buffers();
        f++;
    }
    return 0;
}

int main(void) {
    sceAppMgrDestroyOtherApp();
    vita2d_init();
    vita2d_set_clear_color(RGBA8(5, 13, 38, 255));
    brand_paw = load_wrt("app0:data/tex/paw4.wrt");
    wall = load_wrt("app0:data/tex/wallpaper.wrt");
    load_font(0, "app0:data/tex/font_t2.wrt", "app0:data/tex/font_t2.wid");
    load_font(1, "app0:data/tex/font_t4.wrt", "app0:data/tex/font_t4.wid");
    SceUID th = sceKernelCreateThread("anim", anim, 0x10000100, 0x4000, 0, 0, NULL);
    if (th >= 0) sceKernelStartThread(th, 0, NULL);
    sceKernelDelayThread(300 * 1000);
    int r = promote(PKG);
    {   /* writes to the same log as the store */
        char line[96];
        int n = snprintf(line, sizeof(line), "updater: instalação da atualização -> 0x%08X\r\n", r);
        sceIoMkdir("ux0:data/WonkWorks/logs", 0777);
        SceUID fd = sceIoOpen("ux0:data/WonkWorks/logs/wonkworks.log", SCE_O_WRONLY | SCE_O_CREAT | SCE_O_APPEND, 0777);
        if (fd >= 0) {
            sceIoWrite(fd, line, n);
            sceIoClose(fd);
        }
    }
    busy = 0;
    sceKernelDelayThread(100 * 1000);
    if (r < 0) {
        /* A failed promotion must never be advertised as an updated Store. */
        vita2d_start_drawing();
        vita2d_clear_screen();
        draw_wall();
        const char *sorry = "The update could not be installed.";
        brand_text(sorry, (960 - brand_width(sorry, 0)) / 2, 260, 0, RGBA8(255, 125, 125, 255));
        vita2d_end_drawing();
        vita2d_swap_buffers();
        sceKernelDelayThread(3500 * 1000);
        sceKernelExitProcess(1);
    }

    /* Keep this reusable updater installed, instead of asking Store to
     * delete it during its foreground session. The next upgrade overwrites
     * the helper in place without a destructive SceShell LiveArea refresh. */
    /* Wait for SceShell registration. For psgm:play URIs the VitaSDK
     * explicitly documents 0x20000 to launch the app. 0xFFFFF opens
     * LiveArea, which caused the observed return instead of reopening. */
    sceKernelDelayThread(1600 * 1000);
    vita2d_wait_rendering_done();
    {
        char line[112];
        int n = snprintf(line, sizeof(line),
                         "updater: handing off to Store with shell URI\r\n");
        SceUID fd = sceIoOpen("ux0:data/WonkWorks/logs/wonkworks.log",
                            SCE_O_WRONLY | SCE_O_CREAT | SCE_O_APPEND, 0777);
        if (fd >= 0) { sceIoWrite(fd, line, n); sceIoClose(fd); }
    }
    int launched = sceAppMgrLaunchAppByUri(0x20000, "psgm:play?titleid=" MAIN_TITLE);
    {
        char line[120];
        int n = snprintf(line, sizeof(line),
                         "updater: direct Store launch returned 0x%08X\r\n", launched);
        SceUID fd = sceIoOpen("ux0:data/WonkWorks/logs/wonkworks.log",
                             SCE_O_WRONLY | SCE_O_CREAT | SCE_O_APPEND, 0777);
        if (fd >= 0) { sceIoWrite(fd, line, n); sceIoClose(fd); }
    }
    if (launched >= 0) sceKernelExitProcess(0);
    /* Keep the updater alive on launch failure for visible diagnosis. */
    return launched;
}
