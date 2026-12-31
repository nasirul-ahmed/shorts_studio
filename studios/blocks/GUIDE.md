# 3D block films: how to write the scenes

A film is a folder in `channels\<channel>\films\` with four files.

## story.json

```json
{"id": "D1", "dur": 3.5, "night": true, "say": [{"voice": "kai", "text": "...", "off_screen": true}]}
```

- `id`: letters and numbers, starting with a letter, unique in the film. It must match a function in `shots.js`.
- `dur`: shortest length in seconds. The shot grows if the voice needs longer, in half-second steps so cuts land on the music.
- `night`: stronger glow for dark scenes. Leave it out for daytime.
- `off_screen`: a narrator line, so nobody's mouth moves.
- `speak`: optional. A different spelling for the voice only, when a word sounds wrong. The caption still shows `text`.
- Voices: `kai` (also the narrator), `zuri`, `milo`, `nova`, `old`, `crowd`. Settings are in `voices.json`.

## shots.js

The engine files and the film's shots share one scope, so every name in the kit works directly. Don't import anything. The first part of a shot builds its scene once. The function it returns runs for each frame with `u` (seconds into the shot) and `d` (its length).

Movement must depend only on `u` or `U.t`. Never use `Math.random()` or the clock: several workers draw the frames. Use `rnd()` while building.

| Need | Use |
|---|---|
| Light | `light(DAY)`, `light(WARM)`, `light(NIGHT)`, or `light({ ...DAY, sky: '#...' })` |
| Place | `dayStreet()`, `stat(() => school())`, `stat(() => { street(1); sky(); })` for a night street. The school board says "TRUTH TEST", so cover it in a new story |
| Characters | `kai() zuri() milo() nova() boss()`, `person(extra(i))` for passers-by, `person({ skin, hair, style, top, pants, ... })` for new ones |
| Someone who talks | `named(kai(), 'kai')`: the name must match the voice |
| Someone who doesn't | `add(kai())` |
| Pose, every frame | `act(g, { x, y, z, ry, s, L, R, l, r, h, b, sq, f })`: L/R arms `[forward, out]` (negative = up in front), l/r legs, h head, b body, sq squash, f face |
| Face | `f: { eyes: 'wide' 'happy' 'shut' 'cool', mouth: 'smile' 'open' 'sad' 'flat' 'smirk' 'o', look: [x, y], tilt, up }` |
| Moves | `...wk(u * 8)` walk, `...hop(u)`, `...cheer(u)`, `crowd([...])` |
| Labels | `tag('text', colour, x, y, z)`, `battery(n)` with `over(battery, person, n)` |
| Extras | `confetti()`, `rays()`, `orbs()`, `door()`, `coinRain()`, `dog()`, `bird()`, `car()`, `heart()` |
| Camera | `cams(u, d, [from, lookAt, lens], [to, lookAt, lens])`, `shake(.05)` |
| Easing | `sg(u, start, end)` gives 0-1, then `ez()` smooth, `back()` overshoot, `el()` springy, `mix(a, b, k)` |
| Flash | `FX.flash = ...`, `FX.tint` |

Shapes: `B(w, h, d, colour)` box, `Cy(r, h, colour)` cylinder, `Sp(r, colour)` ball, grouped with `G(...)`, placed with `at(mesh, x, y, z, rx, ry, rz)`. Always `add()` the result.

People are about 3 units tall. Captions cover the lower part of the picture, so keep faces and important things in the upper two thirds.

Exact arguments are in `engine\1_kit.js` and `engine\2_moves.js`. The closest finished film is the best example.

## sound.py

`music(T, a, pop4)` returns the music. `sfx(...)` adds effects with `P(shot, sound, seconds, loudness, left_right)`. The template explains each part.

## Adding a place, character or move

Try it in the film's own `shots.js` first. When a second film needs it, move it into `engine\1_kit.js` or `engine\2_moves.js` under a new name. Never change something existing there: every film uses it. Afterwards run `look` on `01_battery` and check nothing changed.
