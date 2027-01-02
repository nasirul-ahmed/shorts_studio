# Roblox-style 3D film, step by step

From an idea to YouTube, without Claude. In this guide the film is called `24_my_story`. Use the next free number and your own name: letters, numbers and `_` only. `.\studio films roblox` lists the films you have.

## Part A. Write the story in ChatGPT

Do "Teach the other AI your project" in [README.md](README.md) first. Then paste these one after another. In each file, copy the text below the line.

| Step | Prompt | You do |
|---|---|---|
| 1 | [1_start.md](prompts/roblox/1_start.md) | Check that its answer is right |
| 2 | [2_ideas.md](prompts/roblox/2_ideas.md) | Choose one idea |
| 3 | [3_script.md](prompts/roblox/3_script.md) | Read the table. Ask for changes until you like it |
| 4 | [4_json.md](prompts/roblox/4_json.md) | Gives you `story.json` |
| 5 | [7_title_and_tags.md](prompts/roblox/7_title_and_tags.md) | Gives you `post.json` |

## Part B. Put the story on your PC

1. Open the command window in the `shorts_studio` folder and type:
   ```
   .\studio new roblox 24_my_story --template _blank
   ```
2. Open `channels\roblox\films\24_my_story`. It has `story.json` and `post.json`.
3. Open `story.json` in Notepad, delete everything, paste ChatGPT's JSON and save.
4. Do the same with `post.json`.

Paste only the JSON, from the first `{` to the last `}`. Don't paste the ``` marks.

## Part C. Let an AI direct it (a good idea, but not needed)

```
.\studio fix roblox 24_my_story
```

An AI compares your story with what the engine really can do. It repairs movement, places, feelings, cameras, music and timing. **The spoken words never change**: the program checks that itself. It prints every change and keeps your old story in `film_work\24_my_story`.

| Which AI | Command | You need |
|---|---|---|
| Claude | `.\studio fix roblox 24_my_story --ai claude` | Claude Code, signed in, or an API key in `.env` |
| A free AI on your PC | `.\studio fix roblox 24_my_story --ai ollama` | [Ollama](https://ollama.com), then once: `ollama pull qwen3:8b` |
| ChatGPT | No command. Use [8_direct_it_better.md](prompts/roblox/8_direct_it_better.md) | ChatGPT |

Without `--ai` it uses Claude if it can, else Ollama. A small AI on your PC makes more mistakes than Claude.

## Part D. Check it with test pictures

```
.\studio look roblox 24_my_story
```

It checks every word, records the voices and draws a few pictures of each shot.

- **It says "The screenplay has mistakes":** copy the message into [5_fix_errors.md](prompts/roblox/5_fix_errors.md) and send it. Paste the new JSON into `story.json` and run `look` again. This is normal. Two or three rounds can happen.
- **It prints the time of each shot and then `Open ...look.jpg`:** the story is accepted. Check the line that says how many seconds it is: **54 or less** for a normal Short, **175 or less** for a long one (up to 3 minutes), because the ending adds 4.5 seconds. The program doesn't stop a film that is too long.
- **It prints a `tip:`:** the film works, but something will look weak, for example nobody runs at "RUN!". `fix` can solve it.
- **It prints a `note:`:** something may be hidden or too close. Look at that shot.

Now open `channels\roblox\film_work\24_my_story\look.jpg` and look carefully. Are heads cut off? Are people inside each other? Is the right feeling on the faces?

If something is wrong, attach `look.jpg` in ChatGPT with [6_check_pictures.md](prompts/roblox/6_check_pictures.md). Trust your own eyes more than its answer. Repeat `look` until you're happy.

## Part E. Make the film

```
.\studio build roblox 24_my_story
```

This is the slow part. Leave the window open. At the end it prints `Finished:` and the place of `final.mp4`.

**Watch `final.mp4` with sound** before the next step. If you change `story.json` after this, run `build` again.

## Part F. Send it to Telegram and YouTube

1. Put it in the ready folder:
   ```
   .\studio ready roblox 24_my_story
   ```
2. Send this one video to your phone:
   ```
   .\studio approve roblox channels\roblox\ready_to_post\24_my_story
   ```
   To send **all** waiting videos, use `.\studio phone`.
3. In Telegram, tap **Post now** or **Reject**. The upload starts within about a minute while the PC is on.
4. It goes to YouTube as **private**. In YouTube Studio, answer the "made for kids" question, then set it to Public or schedule it.

For a cartoon made for children, the right answer is "Yes, it's made for kids".

## All commands together

```
.\studio new roblox 24_my_story --template _blank
.\studio fix roblox 24_my_story
.\studio look roblox 24_my_story
.\studio build roblox 24_my_story
.\studio ready roblox 24_my_story
.\studio approve roblox channels\roblox\ready_to_post\24_my_story
```

## Problems

| You see | Do this |
|---|---|
| `JSONDecodeError` | The JSON is broken or incomplete. Send the message with prompt 5 and ask for the complete file |
| `no person or thing called ...` or `I don't know ...` | The AI invented a word. Prompt 5 |
| `... talks but isn't in the shot` | Prompt 5 |
| `Unknown voice 'none for ...'` | That person needs a `voice` in `cast`. Prompt 5 |
| `That film already exists` | Use another number or name |
| `There is no finished video of the latest version` | You changed `story.json` after filming. Run `build` again |
| `post.json still has text marked CHANGE` | You didn't paste the new `post.json` |
| A black picture or a graphics error | Type `set RENDER_CPU=1`, then try again |
| Anything else | `.\studio doctor` |
