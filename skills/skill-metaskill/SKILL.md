---
name: skill-metaskill
description: Agent skill authoring and packaging. Use to design, write, review, or simplify SKILL.md files, diagnose skill triggers, or check plugin layout, hooks, and releases for agent skills.
---

# Authoring agent skills

Start with a request the skill should handle. What would a capable agent get
wrong without it? Write the guidance that changes that decision.

For a review, report findings without editing. For a design discussion, work
through the open choices. When asked to implement, make the change and verify
it. Writing a skill doesn't mean running the workflow it describes.

## Shape the skill

Read the user's examples, the nearest skills, and the tools or files they
operate on. When matching an author's style, look at what they cut or corrected
in recent edits. Don't count generated copies as independent examples.

Treat a rough sketch as design input. Offer your best reading of the desired
outcome and ask about the missing fact that would most change it. “Should the
evening review suggest tomorrow's tasks or create them?” is more useful than a
questionnaire. Work out where state belongs and what counts as success when
those choices matter. Skip questions the request or project already answers.

Prefer fixing the skill that made the wrong decision. A one-off workaround
doesn't need a permanent rule. Give a workflow its own skill when users ask
for it independently or it needs different context or authority. Unattended
intake and interactive relationship reviews can share note rules without
sharing a conversation. For a variant, check the target system's vocabulary
and operations. Flag missing capabilities rather than inventing commands.

For plugin packaging, hook choices, CI, releases, or a skill that doesn't
show up after installation, read [Shipping a skill](references/infrastructure.md).

## Write for the next decision

Edit the source the project ships, not an installed copy. For a portable
skill, start `<name>/SKILL.md` with YAML frontmatter between `---` lines.
Match `name` to the directory (lowercase letters and digits, single hyphens
between words, up to 64 characters). Describe the task in the user's words.
Prefer a single-line `description` for readers that only scan that line.
Preserve supported metadata and invocation settings on edits.

If the wrong skill loads, compare descriptions before rewriting the body.
“Draft release notes” and “Publish a release” belong in different descriptions
when separate skills own those actions. If the right skill loads but publishes
a draft, fix the action boundary in its instructions.

Lead with the result and what to preserve. Use short, direct prose and headings
that name the work. Give criteria where judgment matters. Prescribe an order
when reversing it would break something. For example:

- Instead of “Be careful with reminders,” say “This update replaces
  the whole list. Read it first and retain unrelated reminders.”
- Instead of “Always ask before writing,” say “During coaching,
  propose changes. Apply an explicit edit request without asking twice.”

Keep rules shared by all paths in `SKILL.md`. Link conditional detail where
the agent chooses a path and say when to read it. Keep one owner for each
rule. Use scripts for repeated mechanical work and assets for material copied
into the result. Keep a simple skill in one file.

When simplifying, cut repeated triggers, generic advice, and steps the tool
already enforces. Keep exceptions that change the answer, especially what
partial evidence proves, what a write replaces, and how to tell it succeeded.
Fix the faulty instruction rather than appending a contradictory warning.

## Check the result

Read just the name and description alongside the closest alternative. Try a
real request and a near miss. Then follow the selected instructions with
representative inputs. Change one fact that should change the outcome: a
queued export isn't a completed export. Check what the agent would say, write,
or leave alone. For a regression, replay the original failure.

Run the project's relevant checks. Verify commands against the actual tool.
Check what the loader exposes, including the description, and resolve links
from the installed layout. Test changed helpers on disposable inputs from
outside the checkout. Distinguish a walkthrough from an executed test.

Lead a review with the request that breaks, the instruction or missing context
responsible, and the smallest fix. Cite the location. For edits, summarize
what changed, what you verified, and any behavior still untested.
