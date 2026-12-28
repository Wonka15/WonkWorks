/* 🟢 HOW IT WORKS: remembers what the store installed. */
#ifndef WS_REGISTRY_H
#define WS_REGISTRY_H

/* What WonkWorks installed or downloaded, saved in ux0:data/WonkWorks/installed.txt. It tells if something is
 * installed, up to date or old. */

#define MAX_REG 128

typedef struct {
    char slug[48];
    int dl;              /* which download of the project */
    int kind;            /* DL_VPK, DL_TRANS, DL_PLUGIN, DL_FILE */
    char version[24];    /* the installed version (what store.json said at that time) */
    char name[96];
    char path[160];      /* onde ficou: ux0:app/TID, ux0:rePatch/TID, ux0:Downloads/arquivo */
    long long when;      /* seconds since 2000, only for sorting */
} RegEntry;

void reg_load(void);
void reg_set(const char *slug, int dl, int kind, const char *version, const char *name, const char *path);
RegEntry *reg_find(const char *slug, int dl);
int reg_count(void);
RegEntry *reg_get(int i);

#endif
