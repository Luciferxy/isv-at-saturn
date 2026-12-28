# How it works, and how to build it

The front page with pictures is [../README.md](../README.md). All paths below start at the top of the repository.

- `Web/`: the website and the game. `Web/dist/` is the finished site after a build (static files, any host)
- `scripts/`: Python that builds the ship, Saturn and the scenes in Blender 5.3, from the sheets in `references/`
- `Music/`, `Reel/`: tools that cut the music and record the film
- Not in git, because of their size: `Saturn_ISV.blend` and `textures/` (on the [release page](../../../releases)), `renders/`, `Web/raw/` (made by `web_export.py`)
- Not in git, because it is not ours to hand out: the song (`Web/public/music/*.mp3`) and videos that contain it. Everything works without it: the page plays a quiet tone of its own, and the film runs silently

## Run the website
Needs Node.js 22 or newer. In `Web`: `npm install`, `npm run dev`, then http://localhost:5200. `?go` skips the title, `?go=walk` and `?go=fly` start outside or in the shuttle. `npm run build`, then `npm run preview`, shows the finished build on http://localhost:5201.

## Publish
`Web/publish.sh "what changed"` builds the site, music included, and publishes it to https://saturn.at-christmas.workers.dev/ (Cloudflare, finished files only, no server code). New files go first, the new page follows once they all answer. If it says "Not logged in", run `npx cf auth login` in `Web`.

## Visitors
Cloudflare Web Analytics, no cookies: https://dash.cloudflare.com, then Web Analytics, saturn.at-christmas.workers.dev. The script is in `<head>` of `Web/index.html` and does nothing on localhost.

## Rebuild
1. `scripts/1_make_textures.py`, `scripts/2_make_saturn.py` (python3 with numpy, scipy, Pillow): the surface pictures, Saturn's clouds, the rings.
2. `scripts/3_build_scene.py` in Blender makes the .blend; `scripts/4_render.py` renders one camera.
3. For the website: `scripts/web_export.py` in Blender (splits the ship into parts, bakes shade), `scripts/web_smooth.py` (takes the grain out of the bake), `scripts/web_textures.py`, then `npm run pack` in `Web`.
4. The lander: `scripts/lander.py` in Blender, then `node pack.mjs lander` in `Web`. Enceladus from space: `python3 scripts/globe.py`.

## Music
`Web/public/music/theme.mp3` is one 59.83 s phrase (10:56.9 to 11:56.7) of an extended recording of the Interstellar main theme, evened out and joined to itself by `Music/make_loop.py <song> <out.mp3>`. It is a commercial recording supplied by the site owner, who confirmed permission to publish it on the website on 28 December 2026. It is not part of this repository. `npm run build:public` makes a version without it, which plays its own quiet tone instead.

## The film
One minute, second 0 is 11:50.0 in the song. `Web/src/film.js` lists the shots with their start times; every cut falls on a strong note, so keep the times when changing a shot. `Music/make_film.py <song> <out>` cuts `Web/public/music/film.mp3`. On the page the music leads and the picture follows; without music it runs on the clock.
To record it again: `npm run build` and `npm run preview` in `Web`, `Music/make_film.py <song> film.wav`, then `node Reel/film.mjs reel film.wav` or `wide` (about 3 minutes, needs Chrome and ffmpeg).

## The crew mission
Up to 8 people save the ship together, or one alone: torn wings, fires, coolant, frozen dishes, then the reactor core, in 8 minutes. If time runs out the ship blows up.
- `Web/server/room.js`: all rules (time, how much there is to do per crew size, who may do what). The same file runs in the browser (alone), on this computer (`server/dev.js`, part of `npm run dev` and `npm run preview`) and on Cloudflare (`Web/cloudflare/crew`, a small Worker of its own with Durable Objects, so the website stays up whatever happens there).
- `Web/src/mission.js`: where the damage is (found on the real surface from a shared seed), what you can do, the other astronauts, both endings. `crew.js`: the screens. `net.js`: the line. `boom.js`: the explosion.
- Crews are found by a five-letter code in the link (`?crew=ABCDE`). There are no names, no chat and no accounts; players are called by their suit colour. Nothing is stored.
- To try the Cloudflare version here: `npm run dev -- --port 5210` in `Web/cloudflare/crew`, then http://localhost:5200/?crewport=5210.

## What is solid
`npm run pack` also runs `solid.mjs`, which makes `public/ship/solid.bin`: the ship's real surfaces with fewer faces, at most 12 cm off. `src/hull.js` follows every movement against them as each part sees it, so turning rings sweep you along. After changing the model, run `npm run pack` again.

## Inside the ship
Nineteen rooms, modelled in metres. `scripts/kit.py` holds the building kit (ribs, stuffed padding, plates, pressure doors, flight seats, displays, labels), `scripts/inside.py` puts the rooms together from it. Weightless: airlock, tunnel piece, window tunnel, junction, lift hub, lift, flight deck, docking pod, cargo hold, engine hall, and the shuttle's cockpit. In the rings: eight kinds of deck (15 degrees each, 24 round each ring), all made by `shell()`: twelve bays of 2.66 m, and for each bay a function that says what is in the wall (`bunks`, `console`, `door`, `rack`, `window` ...).

Small flat hardware and labels are pictures: `scripts/details.py` models and photographs switches, keys, vents and screws, `scripts/details_pack.py` adds labels and makes the floor, padding and paint surfaces, `scripts/atlas.py` says where each one sits. In a room, `m.q(M, width, height, 'sw1')` puts one on a surface. They take their light from the place below them. Seats, beds and controls are set with `spot()` and travel with the room to the page.

`scripts/5_inside.py` has three modes, each followed by room names or nothing for all rooms:
- `check` looks for mistakes in seconds: surfaces in the same place (they flicker) and surfaces seen from behind (they look black or like a hole). Run it after every change.
- `look` renders quick pictures.
- `bake` calculates the light, about a minute a room, and takes a small round picture from the middle of the room, which its shiny surfaces reflect. One room at a time: several at once run out of graphics memory.

Then `npm run pack:inside` in `Web` evens out the light (`scripts/inside_light.py`) and packs the shapes (`inside.mjs`) into `Web/public/inside`. They are fetched the first time somebody goes in or sits down in the cockpit.
- `Web/src/inside.js`: placing the rooms (`RINGS`, `VIEWS`, `CARGO` and the list `L1` say what stands where), floating, walking, the lifts, seats, the controls. In a ring, weight is really `w * w * r`: stop the rings and you float; a jump drifts because the floor turns on without you. The rings turn opposite ways, so it drifts the other way in the other ring.
- The rooms stand in their true places, so the windows show the real ship. The hull around you is hidden: the tunnel's hull while you float, the ring while you walk in it. The truss is full of tanks and cables where the tunnel runs, so `ship.hollow()` leaves its middle out.

## Things that only go wrong in motion
Look at moving pictures, not only at still ones: a still picture settles after a few frames and hides these mistakes.
- Whatever moves needs new shadows in every frame (`draw()` in `main.js`): the rim of a ring moves half a metre a frame, the shuttle several metres. Only the picture of what is far away may wait.
- Soft light comes from the picture before. `materials.js` therefore looks up where each place was then: rings turn, and shuttles, astronaut and lander are listed in `post.moving()`. A new moving thing has to be listed there too.
- Nothing may be switched off to save time while it can be seen. Things change only where a wall hides it.
- The camera swings round the ship (`plan()`), or fades over when there is no free way.

A good test: step and draw a moving scene, keep that picture, then draw the same moment 30 times without time passing, and compare. They should differ only at fine edges.

## Enceladus
`scripts/enceladus.py` makes the ground (heights, and sunlight and shade worked out beforehand, because the Sun stands low) into `Web/public/moon`. `Web/src/moon.js` draws it as nested sheets that follow the viewer, plus blocks, geysers, footprints, the beacons and the walking. True to life: gravity 0.113 m/s2, a horizon less than a kilometre away, Saturn 29 degrees wide. Not true to life: the geysers and Saturn are never this close together, and the crack is small enough to jump.

### The flight
- `flight.js` is the director: six filmed shots, the landing, the way back into the clamps. Each shot has `init` and `tick`, `cut(i)` starts one. `moon.to()` changes between `orbit` (beside the ship), `space` and `moon`.
- `lander.js` is the physics: thrust along the axis, thrusters that turn it and brake the turn in time, four legs as springs with brakes, rubbing on the ice, in steps of 5 ms. `guide()` is the autopilot. On contact the engine stops and the thrusters press the lander down, or it would hop about for half a minute.
- `globe.js` draws all of Enceladus and its geysers with the sky, shrunk towards the eye. The ground near the landing place fades into it between 140 and 340 metres up.
- In space the lander stays near 0 and the moon is moved, because positions a thousand kilometres away are too coarse for the graphics chip.
- A single value that is not a number used to spread through the picture kept from before and turn the ice white. `bad()` in `post.js` keeps such values out.

## Where things are (`Web/src`)
- `parts.js`: name, text and facts of every part, where it goes when pulled off, what a visitor can do with it
- `ship.js`: puts the ship together, moves it; `solid()` holds the simple shapes used for bumping and holding on
- `move.js`: spacewalk and shuttle. `sky.js`: Saturn, rings, moons, stars, Sun. `belt.js`: the asteroid belt beside the ship (looks, bumping, landing). `rocks.js`: ice above the rings
- `materials.js`: surfaces, the lit rooms behind the windows, the exhaust. `sun.js`: shadows. `marks.js`: painted names and numbers. `fx.js`: jet puffs and drifting frost
- `hole.js`: the black hole. All paths light can take round it are worked out once at the start and looked up for every point of the picture, so the arch, the thin ring and the bent stars are real. It is drawn through a "long lens" (`LENS`) to look like the sheet. `gain` is brightness, `beam` how much brighter the side turning towards us is. Its pictures (`gas`, `deep`) come from `web_textures.py`
- `film.js`: the film, see above
- `jobs.js`: the three spacewalk jobs (torn radiator, stuck dish, drifting tool): places picked anew each time, rules, looks, best times (kept in the visitor's browser only). The board, the marker and the task line are in `main.js` (`board`, `startJob`, `guide`)
- `photo.js`: the astronaut's poses (joint angles); the photo tools themselves are in `main.js` (`shot`), the lens blur in `post.js`
- `life.js`: the seven repair drones and the two working shuttles (routes, berths, timing). The lit cabins behind the windows are drawn in `materials.js` (`rooms`); there are no people in them, the owner found them odd
- `post.js`: the whole picture. Full graphics works out light bouncing between surfaces from what is on screen (the surfaces read it one frame later), blends shifted frames into one clean picture (drawn at 3/4 size on sharp screens, shown at full size), then exposure, glow and film curve. Light graphics skips the first two
- `sound.js`: sounds made in the browser, plus the music loop

1 unit is 10 m for the ship. The rings turn at 0.28 rad/s, which gives 1 g at 125 m. Saturn is a scaled stand-in placed closer; its ring borders are the real ones.
Light that belongs to the ship (windows, 82 floodlights, engine glow) is baked by Blender into the model in `web_export.py` (about 2 minutes); sunlight and its shadows are live.
Computers get full graphics; phones and tablets start on a lighter setting because the full pictures do not fit in their memory. Anyone can switch in Controls. If full graphics runs slowly the page asks once whether to switch; it never lowers anything by itself. If the browser drops the graphics (out of memory) the page starts again by itself, in light graphics the second time.
