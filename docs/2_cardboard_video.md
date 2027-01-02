# Cardboard cartoon, step by step

From an idea to YouTube, without Claude. In this guide the story is called `umbrella_cries`. Use your own name: letters, numbers and `_` only.

## Part A. Write the story in ChatGPT

Do "Teach the other AI your project" in [README.md](README.md) first, with the files from `docs\for_ai\cardboard`. Then paste these one after another. In each file, copy the text below the line.

| Step | Prompt | You do |
|---|---|---|
| 1 | [1_start.md](prompts/cardboard/1_start.md) | Check that its answer is right |
| 2 | [2_ideas.md](prompts/cardboard/2_ideas.md) | Choose one idea |
| 3 | [3_script.md](prompts/cardboard/3_script.md) | Read the table. Ask for changes until you like it |
| 4 | [4_json.md](prompts/cardboard/4_json.md) | Gives you `scenes.json`, with the title, description and tags inside |

## Part B. Put the story on your PC

1. In File Explorer, open `channels\cardboard_kids\scripts`. Make a folder `my_stories`, and inside it a folder `umbrella_cries`.
2. In that folder, make a file called `scenes.json`: open Notepad, paste ChatGPT's JSON, choose **Save as**, set "Save as type" to **All files**, and type `scenes.json`.

Paste only the JSON, from the first `{` to the last `}`. Don't paste the ``` marks.

## Part C. Check it with test pictures

Open the command window in the `shorts_studio` folder and type:

```
.\studio look cardboard_kids channels\cardboard_kids\scripts\my_stories\umbrella_cries
```

- **Lines starting with `fix:`** are mistakes. Copy them into [5_fix_errors.md](prompts/cardboard/5_fix_errors.md) and send it. Paste the new JSON, save, and run `look` again.
- **Lines starting with `note:`** say what may look wrong, such as a hidden face.
- **No `fix:` lines:** it prints the length and saves `look.jpg` in the same folder.

Open `look.jpg` and look carefully. If something is wrong, attach it in ChatGPT with [6_check_pictures.md](prompts/cardboard/6_check_pictures.md). Trust your own eyes more than its answer.

## Part D. Make the film

Turn off the two Claude checks for this window, then film:

```
set AI_REVIEW=off
.\studio film cardboard_kids channels\cardboard_kids\scripts\my_stories\umbrella_cries
```

(In PowerShell the first line is `$env:AI_REVIEW="off"`.) It's only for this window. Closing the window turns the checks on again.

**With the checks off, you are the checker.** The program still checks length, size, black or frozen pictures and loudness, but nobody checks whether the story makes sense or is right for small children.

A good film goes to `channels\cardboard_kids\ready_to_post`. A film with a problem goes to `needs_review`, with the reason in `problems.txt`. You also get a short message in Telegram, without the video.

**Watch `video.mp4` with sound** before the next step.

To film all stories in `my_stories`, one after another:

```
.\studio batch cardboard_kids channels\cardboard_kids\scripts\my_stories
```

## Part E. Send it to Telegram and YouTube

1. Find the new folder in `channels\cardboard_kids\ready_to_post`. Its name starts with the date. Send this one video to your phone:
   ```
   .\studio approve cardboard_kids channels\cardboard_kids\ready_to_post\FOLDER_NAME
   ```
   To send **all** waiting videos, use `.\studio phone`.
2. In Telegram, tap **Post now** or **Reject**. The upload starts within about a minute while the PC is on.
3. It goes to YouTube as **private**. In YouTube Studio answer **"Yes, it's made for kids"**, then set it to Public or schedule it.

## Problems

| You see | Do this |
|---|---|
| `JSONDecodeError` | The JSON is broken or incomplete. Send the message with prompt 5 and ask for the complete file |
| `unknown ...` | The AI invented a word. Prompt 5 |
| `not suitable: ...` | That word isn't allowed in a children's cartoon. Prompt 5 |
| `shots add up to ...` or `... spoken words` | Too long or too short. Prompt 5 |
| `give the script's folder` | The path is wrong, or the file is called `scenes.json.txt`. Turn on "File name extensions" in File Explorer to see it |
| `Claude Code couldn't answer` | You didn't type `set AI_REVIEW=off` in this window |
| "Another film is still being made" | Wait. The next film starts when it ends |
| Anything else | `.\studio doctor` |
