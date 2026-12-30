# Change it by hand

You only need GitHub in a browser. Open a file, press the pencil, change it, and press **Commit changes** to `main`.
Nothing you do here can break the store that is already online: if there is a mistake, it stays as it was.

## What the colors mean

| Label | Means |
| --- | --- |
| 🟢 **HOW IT WORKS** | What this part does |
| 🟣 **BEGINNER TIP** | Safe to change, and how |
| 🔴 **DEBUG** | What breaks easily, and where to look |

## Where to change what

| I want to change | Open | Look for |
| --- | --- | --- |
| A project's text, status or progress | [store/projects.sql](../store/projects.sql) | its title |
| Add or remove a project | [store/projects.sql](../store/projects.sql) | see below |
| A cover or screenshot | [store/images](../store/images) | upload it, then write its name in `projects.sql` |
| Put a new version of a game into the store | [Actions > Collect the games](../../../actions/workflows/collect.yml) | **Run workflow**. See [PRIVATE-GAMES.md](PRIVATE-GAMES.md) |
| The QR code of a browser game | [store/projects.sql](../store/projects.sql) | Give the game a link with the label `Play`. The code is made by itself |
| The website's words and colors | [tools/store_db.py](../tools/store_db.py) | `def web_page` |
| Words in the Vita app | [src/main.c](../src/main.c) | the words themselves, such as `building next` |
| Colors in the Vita app | [src/gfx.h](../src/gfx.h) | `#define C_` |
| How see-through the glass is | [src/glass.c](../src/glass.c) | `glass_rect` |
| The words on the first screen | [src/main.c](../src/main.c) | Search for `Step inside` |
| How the words fly in | [src/main.c](../src/main.c) | Search for `LETTER_FLY` and `candy_letter` |
| The candy factory | [src/opening.c](../src/opening.c) | `SWEETS` is how many fly, `RISE` how slowly |
| The music | [tools/make_music.py](../tools/make_music.py) | `SONGS`: speed, chords and notes (needs a computer) |
| The wallpaper, logo and icons | [tools/make_art.py](../tools/make_art.py) | `LIGHTS`, `def logo`, `def icons` (needs a computer) |

Changes in `store/` reach every Vita in a few minutes. Changes in `src/` need a new VPK, which GitHub builds for you:
[Actions > Build the Vita app](../../../actions/workflows/vpk.yml).

## Add a project

1. Upload its cover to [store/images](../store/images). Wide pictures work best, such as 1024 x 576.
2. Open [store/projects.sql](../store/projects.sql), press the pencil, and paste this at the **very end**:

```sql
-- 🟢 My New Game
INSERT INTO project (slug, title, category, kind, stage, tagline, status, summary, about, progress, author, published_on, sort_order) VALUES
  ('my-new-game', 'My New Game', 'games', '', 'doing',
   'Game · PS Vita', 'In the works',
   'One or two sentences for the card.',
   'A longer text for its own page.',
   50, 'Wonka15', '2027-01-01', 25);
INSERT INTO page_text (project, position, kind, body) VALUES
  ('my-new-game', 1, 'section', 'What is in it'),
  ('my-new-game', 2, 'bullet',  'The first thing'),
  ('my-new-game', 3, 'bullet',  'The second thing');
INSERT INTO link (project, position, label, url) VALUES
  ('my-new-game', 1, 'GitHub', 'https://github.com/Wonka15');
INSERT INTO picture (project, position, file_name) VALUES
  ('my-new-game', 0, 'welcome.png');
```

3. Change `my-new-game` everywhere it stands (small letters, no spaces), then the texts and the picture's name.
4. The tab is `ports`, `apps`, `games` or `journal`. For `apps`, write `app`, `tool`, `mod` or `plugin` in the empty `''`
   after it. For `journal`, write `news` or `review`.

**So people can install it from the store**, paste this too:

```sql
INSERT INTO download (project, position, kind, name, version, url, file_name, size_bytes, title_id) VALUES
  ('my-new-game', 1, 'vpk', 'My New Game 1.0', '1.00',
   'https://github.com/Wonka15/my-new-game/releases/download/v1.0/MyNewGame.vpk',
   'MyNewGame.vpk', 12345678, 'MYGAME001');
```

The link must start the download by itself, and the size must be exact. Only share files you are allowed to share.

**To remove a project**, delete every row with its slug. If one was the last of its list, end the row above it with `;`

## If the run turns red

Open **Actions**, press the red **Update the store** run, and read the message. It names the line:

| It says | Do this |
| --- | --- |
| curly quote | Your phone changed `'`. Type a straight one. On an iPhone or iPad: Settings > General > Keyboard > Smart Punctuation off |
| never ends, or apostrophe typed only once | Write an apostrophe inside a text twice: `'Knight''s Quest'` |
| a comma is missing | Put a comma at the end of that line |
| must end with ; | The last row of a list ends with `;`, the others with `,` |
| the file is ... bytes, but projects.sql says ... | You uploaded a new version. Copy the new size |

**To undo a change:** open the file, press **History**, open the version before it, and copy it back.
