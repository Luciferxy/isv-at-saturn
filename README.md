<div align="center">

# ISV at Saturn

**A 1,200 metre spaceship you can walk through from end to end, inside and out, and a co-op game to save it before the reactor blows.<br>In your browser. Nothing to install, no sign-up.**

### ▶ [Play it: saturn.at-christmas.workers.dev](https://saturn.at-christmas.workers.dev/)

[![The ship at Saturn, flying through its gravity rings, then the black hole](docs/film.gif)](https://saturn.at-christmas.workers.dev/)

![Blender](https://img.shields.io/badge/Blender-5.3-E87D0D?logo=blender&logoColor=white)
![three.js](https://img.shields.io/badge/three.js-r188-000000?logo=threedotjs&logoColor=white)
![WebGL 2](https://img.shields.io/badge/WebGL-2-990000?logo=webgl&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-8-646CFF?logo=vite&logoColor=white)
![Cloudflare Workers](https://img.shields.io/badge/Cloudflare-Workers-F38020?logo=cloudflare&logoColor=white)

</div>

## Save the ship

Meteors have hit the ship and the reactor is overheating. You have **8 minutes**. Seal the torn wings, put out the fires, carry coolant to the reactor, free the frozen dishes, then release the core together. If you make it, the core blows up far away. If you don't:

![The ship explodes in front of Saturn](docs/explosion.gif)

- **Up to 8 players.** Send a link and your friends float beside you as astronauts. Or join any open crew, or play alone.
- **It grows with the crew.** One player gets 15 repairs, eight get 42, in new places every time.
- **Real spacewalk physics.** Push something without holding on and you only push yourself away. The coolant spray blows you off the wing. The spinning rings sweep you along.
- **No names, no chat, no accounts.** Players are known by the colour of their suit.

| | |
|---|---|
| ![An astronaut above a gravity ring](docs/spacewalk.jpg) | ![The start of a crew mission with markers and the countdown](docs/mission.jpg) |
| **Go outside** and hold on to a ring that turns at 1 g | **Eight minutes**, and a list of things on fire |
| ![The ship in front of a black hole](docs/black-hole.jpg) | ![The ship taken apart in front of Saturn](docs/apart.jpg) |
| **Visit a black hole** whose light really bends | **Take the ship apart**, piece by piece |

## Go inside

Through the airlock, helmet off, and float. Nineteen kinds of room, all in their true places, so every window shows the real ship and Saturn sweeping past. In the rings only the spin holds you down: stop them and you float.

| | |
|---|---|
| ![The ring corridor with sleeping berths, consoles and pressure doors](docs/corridor.jpg) | ![The flight deck with sunlight on the floor](docs/flight-deck.jpg) |
| **Crew quarters** in a ring, where the floor curves up ahead | **The flight deck.** The controls work |
| ![Saturn in the windows of the lounge](docs/lounge.jpg) | ![An astronaut and the lander on Enceladus, with geysers and Saturn](docs/enceladus.jpg) |
| **The lounge**, with Saturn going by | **Enceladus**, one lander flight away |

## Fly to Enceladus and land

The clamps open, the lander drifts free, turns, burns, and brakes over the geysers. For the last 300 metres it is yours: touch a key and you fly, touch nothing and the autopilot lands. It obeys real mechanics: thrust only along its axis, spin that has to be stopped again, legs that give way, gravity a ninetieth of Earth's. In airless space the engine blows the frost away flat and straight.

| | |
|---|---|
| ![The lander turning beside the ship's rings](docs/leaving.jpg) | ![The lander in front of half-lit Enceladus, Saturn above](docs/approach.jpg) |
| **Leaving the ship** | **Enceladus ahead** |
| ![The lander braking over the long cracks, geysers behind](docs/braking.jpg) | ![The lander just above the ice, frost flying off in rays](docs/landing.jpg) |
| **Braking** over the cracks the geysers come from | **Touchdown** between the beacons |

## What else you can do

- **Go inside, from end to end:** float from the glass docking pods and the bridge, past window tunnels and cargo holds, to the engine hall 750 metres away. Take a lift into either spinning ring and walk through crew quarters, lounge, garden, mess, laboratory, gym and medical bay. Sit in the pilot's seat, or lie down in a berth
- **Fly from the pilot's seat:** press V in the shuttle
- **Walk on Enceladus:** once you are down, hop for half a minute at a time, and let a geyser throw you 180 metres up
- **Look around:** turn the ship, click any of 23 parts to read about them and work them
- **Fly the shuttle** between asteroids, or land on one in your suit
- **Three places:** high orbit over Saturn, the ice of its rings, and the black hole
- **Smaller jobs** outside, with your best times
- **Photo tools:** zoom, focus blur and poses for the astronaut
- **A one-minute film** of the ship

<details>
<summary><b>Keys</b></summary>

| | |
|---|---|
| **Spacewalk** | W A S D fly, Space and C up and down, mouse turns, Q and R roll, Shift boosts, X stops |
| **Work** | E holds on or takes something, hold F to repair |
| **Crew** | G waves |
| **Inside** | W A S D float or walk, Space jumps, E uses lifts, seats, controls and the airlock |
| **Landing** | Space burns, W A S D steers, C lowers, mouse looks round, R autopilot, Enter skips the flight |
| **Enceladus** | W A S D hop, Space jumps and lifts, C comes down |
| **Shuttle** | W and S set the speed, mouse steers, Shift boosts, V goes into the cockpit |
| **Always** | 1 to 5 switch between looking, spacewalk, shuttle, inside and Enceladus, P photo, M sound, Esc close |

On a phone, use the thumb stick and the buttons on the screen.
</details>

## How it is made

**The ship** is modelled by Python scripts in Blender from five reference sheets, 1.35 million faces in all. Shade, the light of its windows and 82 floodlights are baked into the model; sunlight is live.

**The picture** is three.js with a pipeline of its own: light that bounces between surfaces, frames blended over time into one clean picture, lens blur, automatic exposure and a film curve. Phones get a lighter version.

**The black hole** is not a painted ring. For every pixel, light is followed backwards along its real path around the hole. A path depends on a single number, how close the ray is aimed, so all of them are worked out once at the start and looked up. The arch over the top, the thin ring and the smeared stars come out by themselves.

**You cannot fly through anything.** The page carries a second copy of the ship's real surface, at most 12 cm off, and follows each movement as every part sees it, even while the part is turning.

**The game rules are one file**, [`room.js`](Web/server/room.js). It runs in the browser when you play alone, on your computer while developing, and on Cloudflare Durable Objects for crews. The damage is placed by the same dice on every screen, so only positions and progress travel over the line.

```mermaid
flowchart LR
  A[Python scripts] --> B[Blender model]
  B --> C[Baked light]
  C --> D[Packed ship]
  C --> E[Solid surface]
  D --> F[Website, three.js]
  E --> F
  F <-->|positions, repairs| G[Crew server, up to 8 per crew]
```

## Run it yourself

Needs [Node.js](https://nodejs.org) 22 or newer.

```bash
git clone https://github.com/Luciferxy/isv-at-saturn.git
cd isv-at-saturn/Web
npm install
npm run dev
```

Then open http://localhost:5200. Crews work there too: open the invitation link in a second window.

| Folder | What is in it |
|---|---|
| [`Web/src`](Web/src) | the website and the game |
| [`Web/server`](Web/server) | the rules of the mission, and a crew server for your computer |
| [`Web/cloudflare`](Web/cloudflare) | the public crew server |
| [`scripts`](scripts) | builds the ship, Saturn and the scenes in Blender |
| [`references`](references) | the sheets it was modelled from |
| [`docs/DEVELOPING.md`](docs/DEVELOPING.md) | how every part works, how to rebuild and publish |

The Blender file with its textures is on the [release page](../../releases).

<details>
<summary><b>Renders from Blender</b></summary>

| | |
|---|---|
| ![The ship in high orbit](docs/renders/01_hero.jpg) | ![The ship over the ring plane](docs/renders/02_ring_plane.jpg) |
| ![The gravity rings](docs/renders/03_centrifuges.jpg) | ![The engines](docs/renders/04_fusion_engines.jpg) |
| ![The propellant tanks](docs/renders/05_propellant_tanks.jpg) | ![The forward shield](docs/renders/06_forward_shield.jpg) |

</details>

## Credits and rights

Built with [three.js](https://threejs.org), [three-mesh-bvh](https://github.com/gkjohnson/three-mesh-bvh), [meshoptimizer](https://github.com/zeux/meshoptimizer), [Vite](https://vite.dev) and the [Roboto Condensed](https://fonts.google.com/specimen/Roboto+Condensed) typeface, each under its own licence.

The music on the website is Hans Zimmer's theme from *Interstellar*. It is not part of this repository and may not be reused from here. The code runs without it.

There is no open licence on this project yet: you are welcome to read it and learn from it, but please ask before you reuse it.

If you saved the ship, a ⭐ helps others find it.
