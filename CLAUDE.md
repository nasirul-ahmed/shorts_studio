# Shorts Studio

A Python program on this Windows PC that sends YouTube Shorts to Telegram for approval and uploads them to two channels. It can also write and film new ones. `README.md` is the full manual; read it before changing how anything works.

Use simple, plain English with the owner. His time zone is Asia/Kolkata.

## Channels

| Folder and command name | YouTube channel | Handle | Content |
|---|---|---|---|
| `cardboard_kids` | Cardboodles | @cardboodles | Cardboard stop-motion cartoons, ages 3-7 |
| `roblox` | Wheres Kai Now | @whereskainow | 3D block stories in the style of Roblox videos, from any template. Gameplay stories are also possible |

- The folder names are old. Don't rename them: commands, sign-ins and schedules depend on them.
- Google's sign-in page shows old account names: **EVRYTing G** is Cardboodles, **Robox** is Wheres Kai Now. Check the channel name the program prints before answering `y`.
- Both channels share one Google Cloud project, `yt-automation-cardboard`. It is published (In production). Don't create another.

## Commands

Run from this folder. In a terminal the owner types `.\studio <command>`. From Claude Code use:

```
venv\Scripts\python studio.py <command>
```

| Task | Command |
|---|---|
| Check everything | `doctor` |
| Which videos are uploaded | `backlog` (also refreshes `BACKLOG.html`) |
| Send all waiting videos to Telegram, check taps every 30 seconds | `phone` |
| Send one video to Telegram | `approve <channel> <folder>` |
| Check Telegram taps once, now | `approvals` |
| Check taps and phone commands every minute | `schedule approvals` |
| From the owner's phone, in Telegram | `/pending`, `/send`, `/uploaded`, `/review`, `/help` |
| Everything a 3D screenplay can use: people, animals, things, actions, moods, places | `words`, or `words castle` for one place's spots |
| 3D places: draw them all, to choose from | `places`, or `places city,school --at night`. Pictures go to `studios\blocks\places` |
| 3D characters from six sides, with their names and clothes | `characters`, `characters kai,hazel`, or `characters roblox <film>` for the cast of one film. Pictures go to `studios\blocks\characters`. `words kai` prints how he looks |
| Let an AI repair the directing of a `story.json` (never the words) | `fix roblox <film>`, with `--ai claude` or `--ai ollama` |
| 3D films: templates, list, make | `templates`, `films roblox`, then `new`, `voices`, `look`, `build`, `sound`, `ready` (see "Making a 3D film") |
| Handmade cardboard look: word list, test pictures | `words cardboard`, `look cardboard_kids <script folder>`. Read `studios\cardboard\workshop\GUIDE.md` first |
| Film all unfilmed Cardboodles scripts of a week, one after another (run in the background) | `batch cardboard_kids <week folder>`, with `--count 3` for only three |
| Upload without Telegram | `upload <channel> <folder>` |
| Record a video uploaded by hand | `posted <channel> <folder> <link>` |
| Sign in to a channel (needs the owner at the browser) | `login <channel>` |

- `phone` runs until every video is answered, so **run it in the background**. Double-clicking `telegram_now.bat` does the same thing. Don't stop it while it says "Uploading".
- "Send my waiting videos to Telegram" means `phone`. Run `backlog` first and say which videos will be sent.
- Finished videos are in `channels\<channel>\ready_to_post\<folder>`, each with `video.mp4`, `episode.json` and `upload_text.txt`. `uploaded.txt` appears once it's on YouTube.

## Posting

1. The video goes to Telegram, and the owner taps **Post now** or **Reject**. Reject moves it to `needs_review`.
2. It uploads as **private**, because `audience = "manual"` in both `channel.toml` files.
3. The owner answers the "made for kids" question in YouTube Studio, then sets it to Public or schedules it.

The owner taps the buttons. Don't approve videos for him.

## Making a 3D film

This is for **any** Roblox-style video, whatever the trend. "In this world" is only one template. The engine (characters, places, voices, music, ending) stays the same, and the template gives the pattern.

**1. Choose the template.** Read `templates\*\template.md`, or run `templates`.
- The request names a pattern or clearly fits one: use it, and say which.
- It gives only a topic: suggest the best two templates with a one-line story for each, and ask.
- It fits none, or is a new trend: make a new template first (below). Don't force it into "In this world".

**2. Write the script** following the template's pattern. Show the owner a table of shots, words and pictures. **Wait for his yes.**

**3. Start the film** with the next number: `new roblox 04_salary --template in_this_world`. Read `studios\blocks\GUIDE.md` and run `words`, then write `story.json`: a **screenplay** with cast, sets, and for each shot who is there, what they do and what they say. The engine directs it. Don't write `shots.js` or `sound.py` unless the owner wants something the screenplay can't say.
- **Avoid continuity mistakes in the film.** Nothing changes during a cut unless the viewer sees it: in the same place everybody keeps their side, and people, things, clothes and light stay the same. Scared people run out of the place, and the next shot is somewhere else.
- **Every shot happens in a real place.** A school looks like a school, a home has rooms and furniture.
- **Names on clothes:** every person wears their name (KAI on his hoodie). Give new people short names. Never use floating name labels for this. See "Names on clothes" in `GUIDE.md`.
- **Somebody who comes back always looks the same.** Their look is in `LOOKS` in `1_cast.js` (colours) and `AV.designs` in `0d_designs.js` (hairstyle, face, clothes details). For other clothes use `outfit`.
- **Missing something?** Add the person, thing, action or place to the engine, so every later film has it. Don't build it for one film. This is a filmmaking engine, not a collection of scenes.
- Leave out `camera` first. Write it only where the automatic choice isn't good.

**4. Test pictures:** `look roblox 04_salary` (it records the voices itself when the words change). Open `channels\roblox\film_work\04_salary\look.jpg` and really look: heads or labels cut off, continuity mistakes between two shots, people inside each other, faces behind captions, trees or lamps in front of faces, wrong expressions, empty frames. Fix every `note:` it prints, and read every `tip:`. Fix and repeat. Use `--at 3.2,3.6` for fast moments. Then show the owner. **Wait for his yes.**

**5. Build:** run `build roblox 04_salary` in the background. It's slow; estimate the time from the first progress lines. If only the sound changes later, run `sound`.

**6. Check** `final.mp4`: length, some frames, and that there is sound. Ask the owner to watch it with sound.

**7. Hand over:** fill in `post.json`, run `ready roblox 04_salary`, then `phone` when the owner wants it in Telegram.

### A new template for a new trend

1. Look at 3-5 popular recent examples, or ask the owner for links. Note only the **pattern**: hook, order of events, length, camera, kind of title. Never copy a story, line, character, design or title.
2. Copy `templates\_blank` to `templates\<name>` and fill in every part of `template.md`. Line 3 is the one-sentence description that `templates` prints.
3. Show the owner the pattern and one story idea. Wait for his yes.
4. Make the first film with it. Then add that film under Examples and improve the template with what you learned.

If a trend needs a new place, see "Worlds" and the end of `GUIDE.md`.

## Audience rule

- `audience = "manual"` means the program leaves the kids question unanswered. Keep the private upload with it: a video must not be public before the question is answered.
- Cardboodles, and the three Kai videos made in December 2026, are children's cartoons. The correct answer is "Yes, it's made for kids".
- Don't mark a children's video "not made for kids", and don't change the code to do so.
- A Kai video really written for teens or adults can be "not made for kids".

## Current choices

- Daily automatic videos are **off**. Don't run `schedule on`, `live` or `make` unless the owner asks.
- New Kai videos are 3D block films made with a template. See "Making a 3D film".
- Post about one video a day on each channel.
- Length follows the story: 30-59 seconds in total, with the ending. A Kai film can be up to 3 minutes when the owner asks for a longer one.
- Before planning stories, check what is trending on YouTube now, and check that the idea isn't already copied everywhere. Use the topic, never someone's story.
- Every week, write scripts ahead for both channels: 7 days x 3 stand-alone videos each (42 in all), saved in `channels\<channel>\scripts\<first day>\` with a `WEEK.md` list. Copy the format of `2027-01-01`. Writing them doesn't mean filming them: film one only when the owner asks.
- Kai videos are never a continuing story. Each must make sense alone.
- Cartoon scripts may only use places, characters and objects the studio can draw (run `words cardboard`). A story about something it can't show fails the final check.
- Send as much useful information as possible to the owner's Telegram.
- Cardboodles tags and hashtags never use "kid" or "kids" (`skip_words` in its `channel.toml`). This is only about keywords: the audience answer is still "made for kids".
- Endings say "Subscribe to our channel for more videos". Never "tell your parents", and never the channel name.

## Never

- Never open, print, copy or commit `.env`, `client_secrets.json`, or anything in `state\` or `channels\*\state\`. They hold keys and sign-ins. `doctor` shows whether they work.
- Never ask the owner to paste a key, token or password into a chat.
- Never upload, make public or delete a video unless the owner asks for that video.
- Never upload the same video twice. If an upload was interrupted, ask the owner to check YouTube Studio first.
- Never use other creators' videos. Gameplay must be the owner's own recording. `gameplay-1.mp4` in `roblox_yt_automation` looks like someone else's, so don't use it.
- No Roblox logo, Roblox avatars or known characters in videos, thumbnails or channel art.

## Code

| File | Does |
|---|---|
| `studio.py` | Commands |
| `core\run.py` | Order of steps, Telegram approvals, `phone` |
| `core\telegram.py`, `core\youtube.py` | Messages and taps, sign-in and upload |
| `core\story.py`, `core\topics.py`, `core\research.py` | Topics and scripts |
| `core\checks.py`, `core\backlog.py` | Final checks, `BACKLOG.html` |
| `studios\cardboard`, `studios\gameplay`, `studios\blocks` | Filming for each style. `blocks` is the 3D engine and uses the cardboard engine's packages |
| `studios\cardboard\workshop` | The handmade cardboard engine. The default for Cardboodles since 2027-01-01 (`look = "handmade"` in `channel.toml`). A script with `"look": "first"` uses the first engine. Don't edit `studios\cardboard\engine` for it: the 3D block films use those files too |
| `studios\blocks\engine\env` | 3D worlds: surfaces, nature, streets, buildings, furniture, moving parts, finished places |
| `studios\blocks\engine\director` | Turns `story.json` into shots: cast, props, acting, effects, camera, memory between shots |
| `studios\blocks\screenplay.py`, `autosound.py` | Checks the screenplay and gives tips; sound effects from the actions |
| `studios\blocks\soundtrack.py` | Reads the whole story: music, mood light, transitions and big sound hits. Every film has its own theme |
| `studios\blocks\refine.py` | `studio fix` |
| `templates\` | Patterns for 3D films |
| `channels\<channel>\films\` | The source of each 3D film |
| `recipes\*.md` | Kinds of story |
| `channels\<channel>\channel.toml` | Settings for one channel |

Before changing code, say what will change and copy the file. Afterwards run `doctor`. Test without posting: never use a real upload as a test.

## When something fails

- **Taps do nothing:** run `approvals` once. If it prints nothing, no tap reached this PC, so tap again. Telegram keeps taps for 24 hours.
- **"Telegram is already being checked":** another check is running. It's free again when that one ends, even after a crash. Never delete a `.lock` file.
- **"The words and pictures don't match":** the script check, before filming, found something viewers can't see. Fix `scenes.json`. Use `--anyway` only if the owner wants it filmed as it is.
- **YouTube sign-in expired:** the owner runs `login <channel>` again.
- **"Stopped: signed in to ...":** the wrong channel was chosen. Run `login` again. Never bypass this check.
- **Anything else:** run `doctor` and read the error on screen.

## Other folders in `R:\claude_projects`

- `in_this_world`: an old copy of the 3D engine. It's now in this project, so don't use or edit it.
- `cardboard_shorts_automation`: the old version. Don't run it.
- `shorts_studio_website`: home and privacy pages for Google, live at https://nasirul-ahmed.github.io/shorts-studio-site/. Keep them online.
- `roblox_yt_automation`: the owner's separate, older project. Read only.
- New projects go in their own folder under `R:\claude_projects`.
