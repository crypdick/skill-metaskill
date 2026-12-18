# skill-metaskill

An agent skill for writing and reviewing other skills. Start with a real request
and the mistake the agent would make without help. Sometimes the fix is a
better description, a change to an existing skill, or no new skill at all.

## Use it

Give your agent [SKILL.md](skills/skill-metaskill/SKILL.md) directly or copy
the self-contained `skills/skill-metaskill/` directory into your skills folder.

Try these requests:

- “Help me design a weekly inbox review. I'm unsure what should carry over.”
- “Turn this runbook into a skill. Match the neighboring skills in this repo.”
- “Why does my release skill run when I only ask for release notes? Review it
  without changing files.”

## Local plugin setup

From the repository root, install in Codex:

```sh
codex plugin marketplace add "$PWD"
codex plugin add skill-metaskill@skill-metaskill
```

Or load it for one Claude Code session:

```sh
claude --plugin-dir "$PWD"
```

Both plugins use the same skill. No scripts or external services are required.
