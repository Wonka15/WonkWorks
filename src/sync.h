#ifndef WS_SYNC_H
#define WS_SYNC_H

#include "catalog.h"

/* 🟢 HOW IT WORKS: the store reads its catalog and pictures from the public/ folder of this repository.
 * tools/store_db.py makes that folder from the database in store/. */
#define STORE_BASE "https://raw.githubusercontent.com/Wonka15/WonkWorks/main/public/"
#define STORE_JSON STORE_BASE "store.json"
#define STORE_CACHE_JSON WS_CACHE "/store.json"
#define RELEASE_API "https://api.github.com/repos/Wonka15/WonkWorks/releases/latest"
#define RELEASE_ASSET "WonkWorks.vpk"

enum { SYNC_IDLE, SYNC_RUNNING, SYNC_READY, SYNC_OFFLINE, SYNC_FAIL };

/* Metadata only: missing artwork never blocks catalog availability. */
void sync_start(void);
/* Nonblocking, deduplicated request for visible artwork; cache persists. */
void sync_request_image(const char *rel);
int sync_state(void);
/* Metadata progress (0..1). */
float sync_progress(void);
/* If it finished with new data, copies it to dst (and app) and gives back how many projects. Otherwise -1. */
int sync_take(Post *dst, int max, AppRelease *app);
/* Reads store.json from the memory card (opens fast, works without internet). */
int store_load_cache(Post *dst, int max, AppRelease *app);

#endif
