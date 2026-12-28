/* 🟢 HOW IT WORKS: unpacking and installing. */
#ifndef WS_INSTALL_H
#define WS_INSTALL_H

#include "net.h"
#include "fsutil.h"

#define WS_PKG_TMP   WS_DATA "/pkg_tmp"  /* the project VPK that is being installed */
#define WS_PKG_SELF  WS_DATA "/pkg"      /* an update of the store itself (the updater installs it) */
#define WS_PKG_UPD   WS_DATA "/updater_pkg"

/* Unpacks a zip or VPK into dst. If strip is not NULL, these beginnings are cut from every path (such as
 * "rePatch/PCSE00584/"). pr->done and total count files. 0 = ok. */
int inst_extract(const char *zip, const char *dst, const char **strip, int nstrip, NetProgress *pr);
long long inst_archive_bytes(const char *zip); /* Unpacked size, -1 on invalid archive/overflow. */
int inst_extract_password(const char *zip, const char *dst, const char **strip, int nstrip,
                          const char *password, NetProgress *pr);
int inst_make_head_bin(const char *pkg_dir);
int inst_promote(const char *pkg_dir);
int inst_delete(const char *titleid);
/* A whole VPK: unpacks it into WS_PKG_TMP, makes head.bin and installs it. */
int inst_install_vpk(const char *vpk, NetProgress *pr, volatile int *phase);
const char *inst_error(void);
const char *inst_last_titleid(void); /* the TITLE_ID of the last installed VPK */

#endif
