# How the store gets games from private repositories

The code of the games is private. The store only gets the finished `.vpk` files:

1. A game's own repository builds its `.vpk` and keeps it on its branch `downloads`.
2. The button **[Collect the games](../../../actions/workflows/collect.yml)** fetches all of them with a **read-only key**, checks them, and puts them on
   the branch `files` here. It also looks by itself once a day.
3. The Vita app downloads them from there. The app has no key inside.

## The key

It is saved under **Settings > Secrets and variables > Actions** as `STORE_KEY`. Nobody can read it there, not even you.

🔴 **Never** paste the key into a file, a chat, or an issue. This repository is public.

**Make a new one when it has run out:**

1. Open [github.com/settings/personal-access-tokens/new](https://github.com/settings/personal-access-tokens/new)
2. **Token name:** `WonkWorks store`. **Expiration:** one year
3. **Repository access:** Only select repositories. Pick the seven Vita games: `gultchknights1`, `Gravity-Bunny-Blitz-`, `rainline`, `kickflip-bay`,
   `midnight-claw`, `scrapshore`, `quest-the-movie`
4. **Permissions:** add **Contents**, and leave it on **Read-only**
5. **Generate token**, and copy it
6. Open [the secrets of WonkWorks](https://github.com/Wonka15/WonkWorks/settings/secrets/actions), make or update `STORE_KEY`, and paste it

## A new game

Add a row to `GAMES` in [tools/collect_games.py](../tools/collect_games.py), add the project to [store/projects.sql](../store/projects.sql), and add its
repository to the key.
