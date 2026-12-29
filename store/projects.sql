-- 🟢 HOW IT WORKS: everything in the store. Change this file, save it to main, and the store updates by itself.
--    Each project has one name without spaces, its slug. The lists below use the slug to know what belongs to whom.
--
-- 🟣 BEGINNER TIP: safe to change: every text between '...'. Easiest way to add a project: go to the very end of
--    this file and paste the block from docs/EDIT-BY-HAND.md.
--
-- 🔴 DEBUG: the four usual mistakes are: a curly quote from a phone keyboard, an apostrophe typed once instead of
--    twice ('Knight''s Quest'), a missing comma, and a list that doesn't end with ;
--    The "Update the store" run on GitHub tells you the line. Until it is fixed, the store stays as it was.

-- 🟢 The tabs. Change a name on the right, never the word on the left.
INSERT INTO category (id, name) VALUES
  ('ports',   'Ports'),
  ('apps',    'Apps/Mods'),
  ('games',   'Games'),
  ('journal', 'Journal');

-- 🟢 The projects: card, page and order.
-- 🟣 stage: doing, done, next or others. progress: 0 to 100, or NULL for no bar. featured: 1 for the big one on the home
--    screen (exactly one project). updated_on: a date, or NULL. sort_order: small numbers come first.
INSERT INTO project
  (slug, title, category, kind, stage, tagline, status, summary, about, progress, author, featured, published_on, updated_on, sort_order)
VALUES
  ('gulch-knights', 'Gulch Knights', 'games', '', 'doing',
   'Game · Godot 4 · PS Vita', 'Playable',
   'A red vs blue arena shooter with bots, vehicles, a map maker and online play with a friend.',
   'Red knights against blue knights in a canyon. Play against bots or with a friend online, drive and fly, and build your own maps in Forge. All art, maps and sounds are original.',
   70, 'Wonka15', 1, '2026-12-27', '2026-12-28', 10),

  ('sonic-cd-vita', 'Sonic CD for Vita (no OpenGL)', 'ports', '', 'doing',
   'Port · Retro Engine · PS Vita', 'Waiting for its first test',
   'The Sonic CD (2011) engine on the Vita, drawn through GXM instead of OpenGL. Needs your own Data.rsdk.',
   'A new build of the open Sonic CD engine that does not use OpenGL, so it does not need libshacccg. It has not been tested on a real Vita yet, so there is no download here for now. You will need Data.rsdk from your own copy of the game.',
   60, 'RSDKModding, port by Wonka15', 0, '2026-12-28', NULL, 20),

  ('big-bang-chess', 'Big Bang Chess Revival', 'games', '', 'doing',
   'Game · Browser and Mac', 'Playable in a browser',
   'Sun against Moon on a low poly 3D chessboard, with a sky that follows the score.',
   'A chess game where the Sun and the Moon lead the two armies. When the Sun is ahead he throws sparks and it rains on the Moon. When she leads, shooting stars cross the sky. Three levels of computer opponent.',
   80, 'Wonka15', 0, '2026-12-18', '2026-12-28', 30),

  ('same-speed', 'Same Speed', 'games', '', 'done',
   'Game · Browser', 'Playable in a browser',
   'A black and white runner. Your speed never changes. It only looks like it does.',
   'The box always moves at the same speed, but every part of the level uses a new camera trick to make you feel faster. Includes a level maker and online races. Created by Wonka15 and his friend LexZeon.',
   100, 'Wonka15 and LexZeon', 0, '2026-12-22', NULL, 40),

  ('welcome', 'Welcome to WonkWorks', 'journal', 'news', 'doing',
   'News · WonkWorks', 'New store',
   'This is the new home for the ports, games and projects of Wonka15.',
   'WonkWorks is a free, open source store for the PS Vita. Press Triangle at any time to check for new things.',
   NULL, 'Wonka15', 0, '2026-12-28', NULL, 50);

-- 🟢 What the Vita can install. A project without a row here has no download button.
-- 🔴 size_bytes must be the exact size of the file, and title_id must be the game's own 9 characters.
INSERT INTO download
  (project, position, kind, name, version, url, file_name, size_bytes, title_id, needs_game_files, help_url)
VALUES
  ('gulch-knights', 1, 'vpk', 'Gulch Knights 0.6.3', '0.63',
   'https://github.com/Wonka15/gultchknights1/raw/downloads/GulchKnights.vpk',
   'GulchKnights.vpk', 25940780, 'GLCHK0001', 0,
   'https://github.com/Wonka15/gultchknights1/tree/downloads');

-- 🟢 The text on a project's page. section is a heading, text a paragraph, bullet a list item.
INSERT INTO page_text (project, position, kind, body) VALUES
  ('gulch-knights', 1, 'section', 'Before you install'),
  ('gulch-knights', 2, 'text',    'It needs the kubridge plugin. The help page shows how to add it, step by step.'),
  ('gulch-knights', 3, 'section', 'What is in it'),
  ('gulch-knights', 4, 'bullet',  'Slayer, Capture the Flag, King of the Hill, Free for All, Snipers, zombies and Hammerball'),
  ('gulch-knights', 5, 'bullet',  'Bots for both teams, and online play with a friend'),
  ('gulch-knights', 6, 'bullet',  'Forge: build your own maps, on empty land or on a finished map'),
  ('gulch-knights', 7, 'section', 'New in 0.6.3'),
  ('gulch-knights', 8, 'bullet',  'Much faster: 59 to 60 frames a second measured on a real Vita with 0.6.1'),
  ('gulch-knights', 9, 'bullet',  'Buildings no longer disappear, Forge is easier, and the guns sound better'),

  ('sonic-cd-vita', 1, 'section', 'What you need'),
  ('sonic-cd-vita', 2, 'bullet',  'Data.rsdk from your own copy of Sonic CD. It is never included'),
  ('sonic-cd-vita', 3, 'section', 'Credits'),
  ('sonic-cd-vita', 4, 'text',    'Engine by Christian Whitehead. Decompilation by Rubberduckycooly and st×tic. Sonic belongs to Sega. This is a free fan project.'),

  ('big-bang-chess', 1, 'text',   'Play it in the browser of your phone or computer. The Vita browser is too old for it.'),
  ('same-speed',     1, 'text',   'Play it in the browser of your phone or computer. The Vita browser is too old for it.'),

  ('welcome', 1, 'section', 'Thanks'),
  ('welcome', 2, 'text',    'This store is built on Wolff''s Store by WolffsRoom, which is free software (GPLv3).');

-- 🟢 The small box with details, such as Engine and Players.
INSERT INTO fact (project, position, label, detail) VALUES
  ('gulch-knights',  1, 'Engine',  'Godot 4, Vita port by WolffsRoom'),
  ('gulch-knights',  2, 'Players', '1, or 2 online'),
  ('sonic-cd-vita',  1, 'Graphics', 'CPU and GXM, no OpenGL'),
  ('sonic-cd-vita',  2, 'Goal',    '60 frames a second'),
  ('big-bang-chess', 1, 'Made with', 'Rust and Three.js'),
  ('same-speed',     1, 'Made with', 'JavaScript');

-- 🟢 The buttons that open a website.
INSERT INTO link (project, position, label, url) VALUES
  ('gulch-knights',  1, 'GitHub', 'https://github.com/Wonka15/gultchknights1'),
  ('sonic-cd-vita',  1, 'My Vita port', 'https://github.com/Wonka15/SonicCD-Vita'),
  ('big-bang-chess', 1, 'Play',   'https://wonka15.github.io/Big-Bang-Chess-Revival/'),
  ('big-bang-chess', 2, 'GitHub', 'https://github.com/Wonka15/Big-Bang-Chess-Revival'),
  ('same-speed',     1, 'Play',   'https://wonka15.github.io/same-speed/'),
  ('same-speed',     2, 'GitHub', 'https://github.com/Wonka15/same-speed'),
  ('welcome',        1, 'GitHub', 'https://github.com/Wonka15/WonkWorks');

-- 🟢 Pictures from store/images. Number 0 is the cover, the others are screenshots.
INSERT INTO picture (project, position, file_name) VALUES
  ('gulch-knights',  0, 'gulch-knights.png'),
  ('gulch-knights',  1, 'gulch-knights-1.png'),
  ('gulch-knights',  2, 'gulch-knights-2.png'),
  ('sonic-cd-vita',  0, 'sonic-cd-vita.png'),
  ('big-bang-chess', 0, 'big-bang-chess.png'),
  ('big-bang-chess', 1, 'big-bang-chess-1.png'),
  ('same-speed',     0, 'same-speed.png'),
  ('welcome',        0, 'welcome.png');

-- 🟣 New projects can go below this line. Paste the block from docs/EDIT-BY-HAND.md.

-- #gravity-bunny-blitz: a first test version. For a new one, change the name, version, url and size_bytes below.
INSERT INTO project
  (slug, title, category, kind, stage, tagline, status, summary, about, progress, author, featured, published_on, updated_on, sort_order)
VALUES
  ('gravity-bunny-blitz', 'Gravity Bunny Blitz', 'games', '', 'doing',
   'Game · Godot 4 · PS Vita', 'Test version 0.2',
   'A 2D space platformer. You are a bunny with a laser blaster and an antigravity bubble.',
   'Captain Grumble, a very grumpy astronaut, has taken over the space station. Six levels, each with its own world and song: low gravity, skunks with gas guns, dark tunnels with night goggles, and a street behind the street. Dress up your rabbit, and play Bubble Battle against the computer or friends over Wi-Fi. All art and sounds are original.',
   55, 'Wonka15', 0, '2026-12-29', '2026-12-29', 15);
INSERT INTO download
  (project, position, kind, name, version, url, file_name, size_bytes, title_id, needs_game_files, help_url)
VALUES
  ('gravity-bunny-blitz', 1, 'vpk', 'Gravity Bunny Blitz 0.2', '0.20',
   'https://github.com/Wonka15/Gravity-Bunny-Blitz-/raw/downloads/GravityBunnyBlitz.vpk',
   'GravityBunnyBlitz.vpk', 35610029, 'GBBLZ0001', 0,
   'https://github.com/Wonka15/Gravity-Bunny-Blitz-#readme');
INSERT INTO page_text (project, position, kind, body) VALUES
  ('gravity-bunny-blitz', 1, 'section', 'Before you install'),
  ('gravity-bunny-blitz', 2, 'text',    'This is a test version. 0.1 runs on a real Vita. Nobody has tried 0.2 on one yet, so tell us how it runs. It needs the kubridge plugin, like Gulch Knights.'),
  ('gravity-bunny-blitz', 3, 'section', 'How to play'),
  ('gravity-bunny-blitz', 4, 'bullet',  'Cross jumps. Press it again in the air and hold it to float'),
  ('gravity-bunny-blitz', 5, 'bullet',  'Square shoots. Hold it until it glows for a Blitz shot'),
  ('gravity-bunny-blitz', 6, 'bullet',  'Floating uses energy. It comes back on the ground'),
  ('gravity-bunny-blitz', 7, 'bullet',  'Triangle switches the night goggles on, or throws a friend');
INSERT INTO fact (project, position, label, detail) VALUES
  ('gravity-bunny-blitz', 1, 'Engine',  'Godot 4, Vita port by WolffsRoom'),
  ('gravity-bunny-blitz', 2, 'Players', '1 to 4 over Wi-Fi');
INSERT INTO link (project, position, label, url) VALUES
  ('gravity-bunny-blitz', 1, 'GitHub', 'https://github.com/Wonka15/Gravity-Bunny-Blitz-');
INSERT INTO picture (project, position, file_name) VALUES
  ('gravity-bunny-blitz', 0, 'gravity-bunny-blitz.png'),
  ('gravity-bunny-blitz', 1, 'gravity-bunny-blitz-1.png'),
  ('gravity-bunny-blitz', 2, 'gravity-bunny-blitz-2.png'),
  ('gravity-bunny-blitz', 3, 'gravity-bunny-blitz-3.png');
