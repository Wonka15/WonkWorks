# Install a game from WonkWorks

The games of Wonka15 need one small plugin called **kubridge**. You set it up **once**. After that, every game installs straight from the store.

## Before you start

- A PS Vita or PS TV that can already run homebrew. If yours can't, do [this guide](https://vita.hacks.guide/) first
- **VitaShell** on the Vita. That is the file manager used below
- A computer and a USB cable

## Part 1: Set up kubridge (only once)

**Is it already there?** Many Vita games need it.

1. Open VitaShell, go to `ux0:` and look for a folder `tai` with `config.txt` inside. If it isn't there, use `ur0:`, `tai`, `config.txt`.
2. Press **X** to open it. If a line ends in `kubridge.skprx`, press **circle** and go to Part 2. Adding it twice causes trouble.

**Copy the plugin:**

1. On your computer, download `kubridge.skprx` from [this page](https://github.com/bythos14/kubridge/releases/latest).
2. Connect the Vita with the USB cable, open VitaShell and press **SELECT**. Copy the file into the folder `data`. Eject it, and press **circle**.
3. In VitaShell, go to `ux0:`, `data`, and highlight `kubridge.skprx`. Press **triangle** and choose **Copy**.
4. Go to `ur0:`, `tai`, press **triangle** and choose **Paste**.

**Add it to the list:**

1. Make a spare copy of `config.txt` first. If something goes wrong, you can put it back.
2. Open `config.txt` with **X** and highlight the line that says `*KERNEL`.
3. Press **triangle**, choose **Insert empty line**, press **X** on the new line, and type exactly `ur0:tai/kubridge.skprx`
4. Press **circle** until it asks to save, then press **X**.

It should now look like this. Leave other lines alone.

```
*KERNEL
ur0:tai/kubridge.skprx
```

**Restart the Vita.** If you have to run HENlo or h-encore after every restart, run it now.

## Part 2: Install the game

1. Open WonkWorks, press **triangle** to sync, and choose a game.
2. Press the download button and wait. A warning about **extended permissions** is expected.
3. The game is on your home screen. The first start can take a minute or two.

## Something went wrong?

| What happens | Try this |
| --- | --- |
| The game closes right away | Kubridge is not running. Check the spelling, that you edited the right `config.txt`, and that you restarted |
| It can't be installed | Open the Vita's **Settings > HENkaku Settings** and turn on **Enable Unsafe Homebrew** |
| Other plugins stopped working | Put your spare copy of `config.txt` back and restart |
| It still doesn't work | [Tell us](https://github.com/Wonka15/WonkWorks/issues): which game, which Vita, and what you see |
