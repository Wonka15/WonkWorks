/* 🟢 HOW IT WORKS: the sound functions the rest of the app can call. */
#ifndef WS_AUDIO_H
#define WS_AUDIO_H

/* Makes every sound effect with math while it plays: pulse, triangle, noise and echo. No sound files are needed. */

void audio_init(void);
void audio_start_music_after_first_frame(void); /* lets music start after the first picture of the home screen */
void audio_set_enabled(int on);   /* efeitos sonoros */
int audio_enabled(void);
/* IDs 0..4 retain saved preferences; 5 Darkness (default), 6 Dawn. */
#define AUDIO_OST_COUNT 7
void audio_set_ost_mode(int mode);
int audio_ost_mode(void);
void audio_ost_refresh_clock(void);
void audio_set_music(int on);     /* background music (loops) */
int audio_music(void);
void sfx(const char *name);
void sfx_letter(int i);  /* the notes of the logo's letters */
void sfx_mos(int k);     /* the cover getting sharp (mos0..7) */

#endif
