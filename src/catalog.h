/* 🟢 HOW IT WORKS: what the app knows about one project (Post) and one download (Download). */
#ifndef WS_CATALOG_H
#define WS_CATALOG_H

/* One struct for every project in the store. Text is Latin-1: the letter pictures have characters 32 to 255. */

enum { LANG_EN = 0, LANG_PT = 1 };
enum { CAT_PORTS, CAT_TOOLS, CAT_TRANS, CAT_REVIEWS, CAT_COUNT };
enum { SUB_APP, SUB_TOOL, SUB_MOD, SUB_PLUGIN, SUB_NEWS, SUB_REVIEW, SUB_POLL, SUB_COUNT };
enum { GRP_DOING, GRP_DONE, GRP_NEXT, GRP_OTHERS, GRP_COUNT };
enum { BLK_SEC, BLK_PARA, BLK_ITEM };

#define MAX_POSTS 128
#define MAX_BLOCKS 96
#define MAX_PAIRS 24

typedef struct { int type; char *text; } Block;
typedef struct { char *a, *b, *c; int pct; } Pair; /* info: a|b; link: a|b(url); bar: a|pct|c */

typedef struct {
    char *title, *tag, *status, *desc, *feature, *bars_title, *about;
    Block blocks[MAX_BLOCKS]; int nblocks;
    Pair bars[MAX_PAIRS]; int nbars;
    Pair info[MAX_PAIRS]; int ninfo;
    Pair links[MAX_PAIRS]; int nlinks;
    Pair srcs[MAX_PAIRS]; int nsrcs;    /* caixa Source */
    Pair clock[MAX_PAIRS]; int nclock;  /* caixa Clock recomendado */
} PostText;

enum { DL_VPK, DL_TRANS, DL_PLUGIN, DL_FILE, DL_DATA, DL_APP_FILES, DL_TAI_PLUGIN }; /* DL_DATA: a zip that is unpacked into ux0:data/ */
#define MAX_DLS 8
#define MAX_MIRRORS 3
#define MAX_SHOTS 16

typedef struct {
    int type;
    char *name, *url, *version, *file, *instr, *plugin, *advisory_plugin;
    char *mirrors[MAX_MIRRORS]; int nmirrors;
    char *password;  /* optional password for encrypted ZIP translation */
    long long size;
    int needs_data;
    int re4_mode; /* 1 multipart, 2 HD pack, 3 restore original */
    char re4_hash[65];
    char data_root[96],data_sha256[65]; /* optional generic background metadata */
    char tids[8][10];
    int ntids;
} Download;

typedef struct {
    char slug[48];
    int cat, subcat, group, feat, pixel, progress, cover, shots;
    char poll_id[48], poll_question[192], poll_starts_at[32], poll_ends_at[32];
    char poll_options[8][112];
    char poll_question_en[192], poll_options_en[8][112];
    int poll_count;
    int poll_closed, poll_has_counts, poll_total, poll_votes[8];
    long long github_downloads_total; /* -1: GitHub total not available */
    char date[16];       /* published on, YYYY-MM-DD */
    char updated[16];    /* last change, empty when there is none */
    char *video;
    int trophies;     /* has trophies */
    char *author;     /* who made it (can be empty) */
    int news_kind;    /* 0=none, 1=Release, 2=Update (not an install status) */
    char *qr, *qr_url; /* the QR code that opens the game on a phone, see qr.h. NULL when there is none */
    char *video_file; /* an .mp4 that plays inside the app (empty: opens YouTube) */
    PostText t[2];
    /* pictures in the memory card's cache. Empty: use the ones in the VPK */
    char *cover_url, *download_icon_url, *shot_url[MAX_SHOTS];
    char *shot_full_url[MAX_SHOTS]; /* optional screen-resolution screenshot */
    char notification_titleid[10];
    Download dls[MAX_DLS];
    int ndls;
} Post;

extern Post g_posts[MAX_POSTS];
extern int g_nposts;

int catalog_load(const char *path);
/* Reads store.json into out[] and app. Gives back how many projects there are, or -1. */
typedef struct {
    char version[24], url[512], notes[512];
    long long size;
} AppRelease;
int store_parse(const char *json_text, Post *out, int max, AppRelease *app);
/* where a picture from store.json is on the memory card ("store/name/cover-1a2b.png" -> ux0:data/.../cache/...) */
void store_cache_path(const char *rel, char *out, int n);
int catalog_featured(void);

#endif
