/* 🟢 HOW IT WORKS: plays a video full screen. */
#ifndef WS_VIDEO_H
#define WS_VIDEO_H

/* Plays a video inside the app (sceAvPlayer). The .mp4 (H.264 + AAC, up to 960x544) is downloaded first, then
 * played full screen. */

enum { VID_OFF, VID_LOADING, VID_PLAYING, VID_PAUSED, VID_ERROR };

/* starts: downloads it if needed, then plays */
void video_open(const char *url, const char *slug);
void video_close(void);
int video_state(void);
float video_load_progress(void);  /* 0..1 enquanto baixa */
const char *video_error(void);
void video_toggle_pause(void);
void video_seek(int seconds);      /* relativo */
/* call this every frame: updates and draws it full screen */
void video_draw(void);
/* position and length in ms (0 when unknown) */
unsigned long long video_time_ms(void);

#endif
