# The handmade look

How to film a Cardboodles story that looks like real cardboard stop-motion. For the full list of words, run `words cardboard`. A complete story to copy is `example.json` in this folder.

## Make one

1. Copy `example.json` to `channels\cardboard_kids\scripts\<week>\<name>\scenes.json` and write your story in it. Keep `"look": "handmade"` at the top: without it the first cardboard engine films the script.
2. `look cardboard_kids <folder>` checks the script, records the voices and saves `look.jpg` with one picture of every shot. `--at 3.2,8.5` draws other moments. Fix every `fix:` and `note:` line, and look at the pictures yourself.
3. `film cardboard_kids <folder>` films it. **With today's settings a good film goes to `ready_to_post`.** It isn't posted.

## A shot

```json
{"set": "bedroom", "dur": 3, "shot": "full", "move": "push", "word": "ACHOO!",
 "cast": [{"who": "boy", "at": [-1.5, 0.9], "do": "gasp", "mood": "surprised", "look": "box"},
          {"who": "dragon", "at": [1.5, 0.9], "do": "idle", "mood": "scared", "then": [{"at": 1.6, "do": "fall_over"}]}],
 "props": [{"what": "box", "at": [0, 0.7], "do": "sneeze"}],
 "say": [{"voice": "boy", "text": "That box just sneezed!"}]}
```

- **Places on the floor** are `[x, z]`: x is left to right, z is back to front. Two characters stand well at x -0.75 and 0.75, or -1.5 and 1.5 with a big thing between them. Named spots work too.
- **Leave `at` out** and everybody stands in a row, or stays where they were in the shot before if the place is the same.
- **A shot with two beats** uses `then`. One reaction after another is what makes the characters feel alive. Give each pose at least 0.8 seconds.
- **Hands:** `holds` starts with the thing in the hands. `take`, `give` and `put` pass it on.
- **Light** follows the place. Write `light` only for a change, such as `night`.

## Filming well

- **Avoid continuity mistakes in the film.** In the same place everybody keeps their side, and people, things, weather and light do not change during a cut unless the viewer sees it happen.
- Change the kind of shot every time: full, close, two, low. Start with a picture that asks a question.
- After something surprising, show a **close** face. That's where children read the feeling.
- **detail** shows a small thing. **low** makes things big, **high** makes them small and lonely. **wide** is for the first look at a place, or for an ending.
- Hold still for jokes (`"move": "hold"`). Use `push` for feelings.
- One or two effects in a film are special. In every shot they're noise.
- Use `"wipe": true` for a big jump in time or place, at most twice.

## Story patterns

| Pattern | How it goes |
|---|---|
| The strange thing | A thing behaves oddly, they look closer, someone small needs help, they make something for them, last small joke |
| We can make it | A wish, a pile of card, `build` in a long still shot, it isn't quite right, it's better than planned |
| The mistake | Something breaks or is eaten, hiding it makes it worse, saying sorry, a shared repair |
| The long wait | One wish, three funny tries in the same frame, the fourth works in a way nobody expected |
| Too much | One is nice, three are funny, twenty are a problem, a friend has the simple answer |
| Bedtime | Someone can't sleep, each friend tries an idea, the quiet one works, light `night` |

## New characters

```json
"cast": {"zara": {"like": "girl", "top": "#3f9fd0", "hair": "bob", "wear": ["crown"], "voice": ["af_nova", 3, 1.0]}}
```

`voice` is the speaker, how many steps higher, and the speed. Without it the character speaks like the one in `like`.

## Add something to the engine

Add it where every later film can use it, not for one film. Then run `words cardboard`, which reads the list again.

| To add | File |
|---|---|
| A kind of card, paper or pattern | `1_craft.js` |
| A light | `2_stage.js`, `LIGHTS` |
| A character, hair or something to wear | `3_people.js` |
| An action or a feeling | `4_acts.js` |
| A thing or furniture | `5_things.js` |
| A place | `6_places.js` |
| A kind of shot | `7_camera.js` |
| An effect or paper sign | `8_effects.js` |
| What a thing does in a shot (`build`, `become`) | `9_film.js` |
| A sound | `sounds.py` |
| A voice, a check | `script.py` |

How it's made: 24 pictures a second, with a new pose on every second one (every one when something runs). Each picture is the average of 28 exposures with the lamp and lens moved a little, which gives the soft shadows and the blurred background.
