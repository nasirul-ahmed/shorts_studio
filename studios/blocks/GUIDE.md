# 3D block films: how to write the scenes

A film is a folder in `channels\<channel>\films\`. It needs only `story.json` (the screenplay) and `post.json`.

## How it works

A film is a **screenplay**: who, where, what they do, what they say. The engine does the rest: acting, walking round furniture, holding things, cameras, light, weather, sound effects and music. You write words, never positions in numbers unless you want to.

```
story.json -> check -> voices -> stage (who is where) -> plan (when) -> camera -> pictures -> sound from the actions
```

- `studio words` lists everything that can be used. It asks the engine itself, so it's never out of date. `studio words castle` lists the spots in one place.
- `studio look` draws test pictures. It only records voices again if the words changed.
- Fix every `note:` it prints. They mean something is hidden, too far to walk, or two people stand inside each other.
- **Something missing (a person, thing, action or place)? Add it to the engine once**, not to one film. See the end of this guide.

Good examples: `channels\roblox\films\09_slowest_race` and `12_wishing_well`.

## story.json

```json
{
 "cast": {
  "tiny":  {"kind": "person", "look": {"hair": "#3b2f6b", "top": "#5a8dff"}, "size": 2.4, "voice": "crowd"},
  "pizza": {"alive": true, "voice": {"voice": "am_puck", "pitch": 7, "speed": 0.85}},
  "cup":   {"kind": "trophy"}
 },
 "sets": {
  "class": {"place": "classroom", "time": "day", "options": {"board": "MONEY"}, "add": [{"thing": "sofa", "id": "sofa", "at": [2, -3]}]}
 },
 "shots": [
  {"id": "S1", "dur": 4, "set": "class", "music": "sneaky",
   "on": {"kai": "left", "tiny": {"at": "right", "mood": "sad", "hold": "cup"}},
   "do": [
    {"who": "kai", "does": "walk", "to": "beside tiny", "at": "word help"},
    {"who": "tiny", "does": "give", "to": "kai"},
    {"fx": "confetti", "at": "after tiny"}
   ],
   "say": [{"who": "tiny", "text": "Can you help me?", "mood": "shy"}]}
 ]
}
```

**style**: `"style": "avatar"` at the top of `story.json` gives the block look: characters with big heads, separate strands of hair, large eyes, short straight arms and legs and detailed clothes, plastic surfaces and ground with studs. Without it (or with `"toy"`) a film keeps the first look with big round heads. The same story works in both. Test film: `00_new_look_test`. New films from a template have it.

**Names on clothes** (avatar look only): everybody who is a person wears their name on the chest, the back (or backpack) and the sleeves. It's part of the clothes, so it turns and moves with them, and it's always in capitals.

- The name is the word the story uses: `kai` wears KAI, `"tim": {"kind": "person"}` wears TIM. `"name": "Grandma Jo"` prints something else, `"name": false` prints nothing. Up to 14 letters. Short names are easier to read.
- Passers-by (`crowd`, `person`, `child`) have no name. Animals get a small coat with their name only if the cast gives them one: `"biscuit": {"kind": "dog", "name": "Biscuit"}`. Birds, ghosts, monsters and living things can't wear one yet.
- The name moves by itself when a tie, scarf, cape or burger suit covers it.
- In a close picture of somebody talking, the captions can cover part of the name. Use `mid` the first time a new person talks.

**Other clothes**: `"outfit": "pyjamas"` (`studio words` lists them) or own colours: `"outfit": {"top": "#e23b4a", "pants": "#ffffff"}`. In the cast it's for the whole film. In a shot's `on` it lasts until another outfit, and `"outfit": null` gives the normal clothes back. Hair, face, body and name stay the same.

**Who somebody is** is written once: skin, hair colour and main clothes in `LOOKS` in `1_cast.js`, everything else (hairstyle, eyes, face, body, lettering, details) in `AV.designs` in `0d_designs.js`. Every shot of every film uses it. `studio words kai` prints it, `studio characters kai` draws it from six sides, with a close picture of the face, `studio characters roblox <film>` draws the cast of one film. Don't change hair or colours in `look` for somebody who comes back: change `LOOKS` or `AV.designs`, or use `outfit`. Test films: `00_names_test`, and `00_long_story_test` with the same people in many scenes and clothes.

**cast**: only needed for people who aren't ready-made or need something special. `kai`, `dog`, `robot`, `duck2` work without it. `kind` is a person, animal or thing. `look` changes colours and hair (`skin hair style top pants jacket hood pack glasses`; hair styles: `messy puffs swept long bun`; in the avatar look also `spiky slick sidepart mohawk undercut fade bowl wisp shag wavy pigtails rollers bald crownbraid dreads topknot fluffy curls`; `iris` is the eye colour). `alive` gives a thing a face, arms and legs. Also `size`, `wear`, `hold`, `mood`, `label`, `battery`, `c` (colour), `text` (for signs and notes).

**sets**: a place with a name, so several shots share it. **The engine remembers**: whoever sat down, moved, picked something up or felt sad is still like that in the next shot of the same set, even if another set came between. Size and clothes stay for the whole film. `add` puts extra things in the place. A shot can also name a place directly: `"place": "park"`.

**Each shot**

| Key | Meaning |
|---|---|
| `id`, `dur` | Letters and numbers, starting with a letter. `dur` is the shortest length: the shot grows if the voice needs longer |
| `on` | Who is in the shot. Left out: everybody who was there before. A list `["kai", "nova"]`: they stand in a row, left to right. With details: `at mood pose hold wear outfit face size label battery` |
| `do` | Actions, in order. Each person does one after another; different people act at the same time |
| `say` | `voice` or `who`, `text`, and maybe `mood`, `to`, `off_screen` (narrator), `speak` (spelling for the voice only) |
| `camera` | Leave it out and the engine chooses. See below |
| `time`, `weather`, `music` | `studio words` lists them. Without `music` it follows the moods |
| `transition` | `cut fade flash whip iris zoom flicker`: how this shot begins. Without it the engine chooses |
| `crowd` | `8`, or `{"n": 8, "does": "cheer", "mood": "happy", "kind": ["person", "robot"]}`. `"does": "walk"` makes passers-by |
| `card` | Big words at the top, such as `DAY 2` |
| `area` | A spot of the place to play around, such as `"kitchen"` |
| `night` | Stronger glow, for dark scenes |

**Where** (`at`, `to`): a spot of the place, or `left right middle front back "far left" "back right" "off left"`..., `[x, z]` in metres from the middle of the place (+x is right, +z is towards the camera), `[x, y, z]` in the air, or next to somebody: `"beside kai"`, `"behind sofa"`, `"in front of kai"`, `"on table"`, `"over kai"`. People need about 2 metres each.

**When** (`at`): seconds, `"line 2"`, `"after line 1"`, `"word truck"` (the first time that word is said), `"after kai"`, `"with kai"`, `"end"`, each with `+ 0.5` or `- 0.5`. Left out: straight after the person's last action. `for` is the length, `until` the end.

**Actions**

- Going somewhere: `walk run sneak enter exit follow chase jump_to fly float slide roll teleport fall_from_sky upstairs`. They find a way round walls, furniture and people.
- **Chases:** one person has `chase`, the others `run` without `to`. Scared people escape: when the next shot is in another place they run out: through the door if the place has an `exit` (`haunted_house`, `haunted_bedroom`), else past the camera. In a place with a `lane` (`haunted_hallway`, `hallway`) they run towards the camera with the hunter behind. In the next room they come in running. Only playful chases, or a story that stays in the same room, use a loop (`Dir.ring` in `5b_think.js`). If nobody runs in front of a `chase`, or somebody shouts "RUN!" and nobody moves, the engine adds the running itself.
- **Avoid continuity mistakes:** nothing changes during a cut unless the viewer sees it. In the same place everybody keeps their side, and people and things don't appear or disappear. The engine puts two people back if they changed sides without walking (`keepSides`) and prints a `note:`. `continuity` in `screenplay.py` gives a `tip:` for the rest.
- With somebody (`to`): `high_five hug shake_hands pat bump`. They walk to each other first.
- With things: `take` and `pick_up` (`thing`), `give` (`to`), `throw` (`to` a person, who catches it, or a place), `drop put_down show`.
- Changes: `{"who": "kai", "mood": "sad"}`, `label` (`text`), `battery` (`to`), `emote` (`emote`: `! ? zzz love idea`...), `wear` and `take_off` (`thing`), `grow` and `shrink` (`to` = new size), `turn` (`to`).
- `sit`, `sleep`, `lie`, `kneel`, `hide`, `freeze` last until `stand`, `wake` or the next walk. `"on": "sofa"` sits on something from `add`.
- `size`: 1 is normal, 3 is a giant.

**Camera**

- Leave it out for normal shots: people who talk get closer pictures, people who move are followed, and the first shot in a place shows the place.
- `"close kai push"`: size, who, move. Sizes: `face close mid full wide low high top side back over pov`. Moves: `push pull left right up down orbit hold shake follow`.
- Cuts inside a shot: `["wide kai nova", {"shot": "close", "on": ["cup"], "at": "word gold"}]`.
- `"view:front"` uses a ready view of the place.
- `{"from": [x, y, z], "look": [x, y, z], "lens": 44}` puts the camera at an exact point of the place, for a special picture such as Dad seen through the classroom window (film 13). A higher `lens` sees more.
- The engine tries about 40 positions and takes one where the faces aren't hidden. It prints a note if there is none.

**Voices:** `kai` (also the narrator), `zuri`, `milo`, `nova`, `old`, `crowd`. Settings are in `voices.json`. A cast member can have its own: `"voice": {"voice": "am_puck", "pitch": 7, "speed": 0.85}`.

## shots.js (only for something special)

Most films don't have this file. Use it when a shot needs something the screenplay can't say: leave `set` and `place` out of that shot in `story.json` and draw it here with a function of the same name. Films 01-06 were made this way.

The engine files and the film's shots share one scope, so every name in the kit works directly. Don't import anything. The first part of a shot builds its scene once. The function it returns runs for each frame with `u` (seconds into the shot) and `d` (its length).

Movement must depend only on `u` or `U.t`. Never use `Math.random()` or the clock: several workers draw the frames. Use `rnd()` while building.

| Need | Use |
|---|---|
| **Place, with its light and sky** | `const W = Env.place('school')`. See "Worlds" below. Use this for every new film |
| Light (old films) | `light(DAY)`, `light(WARM)`, `light(NIGHT)`, or `light({ ...DAY, sky: '#...' })` |
| Place (old films) | `dayStreet()`, `stat(() => school())`, `stat(() => { street(1); sky(); })` for a night street. The school board says "TRUTH TEST", so cover it in a new story |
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

## Worlds

A world is a finished place: buildings, scenery, furniture, light and sky. **Every shot happens in one.** See them all with `studio places`, which draws `studios\blocks\places\<place>_day.jpg`. For other light: `studio places city,school --at night`.

```js
S1() {
  const W = Env.place('school', { time: 'evening' }), k = named(kai(), 'kai'), way = W.walk([[0, 12], [0, 3]]);
  return (u, d) => { W.parts.gate.set(ez(sg(u, 0, .8))); act(k, { ...way(u), f: { mouth: 'smile' } }); W.cam(u, d, 'front'); };
}
```

| Place | What is there | Moving parts |
|---|---|---|
| `city` | Shops, flats, offices, crossing, clock tower, cafe, park opposite | `lights` (traffic lights: `set('red')` or any colour), cars. `traffic: 0` stops the cars |
| `suburb` | Family houses, gardens, fences, driveways, road | |
| `home` | House cut open: living room, kitchen, stairs, bedroom, landing | `door`, `W.stairsWay` to walk upstairs |
| `lobby` | Block of flats cut open: three floors, stairs | `lift.set(height, doorsOpen, 'floor')`, `W.floorHeight` |
| `school`, `classroom`, `hallway` | Front and yard, class (`board: 'WORDS'`), lockers | `gate`, `door` |
| `hospital`, `ward` | Front with ambulance, room with beds | `doors` |
| `supermarket`, `restaurant`, `office`, `studio` | Shelves and till, counter and booths, desks and skyline, TV stage (`map`, `title`, `desk: 0`) | |
| `park`, `beach`, `river`, `rooftop` | Fountain and playground, sea and palms, mountains and rope bridge, view over the town | |
| `obby` | Obstacle course in the sky, start to finish | `mover.at(U.t)` is the top of the moving platform, `W.jumps` |

More places (`8_lands.js`). Outside: `forest jungle desert snow farm moon volcano underwater castle candy cave clouds stadium` (`text`: the banner). Rooms: `bedroom livingroom kitchen library lab throne_room spaceship theatre gym haunted_house` (`text`: a banner in `theatre` and `gym`).

- `time`: `day`, `evening`, `night`, `grey`. `light: { ... }` changes single values, for example `{ blur: .6 }` for a softer background.
- `W.cam(u, d, 'front')`: a ready camera with a slow move. A wrong name prints the list. `cams()` still works for your own.
- `W.at('left')`: a good place to stand, for `act(g, { ...W.at('left'), f: ... })`.
- `W.walk([[x, z], ...], { v, t0, run, face })`: walks along points and climbs stairs, ramps and bridges by itself. `look` prints a **note** when the way goes through a wall or furniture. Fix the points.
- `W.dim(k)`: lights out. `W.fade(k, 'night')`: the sky changes to another time.
- `move: [x, y, z]` moves the whole place, when a shot was written for people at another spot.

**The picture is tall and narrow.** Only about 6 metres beside a person are visible, so put what matters *behind* people. Keep trees, lamps and posts out of the space between the camera and the faces.

### A place for one film

```js
const yard = () => Env.make(b => {
  Env.ground(b); Env.horizon(b); Env.clouds(b);
  b.in(0, 0, -14, 0, () => Env.house(b, { c: '#a9d3e8', garage: 1 }));   // x, y, z, turn
  b.in(4, 0, -6, 0, () => Env.tree(b, 'blossom'));
  return { spots: { door: [2, -9] }, views: { front: [[0, 2.8, 9], [0, 3.6, -2], 48] } };
}, { time: 'day' });
```

| File in `engine\env` | Has |
|---|---|
| `1_core.js` | Surfaces, builder, light, walking, cameras |
| `2_nature.js` | `ground tree bush hedge rock flowers tufts mountain hill horizon clouds water river` |
| `3_street.js` | `road crossRoad streetlight trafficLight bench bin hydrant postbox planter fence car traffic busStop sign cone barrier parking fountain slide swings umbrella cafe skyline` |
| `4_build.js` | Whole buildings: `house shop flats office schoolFront hospitalFront diner`. Pieces: `wall` (with real holes), `window doorway roof flatRoof stairs railing balcony awning food` |
| `5_inside.js` | `room` and furniture: `sofa bed kitchen table tv bookshelf wardrobe schoolDesk board lockers wardBed shopShelf till booth officeDesk` and more |
| `6_moving.js` | `door slidingDoor gate lift mover spinner bridge ramp` |
| `7_places.js` | The finished places |
| `8_lands.js` | Two kits, `land` and `hall`, that make many places from a short description |

Parts: `b.box(colour, w, h, d, x, y, z, { s: 'brick' })`, `b.cyl(colour, r, h, x, y, z)`, `b.ball(...)`, `b.text(...)`. Here **y is the bottom** of the part, and the colour comes first. Surfaces: `brick block siding boards wood shingle tile smalltile check slab plaster concrete asphalt grass leaf rock sand fabric bark gloss metal glass pane glow plain`. `solid: 1` stops walkers, `top: 1` can be stood on. A storey is 4.6 high and a door 3.5.

Detail is cheap: all parts with one surface become one mesh, so a whole city street draws in about 0.1 seconds a frame. Lamps (`b.lamp`) are not cheap: use four at most. For scattered things use `b.rnd()`, `b.pick()` and `b.range()`, never `Math.random()`.

## sound.py (only for something special)

Without it, `soundtrack.py` reads the story and composes the music: a theme, key, speed and instruments made from the film's name, played differently for each moment. It also chooses the mood light, the transitions and the sound hits. Every action makes its own sound at the right moment. With it, `music(T, a, pop4)` returns your own music and `sfx(...)` adds your own effects: `P(shot, sound, seconds, loudness, left_right)`. A file with only one of the two is fine. Example: `04_tiny_first_day`.

## Adding to the engine

Add what a story needs once, and every later film can use it by name. `studio words` shows it at once.

| New | Where | How |
|---|---|---|
| Person | `director\1_cast.js`, `LOOKS`, and `director\0d_designs.js`, `AV.designs` | One line of colours, one line of design. Give them another hair shape, eyes and clothes colour than the people they meet. Then look at `studio characters <name>` |
| Hairstyle | `director\0b_hair.js`, `AV.hairs` | One line: a scalp (`cap` or `shaved`) plus clumps of hair (`lock`, `bang`, `spike`, `braid`, `ringlet`, `coil`, `roll`). The start of the file explains the pieces. Parts called `front`, `sideL`, `sideR` and `back` swing by themselves, `top` disappears under a hat and the rest is pressed flat |
| Outfit | `director\1_cast.js`, `Dir.outfits` | One line of colours |
| Animal | `director\1_cast.js`, `BEASTS` or `FOWL` | One line: colours, ears, tail, size |
| Thing | `director\2_props.js` | One line of shapes, standing on y 0 |
| Something to wear | `director\2_props.js`, `Dir.wear`, and for the avatar look `AV.wear` in `0e_body.js` | If it covers the chest or back, say where the name goes: `AV.moved` or `AV.aside` in `0_avatar.js`. Hats are in `AV.hat` and are drawn in the head's own metres, so they always fit |
| Materials and shapes of the avatar look | `director\0a_forge.js` | `AV.mat(colour, kind)`: skin, cotton, knit, denim, rib, silk, leather, rubber, metal, gloss, matte, hair. `AV.block` (cloth with folds), `AV.cord`, `AV.cut`, `AV.clump` (one strand of hair) |
| Faces | `director\0c_face.js` | Eyeballs, lids that close, lashes, 3D eyebrows, nose, mouth. The list of `f` words is at the top. Moods move from one to the next (`f.mix`) |
| Bodies, clothes, hats, accessories | `director\0e_body.js` | `AV.person` reads every word of a design. A new word is one line here |
| Names on clothes, walking, hair under hats | `director\0_avatar.js` | Sizes are at the top. Actions that need another shape are in `3b_avatar_acts.js`, plastic and studs are in `env\1_core.js` (`PLASTIC`) |
| Mood, action | `director\3_acts.js` | An action moves arms, legs and head for `k` from 0 to 1. It then works for everybody |
| Effect, weather | `director\4_effects.js` | |
| Place outside, room | `env\8_lands.js`, `add1` or `add2` | Then `studio places <name>` |
| Sound for an action | `autosound.py`, `SOUNDS` | The name used in `sfx` of the action |

How the parts work together: `6_director.js` replays earlier shots (`stage`), turns lines into timed moves (`plan`) and builds the shot (`shoot`). `5_camera.js` finds the camera. `screenplay.py` checks the words.

### Rules for the old files

A detailed one-off place goes in `7_places.js` with `spots` and `views`. Never change something existing in `1_kit.js` or `2_moves.js`: every film uses it. Afterwards run `look` on `01_battery` and check nothing changed.
