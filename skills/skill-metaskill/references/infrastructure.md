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

For Claude Code and Codex, prefer one source tree. This repo illustrates
the distinction between listing a plugin and loading it:

| Host | Marketplace at repo root | Manifest at plugin root |
| --- | --- | --- |
| Claude Code | `.claude-plugin/marketplace.json` | `.claude-plugin/plugin.json` |
| Codex | `.agents/plugins/marketplace.json` | `.codex-plugin/plugin.json` |

Follow the marketplace entry to the plugin root. Here both point to `./`;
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

## What proves the release works?

Install the artifact into an isolated profile and use it from an unrelated
directory. Check discovery, open a conditional reference, and exercise any
bundled command on disposable inputs. Test each advertised installation mode.
A valid manifest alone doesn't prove the marketplace points to it.

For automated releases, trace a push through the existing workflow before
changing versions:

- Run read-only checks on pull requests. Restrict write access to the release
  job after checks pass on the intended branch.
- Choose one version source. Update the manifests, versioned listings, and
  any package or lockfile that records it together. Verify the resulting
  artifact, not just the source before the bump.
- Compare the tested commit with the branch tip. Skip superseded runs and
  recognize retries of the same release instead of bumping twice. Test the
  first push too: there may be no previous manifest to read.

A plugin version commit, publishing a CLI, and updating a live checkout are
different operations. Report which actually happened.
