# SkillCompass

Map your agent skills and spot trigger overlap before your agent picks the wrong one.

Skill packs work because the agent chooses a skill by its description. Install enough skills and two descriptions start describing the same job in the same words. The agent then guesses. SkillCompass inventories every `SKILL.md` you point it at and reports the collisions.

## What it checks

- Every skill found, with its name and description in one map
- Duplicate skill names
- Descriptions too short to route on, or missing a when-to-use trigger
- Pairs of skills whose description keywords overlap by half or more, with the shared words named

## Use

```bash
python skillcompass.py path/to/skills-folder
python skillcompass.py path/to/skills-folder --json
python skillcompass.py path/to/skills-folder --fail-on-overlap
python skillcompass.py path/to/skills-folder --lang ur-roman
```

`--fail-on-overlap` exits 1 when an overlap or duplicate name is found, so CI can gate a growing skill library.

Example:

```text
SkillCompass: 2 skills, 1 findings
- email-writer: Use when the user asks to write email replies to customers quickly.
- mail-helper: Use when the user asks to write email replies to customers politely.
[trigger-overlap] email-writer and mail-helper share 4 trigger keywords: customers, email, replies, write
```

## Honest limits

Keyword overlap is a routing smell, not a proof the agent will mispick. Two skills can share words and still route well if one description names a clear boundary. Use the report to sharpen descriptions, then test with real prompts.

## Development

```bash
python -m unittest -v
```

Stdlib only, Python 3.10 and newer, Windows and Linux.

Built by TechAura, https://techaurah.com. Inspired by the agent skills ecosystem, including obra/superpowers. Original code, not a copy or fork of any skill pack.
