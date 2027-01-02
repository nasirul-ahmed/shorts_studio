# Prompt 7: make post.json (title, description, tags)

Only Roblox-style films need this. Cardboard films have it in `scenes.json` already.

---

Write `post.json` for this film in this form:

```json
{
 "template": "own story",
 "title": "Under 60 characters, true to the story, one emoji #shorts",
 "description": "One or two honest sentences that don't give away the twist.\n\nAn original animated story.\n\n#Animation #Story #Shorts",
 "tags": ["animated story", "3d animation", "story shorts", "and 5 more that fit this story"],
 "made_for_kids": true
}
```

- First give me 5 titles and say which is strongest. Then write the file with that one.
- `made_for_kids`: `true` for a cartoon for children under 13, with young characters, simple language and child-like themes. `false` only if it is really for teens or adults. If you aren't sure, `true`. Tell me the reason outside the code block.
- Don't say that it was made in Roblox or by Roblox.
