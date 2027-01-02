# Make videos without Claude

You can write the story with any AI chat (ChatGPT, Gemini or another), and this project makes the video on your PC.

**The idea in one line:** the other AI writes one text file. This project turns that file into a finished film with characters, voices, music, captions and ending.

```
You + ChatGPT                         This PC
idea -> script -> JSON file    ->     check -> test pictures -> film -> Telegram -> YouTube
```

ChatGPT never sees or controls your PC. You copy its answer into a file, and copy error messages back to it.

## Start here

| I want to make | Read | Files to give the AI | Prompts to paste |
|---|---|---|---|
| A Roblox-style 3D film (Wheres Kai Now) | [1_roblox_video.md](1_roblox_video.md) | [for_ai/roblox](for_ai/roblox) | [prompts/roblox](prompts/roblox) |
| A cardboard cartoon (Cardboodles) | [2_cardboard_video.md](2_cardboard_video.md) | [for_ai/cardboard](for_ai/cardboard) | [prompts/cardboard](prompts/cardboard) |

## Teach the other AI your project (once for each channel)

1. Make a **Project** in ChatGPT, for example "Wheres Kai Now stories". In another AI, use a normal chat.
2. Add the three files from `docs\for_ai\roblox` (or `cardboard`):
   - `1_rules.md`: how the studio works and what makes a good story
   - `2_words.md`: every person, place, thing and action it can use
   - `3_example_...json`: a finished film, to show the format
3. Start a new chat in that Project for each video and paste prompt 1. Without Projects, attach the three files again in each new chat.

Use a separate Project for each channel. The two file formats are different, and mixing them gives errors.

**Give it only these files.** Never upload `.env`, `client_secrets.json` or a `state` folder to any AI. They hold your keys and sign-ins.

## How to open the command window

Open the `shorts_studio` folder in File Explorer, click the address bar, type `cmd` and press Enter. All commands in these guides are typed there.

## Does anything still use Claude?

| Step | Claude? |
|---|---|
| Roblox-style film, from `story.json` to the finished video | No |
| Cardboard: script check before filming, and the check of the finished film | Yes, unless you type `set AI_REVIEW=off` first |
| Voices, music, drawing, Telegram, YouTube | No |
| `make`, `plan` and `write` | Yes. Don't use them for this way of working |

## When the studio gets something new

After a new character, place or action is added, update the files for the AI:

```
venv\Scripts\python docs\update_ai_files.py
```

Then replace the old files in the ChatGPT Project with the new ones. ChatGPT can't add new characters or places by itself. That is work on the program's code.

## To get better stories

- Don't accept the first idea. Ask for 10 and choose one.
- Fix the story in the table (prompt 3), not in the JSON.
- Say exactly what is wrong: "shot 5 repeats shot 4", not "make it better".
- Tell it which of your videos did well, and why you think so.
- After about 20 messages, start a new chat. Long chats forget the rules.
