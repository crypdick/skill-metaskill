# skill-metaskill

An agent skill for writing and reviewing other skills. Start with a real request
and the mistake the agent would make without help. Sometimes the fix is a
better description, a change to an existing skill, or no new skill at all.

## Use it

Point your agent at [SKILL.md](skills/skill-metaskill/SKILL.md) or copy
the self-contained `skills/skill-metaskill/` directory into your skills folder.

Try these requests:

- “Help me design a weekly inbox review. I'm unsure what should carry over.”
- “Turn this runbook into a skill. Match the neighboring skills in this repo.”
- “Why does my release skill run when I only ask for release notes? Review it
  without changing files.”

For plugin layout, CI, releases, and choosing between guidance, tests, and
tool guards, see [Shipping a skill](skills/skill-metaskill/references/infrastructure.md).

## Plugin setup

For a local Codex installation, run from the repository root:

```sh
codex plugin marketplace add "$PWD"
codex plugin add skill-metaskill@skill-metaskill
```

Or load it for one Claude Code session:

```sh
claude --plugin-dir "$PWD"
```

Both plugins use the same skill. No scripts or external services are required.

## Develop and release

From the checkout, install the local Git hook and run the same checks as CI:

```sh
uvx prek==0.6.0 install
uvx prek==0.6.0 run --all-files
```

[Repository checks](prek.toml) lint the tooling, resolve both marketplace
entries, test the standalone skill with its references, and exercise releases
in temporary Git repos. The plugin itself needs no Python or agent hooks.

[Quality](.github/workflows/quality.yml) checks pushes and pull requests.
On a successful push to `main`, the release job uses
[the Claude manifest](.claude-plugin/plugin.json) as the version source.
It keeps the initial version on the first push and otherwise bumps patch
unless the push already raised the version. For an explicit increase, update
both plugin manifests and the Claude marketplace listing together so the
pre-release checks pass.

The job reruns checks and commits `Release X.Y.Z` with a `Source-Commit`
trailer. A superseded run or retry doesn't bump again. This updates the
plugin metadata on `main`; it doesn't publish a package or GitHub Release.
