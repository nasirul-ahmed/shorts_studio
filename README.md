# Shorts Studio

Makes vertical Shorts for several YouTube channels from one program: topic, story, scenes, voices, music, film, checks, your approval, upload.

| Channel | Style | What you do |
|---|---|---|
| `cardboard_kids` | Cardboard cartoons for children aged 3-7 | Tap **Post now** |
| `roblox` | Funny stories over your own Roblox gameplay | Record gameplay, tap **Post now** |

**How to type commands:** open the `shorts_studio` folder in File Explorer, click the address bar, type `cmd` and press Enter. Commands start with `.\studio`. Typing `.\studio` alone opens a menu.

---

## Part 1. Install (once)

1. Install these if you don't have them: Python 3.12 or newer, Node 22 LTS, Google Chrome, Claude Code (open it once and sign in).
2. Double-click `setup.bat`. It reuses the models, Google project, and Telegram connection from `cardboard_shorts_automation`.
3. Read the checklist at the end. Everything under **Shared** should say OK. The channels still need YouTube, which is next.

Run `.\studio doctor` whenever you want to see the checklist again.

**If Telegram says FIX:** message @BotFather, send `/newbot`, copy the token, then run `.\studio telegram`.

## Part 2. Google project (once, for all channels)

Skip this if `client_secrets.json` is already in this folder.

1. In console.cloud.google.com, create a project. Enable **YouTube Data API v3** and **YouTube Analytics API**.
2. Open **Google Auth Platform**, choose **External**, and add your Gmail under **Audience > Test users**.
3. Go to **Clients > Create client > Desktop app**, download the JSON, and save it in this folder as `client_secrets.json`.
4. On the **Audience** page click **Publish app**. While it says Testing, every sign-in expires after 7 days.

One project serves all your channels, up to 100 uploads a day.

---

## Part 3. Cardboard channel, step by step

1. **Create the YouTube channel.** Open youtube.com/channel_switcher, click **Create a channel** and name it.
2. **Name it here too.** Open `channels\cardboard_kids\channel.toml` and change `name`.
3. **Connect it.**
   ```
   .\studio login cardboard_kids
   ```
   Choose **Cardboodles**, not Wheres Kai Now, and tick every box. The program shows the channel's name: answer `y` only if it's right.
4. **Post the finished videos** (the first two were uploaded to the old Robox channel before, so make sure they are gone from there):
   ```
   .\studio upload cardboard_kids channels\cardboard_kids\ready_to_post\01_Magical_Chocolate_Factory --privacy private
   .\studio upload cardboard_kids channels\cardboard_kids\ready_to_post\02_The_Dragons_Silly_Hiccups --privacy private
   ```
   Check them in YouTube Studio, then set them to Public there.
5. **Plan the first story** (7 daily parts), and read it:
   ```
   .\studio plan cardboard_kids
   ```
   Don't like it? Run it again with your own idea: `.\studio plan cardboard_kids --idea "a snowman who loves the beach"`
6. **Make part 1.**
   ```
   .\studio make cardboard_kids
   ```
   It lands in `channels\cardboard_kids\ready_to_post`. Watch it with sound.
7. **Happy? Go live.**
   ```
   .\studio live cardboard_kids
   ```
   From now on each new video comes to Telegram first and is posted when you tap **Post now**.

### The handmade look (the default)

There are two cardboard engines. Cardboodles uses the handmade one, because `channels\cardboard_kids\channel.toml` says `look = "handmade"`. It has layered cardboard characters with real poses, 20 places, soft studio light and its own sounds.

```
.\studio words cardboard                                     everything a script can use
.\studio look cardboard_kids <script folder>                 test pictures, saved as look.jpg
.\studio film cardboard_kids <script folder>                 film it
```

New scripts are written for this look, and scripts that don't name a look are filmed with it. Remove that line to go back to the first engine, or write `"look": "first"` in one script to film only that one the old way. The guide is `studios\cardboard\workshop\GUIDE.md`.

## Part 4. Roblox channel, step by step

1. **Connect Wheres Kai Now.**
   ```
   .\studio login roblox
   ```
   Choose **Wheres Kai Now** and check the name before answering `y`.
2. **Record gameplay with OBS.**
   - Settings > Video: Base and Output 1920x1080, 30 or 60 FPS.
   - Settings > Output: Recording Format `mp4` (or `mkv`).
   - Sources: add **Game Capture** and pick Roblox.
   - In Roblox, close the chat and the player list, so other people's names aren't in your video.
   - Play one game for 10-20 minutes. Falling, failing and near misses make the best jokes.
3. **Put the file in** `channels\roblox\recordings`. A name like `lava obby.mp4` helps the writer.
4. **See how much you have:** `.\studio doctor` shows the unused minutes. Expect roughly one video for each minute.
5. **Optional idea:** write one in `channels\roblox\ideas.txt`, naming the game.
6. **Plan the story:** `.\studio plan roblox`
7. **Make part 1:** `.\studio make roblox`. Claude looks at pictures from your recording and writes lines that match what's on screen. Moments already used are never used again.
8. **Happy? Go live:** `.\studio live roblox`

Rules for this channel:
- **Only your own recordings.** Other people's videos can get the channel a copyright strike, and may show their faces.
- Keep the Roblox logo off thumbnails and channel art.
- The game's own sound is muted, because music in games can cause copyright claims. Change `game_sound` in `channel.toml` if you're sure.
- Each video is marked made for kids or not, judged by its content. Telegram shows the answer. If it's wrong, reject the video. With `audience = "manual"` in `channel.toml`, the studio doesn't answer: it uploads as **private**, and you answer the question in YouTube Studio before setting the video to Public.

---

## Part 4B. 3D Roblox-style films (Wheres Kai Now)

These are the "In this world" videos, and any other trend. Nothing is recorded in Roblox.

**The easy way:** open this folder in `cmd`, type `claude`, and say what you want:
> Make a 3D film: in this world, your salary floats above your head.

It shows you the script first, then test pictures, then makes the video.

**The three layers**

| Layer | Where | Changes |
|---|---|---|
| Engine: characters, places, voices, music, ending | `studios\blocks` | Rarely |
| Template: the pattern of one trend | `templates\` | One new folder for a new trend |
| Film: one story | `channels\roblox\films\` | Every video |

**By hand**

| Step | Command |
|---|---|
| See the templates | `.\studio templates` |
| See the ready-made places | `.\studio places`, or `.\studio places city,school --at night`. Pictures go to `studios\blocks\places` |
| Start | `.\studio new roblox 04_salary --template in_this_world` |
| See everything a story can use | `.\studio words`, or `.\studio words castle` for one place |
| Write | Edit `story.json` (the screenplay) and `post.json` in `channels\roblox\films\04_salary` |
| Voices and timing | `.\studio voices roblox 04_salary` |
| See the characters from six sides | `.\studio characters`, or `.\studio characters kai,hazel`. Pictures go to `studios\blocks\characters` |
| Let an AI repair the directing, never the words | `.\studio fix roblox 04_salary`, with `--ai claude` or `--ai ollama` |
| Test pictures | `.\studio look roblox 04_salary`, then open `channels\roblox\film_work\04_salary\look.jpg` |
| Make it (slow) | `.\studio build roblox 04_salary` |
| Only the sound changed | `.\studio sound roblox 04_salary` |
| Put it in `ready_to_post` | `.\studio ready roblox 04_salary` |
| Send to Telegram | `.\studio phone` |

If you get a black picture or a graphics error, type `set RENDER_CPU=1` and try again.

---

## Part 5. Make it automatic

When both channels have made a video you're happy with:
```
.\studio schedule on
```
- Cardboard starts at 15:00 and Roblox at 18:00. Change `make_at` in each `channel.toml`, then run the command again.
- The PC must be on (or asleep and plugged in) and you must be signed in to Windows. A missed video is made when the PC is next on.
- If the first film is still running, the second waits.
- Telegram buttons and commands are checked every minute.

Stop everything with `.\studio schedule off`. Stop posting for one channel with `.\studio pause roblox`.

If you ever turned on the old project's schedule, run `schedule.bat off` in `cardboard_shorts_automation`.

### Who decides what gets posted
Set `approval` in `channel.toml`:

| Value | What happens |
|---|---|
| `ask` | Waits for your tap. Start with this |
| `veto` | Posts after `veto_hours` unless you tap Reject |
| `auto` | Posts at once and tells you |

If Telegram can't be reached, `ask` and `veto` post nothing.

### Your routine
- **Daily, 2 minutes:** watch each video in Telegram with sound, then tap.
- **Weekly, 15 minutes:** look in `needs_review`, add ideas, record new gameplay.
- **Monthly:** back up the project folder. Never share `.env`, `client_secrets.json` or any `state` folder.

---

## Where videos go, and what's uploaded

| Videos for | Folder |
|---|---|
| Cardboard channel | `channels\cardboard_kids\ready_to_post` |
| Wheres Kai Now | `channels\roblox\ready_to_post` |

Every new video lands in its own channel's folder by itself. Rejected or faulty ones go to `needs_review` beside it.

**Open `BACKLOG.html`** to see every video and whether it's uploaded. It updates itself after each film, upload or Telegram answer. `.\studio backlog` refreshes it.

- **You uploaded one by hand?** `.\studio posted roblox "channels\roblox\ready_to_post\<folder>" <YouTube link>`
- **Get a finished video in Telegram with the buttons** (for videos made by hand): `.\studio approve roblox "channels\roblox\ready_to_post\<folder>"`
- **Send all waiting videos to Telegram at once:** double-click `telegram_now.bat`. It checks for your taps every 30 seconds until all are answered.
- **Ask from your phone:** send the bot `/pending`, `/send`, `/uploaded`, `/review` or `/help`. It answers within about a minute while the PC is on and you're signed in. `/send` gives you the videos with the buttons; nothing is uploaded until you tap **Post now**.
- **Let Claude Code do it:** open this folder in `cmd`, type `claude`, and ask in plain words. It reads `CLAUDE.md` for the rules.
- **Only check Telegram answers, without making daily videos:** `.\studio schedule approvals`

---

## How it works

```
Topic  ->  Story  ->  Scenes  ->  Film
```
Every video has a folder in `channels\<channel>\runs` with one file for each step:

| File | Step | Claude? |
|---|---|---|
| `topic.json` | Best of your ideas, YouTube trends, your best videos and the calendar | No |
| `story.json` | The seven-part plan | Once per story |
| `scenes.json` | Today's script, shot by shot | Once per video |
| `timeline.json`, `mix.wav`, `video.mp4` | Voices, timing, music, film | No |
| `sheet.jpg` | 15 frames for the final check | Once per video |

**Fix one scene yourself:** `.\studio write cardboard_kids` stops after the script. Edit `scenes.json`, then `.\studio film cardboard_kids <that folder>`. Filming again never asks Claude for a new script, but Claude checks that the words match the pictures first.

**Film a whole week of Cardboodles scripts:** `.\studio batch cardboard_kids channels\cardboard_kids\scripts\2027-01-01`. It skips videos already filmed and scripts with problems, and tells you in Telegram at the end. Add `--count 3` to make only three.

## Change things

| To change | Edit |
|---|---|
| Name, times, approval, tags, voice | `channels\<channel>\channel.toml` |
| What stories are about | `channels\<channel>\ideas.txt` |
| What it looks up on YouTube | `channels\<channel>\trend_searches.txt` |
| Festivals and special days | `calendar.toml` (add next year's dates each December) |
| The kind of story | `recipes\*.md`, plain English |
| One video at a time instead of 7 parts | `recipe = "single_cartoon"` or `recipe = "one_life"` in `channel.toml` |
| The cardboard closing words | `studios\cardboard\outro.json`, then `.\studio outro` |
| The Roblox closing words | `CARD` in `studios\gameplay\studio.py` |
| Cardboard places, characters, actions | `studios\cardboard\studio.py` and `engine\player.js` |
| The same for the handmade look | `studios\cardboard\workshop`, see its `GUIDE.md` |
| Roblox effects and captions | `studios\gameplay\studio.py` |

### Add a third channel
Copy a folder in `channels`, delete its `state`, `runs`, `ready_to_post`, `needs_review` and `recordings` folders, and edit `channel.toml`. Then run `.\studio login <new folder name>` and `.\studio schedule on`.

## When something goes wrong

| You see | Do this |
|---|---|
| No video today | Read `channels\<channel>\state\log.txt` from the bottom |
| "Claude Code couldn't answer" | Open Claude Code, check you're signed in and within your limit |
| "isn't signed in to YouTube" or `invalid_grant` | `.\studio login <channel>`. If it happens weekly, publish the Google app (Part 2, step 4) |
| "belongs to ..." | The sign-in is for another channel. Run `.\studio login <channel>` and pick the right one |
| "no unused gameplay left" | Add a recording |
| "Another film is still being made" | Wait. The next film starts when it ends, even after a crash |
| "The words and pictures don't match" | Fix that shot in `scenes.json`, or add `--anyway` to film it as it is |
| Cardboard filming is slow | The log's `Graphics:` line should name your graphics card, not SwiftShader |
| Many videos held back | Open `problems.txt` in `needs_review` |

## Licences
Voices: Kokoro (Apache 2.0). Instruments: GeneralUser GS (free for commercial music). Font: Chango (SIL Open Font License). Tunes are composed for each video.
