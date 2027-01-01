# Touchline 99

A broadcast-styled football management and match game. Everything in it —
the league, the twenty clubs, their crests, and all 360 players — is original
fictional content. No real club, player, league or brand appears anywhere.

**Play:** https://dynamox-dev677.github.io/8-bit-football/

**Also here:** [Golden Coast](https://dynamox-dev677.github.io/8-bit-football/racing/),
a 3D car racing game. It is a standalone page in `public/racing/`, built on
Three.js 0.180.0 (MIT), and shares no code with Touchline 99. It has four
maps that each have their own road, weather and hazards, five cars, races, an
eleven-chapter story, and free roam with traffic, people, police and garages.
Up to six people can play online: one hosts a room, the others join by code or
link, and the browsers connect directly. [PeerJS](https://peerjs.com) 1.5.5 (MIT)
and its free public server are used to find each other.
The Blender scripts that made its models are in `tools/racing/`.

## What's in it

| Screen | What it does |
| --- | --- |
| Main menu | Keyboard- and mouse-navigable, themed by your club |
| Team select | Carousel of 20 clubs; picking one rethemes the entire UI |
| Squad & formation | Top-down pitch, drag to swap positions, five formations |
| Player card | Six attributes as numbers and bars, club-coloured |
| In-match | Live simulation with score bug, radar, possession, lower-thirds |
| Full time | Two-sided comparison bars and a man-of-the-match card |
| League table | 20-club standings with form guide, your club highlighted |

## Design system

- **Ground:** near-black `#0A0C10` with a lifted charcoal `#151922` for panels.
- **Accent:** dynamic. The selected club's primary colour is written to CSS
  custom properties (`src/theme.js`) and themes every screen.
- **Semantics:** green / amber / red are fixed and never take club theming.
- **Type:** Oswald (condensed, all-caps) for display, Inter for body, tabular
  figures anywhere numbers align.
- **Motif:** a single `-8deg` skew, defined once as `--skew` and reused on
  every button, card, bar and divider.
- **Motion:** 200–350ms, counting numerals, sequenced bar fills, and a
  full-screen goal takeover. All of it respects `prefers-reduced-motion`.

## Match engine

`src/engine/match.js` is a zone-based possession simulation rather than a
physics sim. The ball holds a continuous field position and each minute
resolves three contested actions weighted by the two sides' ratings. Player
markers are derived from their formation slot, shifted by where the ball is.
It produces roughly 2.5–4 goals and 15–20 shots a match.

## Running locally

```
npm install
npm run dev
```

## Deployment

Pushes to `main` build and publish to GitHub Pages via
`.github/workflows/deploy.yml`. The site is served from the `/8-bit-football/`
subpath, which `base` in `vite.config.js` accounts for; fonts and icons load
by relative path, and `index.html` is copied to `404.html` as the standard
static-host fallback alongside hash-based routing.

## Still Dancing (beta)

`public/still-dancing/` is a dancer made of light that moves when your face does.
Smile, raise your eyebrows, tilt your head or close your eyes, or teach it one
small movement of your own. Faces are read on the device by
[MediaPipe](https://ai.google.dev/edge/mediapipe) (Apache 2.0); the page blocks all
connections to other servers. The dance steps are real recordings from the
[CMU Motion Capture Database](http://mocap.cs.cmu.edu), created with funding from
NSF EIA-0196217, in the BVH conversion by B. Hahne.

## The Last One (beta)

`public/the-last-one/` is a short 3D story game about the café marron
(*Ramosmania rodriguesii*), a plant thought to be extinct until a schoolkid found
one on Rodrigues Island around 1980. Find it, protect it, send a cutting to Kew
Gardens, keep trying for seeds and bring young plants home. At the end, players
photograph a real plant near them; the photo stays on the device. Some scenes are
imagined, and the game says so.

Facts: [Kew, Plants of the World Online](https://powo.science.kew.org/taxon/urn:lsid:ipni.org:names:936959-1/general-information)
and [State of the World's Plants and Fungi 2023](https://www.kew.org/sites/default/files/2023-10/State%20of%20the%20World's%20Plants%20and%20Fungi%202023.pdf).
Built with [Three.js](https://threejs.org) (MIT). Models, effects and music are made
in code. Fonts: IM Fell English and Alegreya Sans (SIL Open Font License).
