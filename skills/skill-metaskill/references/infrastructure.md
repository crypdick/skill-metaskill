# Shipping a skill

Trace one request from the source checkout to the files the agent loads.
When several checkouts look alike, compare the remote, branch, and revision
with the deployment. A correct edit in the wrong repo won't change behavior.

## What gets installed?

- **Standalone skill:** Ship `<name>/SKILL.md` and its resources together.
  A link to `../../docs/` can work in the repo and break when someone copies
  just the skill. Resolve bundled commands relative to the skill, not the
  user's working directory.
- **Plugin:** Group skills that ship together under `skills/<name>/`. Keep
  shared hooks and tools at the plugin level. Put a helper inside the skill
  if it must also work standalone. Keep human setup in the repo README.
- **Existing host:** Check discovery before adding packaging. A host scanning
  immediate children of `skills/` won't find `skills/category/name/SKILL.md`.
  Inspect how it reads descriptions, limits content, and grants access.

For Claude Code and Codex, prefer one source tree. In the dual-plugin
layout used by skill-metaskill, listing and loading are separate:

| Host | Marketplace at repo root | Manifest at plugin root |
| --- | --- | --- |
| Claude Code | `.claude-plugin/marketplace.json` | `.claude-plugin/plugin.json` |
| Codex | `.agents/plugins/marketplace.json` | `.codex-plugin/plugin.json` |

Follow the marketplace entry to the plugin root. Both can point to `./`;
a larger application can ship just `./plugin`. Resolve skill paths from
there. Preserve other supported layouts. If hook discovery forces a second
package tree, generate it from one source and fail CI on changed, missing,
or orphaned files. Don't hand-edit both copies.

## Where should a rule run?

- **Skill:** “Keep a caveat when it changes the decision.” This needs context.
  A word match isn't evidence of a bad edit.
- **Repository check:** “Every bundled reference resolves.” Check the shipped
  files with the project's tests or prek and run the same check in CI. This
  catches changes regardless of which tool wrote them.
- **Lifecycle hook:** Use a host event for work that must happen even when no
  skill loads, such as injecting context on session start. Check startup,
  resume, and repeat delivery for duplicate work.
- **Tool guard:** “Don't overwrite protected originals.” Use a pre-tool
  check to block the action. Post-tool feedback can report a side effect
  but can't prevent it.

With `i-insist`, the provider owns the policy, checker, and rule template.
The runner normalizes events and handles human overrides. Put project rules
in `.i-insist/*.toml`; global registrations affect other projects. Edit the
provider source, not an installer-generated copy. Don't turn advice into a
blocking rule or change override policy as part of packaging.

Test the checker on an allowed operation and a denied one. Its JSON result
is `null` or a denial string. Test shell commands separately from structured
file edits: they don't supply the same path evidence. For paired pre/post
checks, handle a missing post event. A hook isn't a sandbox or a rollback.

For example, if a project generates a second plugin tree, a project rule
could point to its own checker:

```toml
# .i-insist/generated-plugin.toml
[[rules]]
id = "plugin/generated-copy"
checker = ["python3", "../tools/protect_generated.py"]
```

Resolve the script relative to the TOML file. For direct edits, check
`file_write` and `file_edit` events against the generated directory using the
absolute `paths`. Name the source and regeneration command in the denial.
Don't parse a patch fragment as a complete Markdown file. Keep the CI drift
check: a shell command may have no explicit paths. A shared source tree
needs neither this rule nor a sync script.

## What proves the release works?

Install the artifact into an isolated profile and use it from an unrelated
directory. Check discovery, open a conditional reference, and exercise any
bundled command on disposable inputs. Test each advertised installation mode.
A valid manifest alone doesn't prove the marketplace points to it.

For automated releases, trace a push through the existing workflow before
changing versions. A common GitHub Actions setup for a skill-only plugin:

1. Run the same checks locally and on pushes and pull requests. For example,
   use `prek run --all-files` for file hygiene, package checks, and tests.
   Pin action revisions. Give the quality job read-only access.
2. Gate a separate release job on quality and a push to `main`. Give only
   that job permission to write contents. Serialize by ref. Compare the
   tested SHA to the latest branch tip and skip superseded runs.
3. Choose one version source. For a plugin without a language package, use
   the Claude plugin manifest. On first push keep its declared version.
   Otherwise compare with the previous branch tip: preserve an explicit
   increase, bump patch if unchanged, and reject decreases.
4. Synchronize versioned listings and manifests. Include the package version
   and lockfile only when they belong to the release. Run the checks again
   on the prepared files, stage just those files, and push without force.
5. Record the source SHA in the release commit. Exercise first push,
   ordinary patch, manual bump, retry, and stale push in disposable Git
   histories. A retry must not publish another version.

A plugin version commit, publishing a CLI, and updating a live checkout are
different operations. Report which actually happened.
