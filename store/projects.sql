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
   'https://github.com/Wonka15/WonkWorks/raw/files/GulchKnights.vpk',
   'GulchKnights.vpk', 25940780, 'GLCHK0001', 0,
   'https://github.com/Wonka15/WonkWorks/blob/main/docs/INSTALL-A-GAME.md');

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
  ('gulch-knights', 10, 'text',    'Free to play. Please don''t copy or sell it.'),

  ('sonic-cd-vita', 1, 'section', 'What you need'),
  ('sonic-cd-vita', 2, 'bullet',  'Data.rsdk from your own copy of Sonic CD. It is never included'),
  ('sonic-cd-vita', 3, 'section', 'Credits'),
  ('sonic-cd-vita', 4, 'text',    'Engine by Christian Whitehead. Decompilation by Rubberduckycooly and st×tic. Sonic belongs to Sega. This is a free fan project.'),

  ('big-bang-chess', 1, 'text',   'Play it in the browser of your phone or computer. Press Play on your phone and scan the code. The Vita browser is too old for it.'),
  ('same-speed',     1, 'text',   'Play it in the browser of your phone or computer. Press Play on your phone and scan the code. The Vita browser is too old for it.'),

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
  ('gulch-knights',  1, 'Tell us how it runs', 'https://github.com/Wonka15/WonkWorks/issues'),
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
   'Game · Godot 4 · PS Vita', 'Test version 0.2.1',
   'A 2D space platformer. You are a bunny with a laser blaster and an antigravity bubble.',
   'Captain Grumble, a very grumpy astronaut, has taken over the space station. Six levels, each with its own world and song: low gravity, skunks with gas guns, dark tunnels with night goggles, and a street behind the street. Dress up your rabbit, and play Bubble Battle against the computer or friends over Wi-Fi. All art and sounds are original.',
   55, 'Wonka15', 0, '2026-12-29', '2026-12-29', 15);
INSERT INTO download
  (project, position, kind, name, version, url, file_name, size_bytes, title_id, needs_game_files, help_url)
VALUES
  ('gravity-bunny-blitz', 1, 'vpk', 'Gravity Bunny Blitz 0.2.1', '0.21',
   'https://github.com/Wonka15/WonkWorks/raw/files/GravityBunnyBlitz.vpk',
   'GravityBunnyBlitz.vpk', 35610114, 'GBBLZ0001', 0,
   'https://github.com/Wonka15/WonkWorks/blob/main/docs/INSTALL-A-GAME.md');
INSERT INTO page_text (project, position, kind, body) VALUES
  ('gravity-bunny-blitz', 1, 'section', 'Before you install'),
  ('gravity-bunny-blitz', 2, 'text',    'This is a test version. New in 0.2.1: the ledges in The Stink Works are easier to climb, without skunk gas in your face. It needs the kubridge plugin, like Gulch Knights.'),
  ('gravity-bunny-blitz', 3, 'section', 'How to play'),
  ('gravity-bunny-blitz', 4, 'bullet',  'Cross jumps. Press it again in the air and hold it to float'),
  ('gravity-bunny-blitz', 5, 'bullet',  'Square shoots. Hold it until it glows for a Blitz shot'),
  ('gravity-bunny-blitz', 6, 'bullet',  'Floating uses energy. It comes back on the ground'),
  ('gravity-bunny-blitz', 7, 'bullet',  'Triangle switches the night goggles on, or throws a friend'),
  ('gravity-bunny-blitz', 8, 'text',    'Free to play. Please don''t copy or sell it.');
INSERT INTO fact (project, position, label, detail) VALUES
  ('gravity-bunny-blitz', 1, 'Engine',  'Godot 4, Vita port by WolffsRoom'),
  ('gravity-bunny-blitz', 2, 'Players', '1 to 4 over Wi-Fi');
INSERT INTO link (project, position, label, url) VALUES
  ('gravity-bunny-blitz', 1, 'Tell us how it runs', 'https://github.com/Wonka15/WonkWorks/issues');
INSERT INTO picture (project, position, file_name) VALUES
  ('gravity-bunny-blitz', 0, 'gravity-bunny-blitz.png'),
  ('gravity-bunny-blitz', 1, 'gravity-bunny-blitz-1.png'),
  ('gravity-bunny-blitz', 2, 'gravity-bunny-blitz-2.png'),
  ('gravity-bunny-blitz', 3, 'gravity-bunny-blitz-3.png');

-- #rainline: a test version. For a new one, change the name, version, url and size_bytes below.
INSERT INTO project
  (slug, title, category, kind, stage, tagline, status, summary, about, progress, author, featured, published_on, updated_on, sort_order)
VALUES
  ('rainline', 'Rainline', 'games', '', 'doing',
   'Game · Godot 4 · PS Vita', 'Test version 0.2',
   'Racing with singing V8 engines, weather that changes the grip, and a calm island to drive around.',
   'Ten cars of our own: open racers in the spirit of the late 1980s and street cars in the spirit of 1990s Japan. Six tracks, from a harbor town to a city at night and a frozen lake. When it rains, the usual line gets slippery, and you have to find the grippy road next to it. Pick the right tires, race a championship, or chase your own ghost. Or forget the clock: the island Costa Lenta has seven roads, a radio and 15 views for a photo. Created by Wonka15 and Claude. All art, sounds and music are original.',
   40, 'Wonka15 and Claude', 0, '2026-12-29', '2026-12-29', 14);
INSERT INTO download
  (project, position, kind, name, version, url, file_name, size_bytes, title_id, needs_game_files, help_url)
VALUES
  ('rainline', 1, 'vpk', 'Rainline 0.2', '0.20',
   'https://github.com/Wonka15/WonkWorks/raw/files/Rainline.vpk',
   'Rainline.vpk', 54340562, 'RNLN00001', 0,
   'https://github.com/Wonka15/WonkWorks/blob/main/docs/INSTALL-A-GAME.md');
INSERT INTO page_text (project, position, kind, body) VALUES
  ('rainline', 1, 'section', 'Before you install'),
  ('rainline', 2, 'text',    'This is a test version. New in 0.2: new engine sounds, calmer songs for racing (Settings, Race songs), better land and mountains, clouds that stay, and your dot on the small map. Tell us how it runs: Settings, Show FPS. It needs the kubridge plugin, like Gulch Knights.'),
  ('rainline', 3, 'section', 'How to play'),
  ('rainline', 4, 'bullet',  'R is gas, L is the brake. Circle is the handbrake, for sliding'),
  ('rainline', 5, 'bullet',  'Triangle changes the camera. SELECT puts you back on the road'),
  ('rainline', 6, 'bullet',  'In the rain, drive next to the usual line, and go around puddles'),
  ('rainline', 7, 'bullet',  'Wrong tires? Stand still in the white box on the right after the start line'),
  ('rainline', 8, 'bullet',  'In the open world, D-pad left is the next song and D-pad right takes a photo'),
  ('rainline', 9, 'text',    'Free to play. Please don''t copy or sell it.');
INSERT INTO fact (project, position, label, detail) VALUES
  ('rainline', 1, 'Engine',  'Godot 4, Vita port by WolffsRoom'),
  ('rainline', 2, 'Players', '1, against seven rivals'),
  ('rainline', 3, 'Made by', 'Wonka15 and Claude, the AI from Anthropic');
INSERT INTO link (project, position, label, url) VALUES
  ('rainline', 1, 'Tell us how it runs', 'https://github.com/Wonka15/WonkWorks/issues');
INSERT INTO picture (project, position, file_name) VALUES
  ('rainline', 0, 'rainline.png'),
  ('rainline', 1, 'rainline-1.png'),
  ('rainline', 2, 'rainline-2.png'),
  ('rainline', 3, 'rainline-3.png');

-- #kickflip-bay: a test version. For a new one, change the name, version, url and size_bytes below.
INSERT INTO project
  (slug, title, category, kind, stage, tagline, status, summary, about, progress, author, featured, published_on, updated_on, sort_order)
VALUES
  ('kickflip-bay', 'Kickflip Bay', 'games', '', 'doing',
   'Game · Godot 4 · PS Vita', 'Test version 0.5.1',
   'Open-world skateboarding by the sea: 123 tricks, long combos, a board shop and a Forge to build your own spot.',
   'A low-poly skate town with twelve spots, from empty motel pools to a canyon road and a big wooden ramp on the mountain. Classic gives you two minutes to find everything, even a secret CD. Hold on to cars, do reverts, and jump from rail to rail. 84 stars, fifteen songs, and a sky that goes from morning to sunset to night. Paint your own board graphic, build spots in the Forge, and skate with up to six friends over Wi-Fi. Created by Wonka15 and Claude. All art, sounds and music are original.',
   55, 'Wonka15 and Claude', 0, '2026-12-29', '2026-12-29', 16);
INSERT INTO download
  (project, position, kind, name, version, url, file_name, size_bytes, title_id, needs_game_files, help_url)
VALUES
  ('kickflip-bay', 1, 'vpk', 'Kickflip Bay 0.5.1', '0.51',
   'https://github.com/Wonka15/WonkWorks/raw/files/KickflipBay.vpk',
   'KickflipBay.vpk', 43625516, 'KFBY00001', 0,
   'https://github.com/Wonka15/WonkWorks/blob/main/docs/INSTALL-A-GAME.md');
INSERT INTO page_text (project, position, kind, body) VALUES
  ('kickflip-bay', 1, 'section', 'Before you install'),
  ('kickflip-bay', 2, 'text',    'This is a test version. New in 0.5.1: the arrow of the balance bar can be seen on the Vita now. New in 0.5: The Sky Ramp with a loop, pool carving, handplants with Circle, and a balance bar for manuals. Backflips are down, down in the air. If it is slow: Settings, Cars and people: off. It needs the kubridge plugin, like Gulch Knights.'),
  ('kickflip-bay', 3, 'section', 'How to play'),
  ('kickflip-bay', 4, 'bullet',  'Hold Cross to crouch, let go to ollie. You push by yourself'),
  ('kickflip-bay', 5, 'bullet',  'Square flips, Circle grabs, Triangle grinds. The direction picks the trick'),
  ('kickflip-bay', 6, 'bullet',  'Hold L for a second set of tricks. R after a ramp is a revert, R on flat ground steps off the board. The menu Tricks shows them all'),
  ('kickflip-bay', 7, 'bullet',  'Up then down quickly is a manual. It keeps a combo alive'),
  ('kickflip-bay', 8, 'bullet',  'Hold Triangle behind a car to hold on, and let go to shoot past it'),
  ('kickflip-bay', 9, 'text',    'Free to play. Please don''t copy or sell it.');
INSERT INTO fact (project, position, label, detail) VALUES
  ('kickflip-bay', 1, 'Engine',  'Godot 4, Vita port by WolffsRoom'),
  ('kickflip-bay', 2, 'Players', '1, up to 6 over Wi-Fi, or 2 to 4 passing one Vita'),
  ('kickflip-bay', 3, 'Made by', 'Wonka15 and Claude, the AI from Anthropic');
INSERT INTO link (project, position, label, url) VALUES
  ('kickflip-bay', 1, 'Tell us how it runs', 'https://github.com/Wonka15/WonkWorks/issues');
INSERT INTO picture (project, position, file_name) VALUES
  ('kickflip-bay', 0, 'kickflip-bay.png'),
  ('kickflip-bay', 1, 'kickflip-bay-1.png'),
  ('kickflip-bay', 2, 'kickflip-bay-2.png'),
  ('kickflip-bay', 3, 'kickflip-bay-3.png');

-- #kickflip-bay-tides: an experiment. To take it out again, delete everything from here to the next line with a hashtag, and its row in
-- tools/collect_games.py.
INSERT INTO project
  (slug, title, category, kind, stage, tagline, status, summary, about, progress, author, featured, published_on, updated_on, sort_order)
VALUES
  ('kickflip-bay-tides', 'Kickflip Bay Tides', 'games', '', 'doing',
   'Experiment · Godot 4 · PS Vita', 'Experiment 0.6.1',
   'An experiment: the sea goes out, and you skate on the bottom of it. May be slow on the Vita.',
   'Kickflip Bay with a sea that comes and goes. At low tide you skate through a wreck, a giant drain and an old pipe. At high tide rafts swim up, and at night the waves freeze and you can ride them. In The Long Tide you race from the mountain down to the sea bed, through a gate, and back to the mountain at full speed, until the water returns. Five skaters with their own faces and clothes, weather from morning mist to a storm at night, and a board shop you can ride into. Three cameras, also through your own eyes. It installs next to the normal Kickflip Bay. Created by Wonka15 and Claude. All art, sounds and music are original.',
   25, 'Wonka15 and Claude', 0, '2026-12-30', '2026-12-30', 17);
INSERT INTO download
  (project, position, kind, name, version, url, file_name, size_bytes, title_id, needs_game_files, help_url)
VALUES
  ('kickflip-bay-tides', 1, 'vpk', 'Kickflip Bay Tides 0.6.1', '0.61',
   'https://github.com/Wonka15/WonkWorks/raw/files/KickflipBayTides.vpk',
   'KickflipBayTides.vpk', 43697097, 'KFBT00001', 0,
   'https://github.com/Wonka15/WonkWorks/blob/main/docs/INSTALL-A-GAME.md');
INSERT INTO page_text (project, position, kind, body) VALUES
  ('kickflip-bay-tides', 1, 'section', 'Before you install'),
  ('kickflip-bay-tides', 2, 'text',    'This is an experiment, and nobody has tried it on a real Vita before. It may be slow or stop. The normal Kickflip Bay stays installed next to it. It needs the kubridge plugin, like Gulch Knights.'),
  ('kickflip-bay-tides', 3, 'section', 'How to play'),
  ('kickflip-bay-tides', 4, 'bullet',  'The Long Tide: hold Cross on every way down to get faster, and ride into the gate on the sea bed'),
  ('kickflip-bay-tides', 5, 'bullet',  'Change the camera in the Settings, or in the pause menu of The Long Tide'),
  ('kickflip-bay-tides', 6, 'bullet',  'Slow? Settings, Cars and people: off. Feeling sick? Settings, Steady camera: on'),
  ('kickflip-bay-tides', 7, 'bullet',  'The board shop is on the pier. Ride in, and press Triangle at the desk, at the mirror, or next to a skater'),
  ('kickflip-bay-tides', 8, 'text',    'Free to play. Please don''t copy or sell it.');
INSERT INTO fact (project, position, label, detail) VALUES
  ('kickflip-bay-tides', 1, 'Engine',  'Godot 4, Vita port by WolffsRoom'),
  ('kickflip-bay-tides', 2, 'Players', '1, or up to 6 over Wi-Fi'),
  ('kickflip-bay-tides', 3, 'Made by', 'Wonka15 and Claude, the AI from Anthropic');
INSERT INTO link (project, position, label, url) VALUES
  ('kickflip-bay-tides', 1, 'Tell us how it runs', 'https://github.com/Wonka15/WonkWorks/issues');
INSERT INTO picture (project, position, file_name) VALUES
  ('kickflip-bay-tides', 0, 'kickflip-bay-tides.png'),
  ('kickflip-bay-tides', 1, 'kickflip-bay-tides-1.png'),
  ('kickflip-bay-tides', 2, 'kickflip-bay-tides-2.png'),
  ('kickflip-bay-tides', 3, 'kickflip-bay-tides-3.png');

-- #midnight-claw: a test version. For a new one, change the name, version, url and size_bytes below.
INSERT INTO project
  (slug, title, category, kind, stage, tagline, status, summary, about, progress, author, featured, published_on, updated_on, sort_order)
VALUES
  ('midnight-claw', 'Midnight Boardwalk', 'games', '', 'doing',
   'Game · Godot 4 · PS Vita', 'Test version 0.2',
   'A low-poly arcade by the sea where every machine really works.',
   'Walk into the arcade and play: five claw machines with 25 toys, ping pong against bots or a friend over Wi-Fi, foosball, pinball, skeeball, basketball, a western shooting gallery with blinking bulbs, foam darts, and laser tag in the dark. Five old cabinets are there too: football, a jump-and-run with eight levels, a space shooter, a brick breaker and a game made of light. Paint them in your own colors. Win tickets and trade them for hats. It grew out of the claw game Midnight Claw, and your toys stay. Created by Wonka15 and Claude. All art, sounds and music are original.',
   50, 'Wonka15 and Claude', 0, '2026-12-29', '2026-12-29', 17);
INSERT INTO download
  (project, position, kind, name, version, url, file_name, size_bytes, title_id, needs_game_files, help_url)
VALUES
  ('midnight-claw', 1, 'vpk', 'Midnight Boardwalk 0.2', '0.20',
   'https://github.com/Wonka15/WonkWorks/raw/files/MidnightBoardwalk.vpk',
   'MidnightBoardwalk.vpk', 35469047, 'MCLW00001', 0,
   'https://github.com/Wonka15/WonkWorks/blob/main/docs/INSTALL-A-GAME.md');
INSERT INTO page_text (project, position, kind, body) VALUES
  ('midnight-claw', 1, 'section', 'Before you install'),
  ('midnight-claw', 2, 'text',    'This is a test version. A robot played every machine, but nobody has tried it on a real Vita yet, so tell us how it runs. It takes the place of Midnight Claw 0.1. It needs the kubridge plugin, like Gulch Knights.'),
  ('midnight-claw', 3, 'section', 'How to play'),
  ('midnight-claw', 4, 'bullet',  'Walk with the left stick and look with the right one. Cross plays the machine in front of you'),
  ('midnight-claw', 5, 'bullet',  'Every machine shows its buttons when you begin. START or Circle leaves it'),
  ('midnight-claw', 6, 'bullet',  'Square next to an old cabinet paints it'),
  ('midnight-claw', 7, 'bullet',  'Ping pong with a friend: same Wi-Fi, one opens a table, the other joins it'),
  ('midnight-claw', 8, 'text',    'Free to play. Please don''t copy or sell it.');
INSERT INTO fact (project, position, label, detail) VALUES
  ('midnight-claw', 1, 'Engine',  'Godot 4, Vita port by WolffsRoom'),
  ('midnight-claw', 2, 'Players', '1, or 2 over Wi-Fi in ping pong'),
  ('midnight-claw', 3, 'Made by', 'Wonka15 and Claude, the AI from Anthropic');
INSERT INTO link (project, position, label, url) VALUES
  ('midnight-claw', 1, 'Tell us how it runs', 'https://github.com/Wonka15/WonkWorks/issues');
INSERT INTO picture (project, position, file_name) VALUES
  ('midnight-claw', 0, 'midnight-claw.png'),
  ('midnight-claw', 1, 'midnight-claw-1.png'),
  ('midnight-claw', 2, 'midnight-claw-2.png'),
  ('midnight-claw', 3, 'midnight-claw-3.png');

-- #scrapshore: a test version. For a new one, change the name, version, url and size_bytes below.
INSERT INTO project
  (slug, title, category, kind, stage, tagline, status, summary, about, progress, author, featured, published_on, updated_on, sort_order)
VALUES
  ('scrapshore', 'Scrapshore', 'games', '', 'doing',
   'Game · Godot 4 · PS Vita', 'Test version 0.1.1',
   'A low-poly survival game. Wash ashore, craft, build a base, and hold on when raiders come at night.',
   'Every island is different. Gather wood and stone, craft tools, and build with foundations, walls, doors, roofs and stairs. From the second night on, raiders land with rafts and break walls. Repair the old radio tower, and a boat takes you home. Created by Wonka15 and Claude. All models, sounds and music are original.',
   45, 'Wonka15 and Claude', 0, '2026-12-29', '2026-12-29', 18);
INSERT INTO download
  (project, position, kind, name, version, url, file_name, size_bytes, title_id, needs_game_files, help_url)
VALUES
  ('scrapshore', 1, 'vpk', 'Scrapshore 0.1.1', '0.11',
   'https://github.com/Wonka15/WonkWorks/raw/files/Scrapshore.vpk',
   'Scrapshore.vpk', 25509055, 'SCRP00001', 0,
   'https://github.com/Wonka15/WonkWorks/blob/main/docs/INSTALL-A-GAME.md');
INSERT INTO page_text (project, position, kind, body) VALUES
  ('scrapshore', 1, 'section', 'Before you install'),
  ('scrapshore', 2, 'text',    'This is a test version. 0.1 was very slow on a real Vita. 0.1.1 should be much faster, so tell us how it runs. It needs the kubridge plugin, like Gulch Knights.'),
  ('scrapshore', 3, 'section', 'How to play'),
  ('scrapshore', 4, 'bullet',  'R hits, eats, places and builds. Cross jumps'),
  ('scrapshore', 5, 'bullet',  'Square picks up and opens. Triangle is the bag and crafting'),
  ('scrapshore', 6, 'bullet',  'The line at the top says what to do next'),
  ('scrapshore', 7, 'bullet',  'The game saves every minute'),
  ('scrapshore', 8, 'text',    'Free to play. Please don''t copy or sell it.');
INSERT INTO fact (project, position, label, detail) VALUES
  ('scrapshore', 1, 'Engine',  'Godot 4, Vita port by WolffsRoom'),
  ('scrapshore', 2, 'Players', '1'),
  ('scrapshore', 3, 'Made by', 'Wonka15 and Claude, the AI from Anthropic');
INSERT INTO link (project, position, label, url) VALUES
  ('scrapshore', 1, 'Tell us how it runs', 'https://github.com/Wonka15/WonkWorks/issues');
INSERT INTO picture (project, position, file_name) VALUES
  ('scrapshore', 0, 'scrapshore.png'),
  ('scrapshore', 1, 'scrapshore-1.png'),
  ('scrapshore', 2, 'scrapshore-2.png'),
  ('scrapshore', 3, 'scrapshore-3.png');

-- #quest-the-movie: a test version. For a new one, change the name, version, url and size_bytes below.
INSERT INTO project
  (slug, title, category, kind, stage, tagline, status, summary, about, progress, author, featured, published_on, updated_on, sort_order)
VALUES
  ('quest-the-movie', 'Quest: The Movie', 'games', '', 'doing',
   'Game · Godot 4 · PS Vita', 'Test version 0.1.2',
   'A 3D cinema you can walk around in, with classic films from 1930 and before.',
   'Get popcorn, pick a poster, take a seat, and the lights go down. 38 picked classics stream from the Internet Archive, and there are hundreds more to look through. Three theaters: a velvet palace, a drive-in under the stars, and a cinema on the moon. Do small jobs for tickets and decorate your lobby. Created by Wonka15 and Claude.',
   45, 'Wonka15 and Claude', 0, '2026-12-29', '2026-12-29', 19);
INSERT INTO download
  (project, position, kind, name, version, url, file_name, size_bytes, title_id, needs_game_files, help_url)
VALUES
  ('quest-the-movie', 1, 'vpk', 'Quest: The Movie 0.1.2', '0.12',
   'https://github.com/Wonka15/WonkWorks/raw/files/QuestTheMovie.vpk',
   'QuestTheMovie.vpk', 84578515, 'QTMV00001', 0,
   'https://github.com/Wonka15/WonkWorks/blob/main/docs/INSTALL-A-GAME.md');
INSERT INTO page_text (project, position, kind, body) VALUES
  ('quest-the-movie', 1, 'section', 'Before you install'),
  ('quest-the-movie', 2, 'text',    'This is a test version. New in 0.1.2: five short classics are inside the game, on the shelf Always here. They need no internet. The other films come from the Internet Archive. If they don''t open, tell us the number that the game shows. Nobody has tried this on a real Vita yet. It needs the kubridge plugin, like Gulch Knights. Films from 1930 and before are free for everyone in the USA. Other countries can have other rules.'),
  ('quest-the-movie', 3, 'section', 'How to play'),
  ('quest-the-movie', 4, 'bullet',  'Cross uses things and sits down. Circle stands up'),
  ('quest-the-movie', 5, 'bullet',  'Triangle shows the film on the whole screen'),
  ('quest-the-movie', 6, 'bullet',  'SELECT pauses the film'),
  ('quest-the-movie', 7, 'bullet',  'Square throws popcorn'),
  ('quest-the-movie', 8, 'text',    'Free to play. Please don''t copy or sell it.');
INSERT INTO fact (project, position, label, detail) VALUES
  ('quest-the-movie', 1, 'Engine',  'Godot 4, Vita port by WolffsRoom'),
  ('quest-the-movie', 2, 'Players', '1'),
  ('quest-the-movie', 3, 'Made by', 'Wonka15 and Claude, the AI from Anthropic');
INSERT INTO link (project, position, label, url) VALUES
  ('quest-the-movie', 1, 'Tell us how it runs', 'https://github.com/Wonka15/WonkWorks/issues');
INSERT INTO picture (project, position, file_name) VALUES
  ('quest-the-movie', 0, 'quest-the-movie.png'),
  ('quest-the-movie', 1, 'quest-the-movie-1.png'),
  ('quest-the-movie', 2, 'quest-the-movie-2.png'),
  ('quest-the-movie', 3, 'quest-the-movie-3.png');
