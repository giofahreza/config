---
name: work-do
description: >-
  Implement and validate requirements from a supplied work-breakdown result or
  populated Markdown requirements file, using Codex's persistent goal workflow
  to iterate on implementation and failures. Do not start without a requirement
  document.
---

# Work do

Implement the requirements in the supplied reference and keep working through implementation, validation, and fixes using Codex's persistent goal workflow. Use this skill only when the user supplies a requirement document or clearly points to a `work-breakdown` result in the current conversation.

## Require a source of requirements

Read `$ARGUMENTS` as the reference Markdown path and any additional constraints.

- Accept a populated Markdown requirements file written by the user, or the immediately relevant `work-breakdown` result from the current conversation. When that result names a saved file, verify and read that file.
- If the user clearly points to a complete breakdown in the conversation but it has no saved file, the breakdown itself may serve as the reference. Do not infer this from unrelated conversation history.
- Do not choose an arbitrary repository document, Jira ticket, branch name, or code behavior as the requirement source. If no requirement document is supplied, stop before creating a goal, editing code, or running tests; ask for the file/result or offer to run `work-breakdown` first.
- If the reference is missing, unreadable, empty, has no actionable requirements, or is ambiguous about the target scope, stop and ask for the needed information. Do not start implementation on assumptions.
- Preserve source conflicts and unresolved questions from the breakdown. Implement requirements that are clear and independent; pause before making a decision that depends on disputed or incomplete requirements.

## Start or continue the goal

Before editing code, inspect whether this session already has an active goal. If it is for the same requirement reference, continue it. If an unrelated goal is active and the available goal controls cannot safely keep both, ask before replacing or clearing it.

Create one bounded Codex goal for the reference, with an objective equivalent to:

> Implement every actionable, undisputed requirement in `<reference-file-or-breakdown>`, following the repository's instructions and keeping changes in scope. Validate each requirement with appropriate tests or other observable checks, fix failures, and repeat until the requirements and checks pass. Pause and report if a source conflict, missing information, or unavailable environment prevents safe completion.

Use Codex's native persistent goal controls. In the CLI, the user-facing command is `/goal <objective>`; when a goal-management tool is available, use it to start or continue the goal. Do not run `goal` as a shell command or claim a goal is active unless the native goal control confirms it. If the feature is unavailable, stop and explain that the user can enable `features.goals` in Codex configuration or run `codex features enable goals`.

See [Codex: Follow a goal](https://learn.chatgpt.com/use-cases/follow-goals) for the native goal workflow.

## Implement and verify

- Follow the repository's `AGENTS.md`, `CLAUDE.md`, and relevant local conventions, plus any applicable implementation skills. Keep changes focused on the supplied requirements.
- Map each requirement to the behavior, implementation, and an appropriate validation check. Add or update tests when they are the right way to verify the behavior. Use manual checks when the requirement depends on running the app, UI, API, or another real workflow.
- Run the relevant checks, inspect failures, fix the cause, and repeat. Do not weaken or remove checks just to make them pass. Review the final changes for regressions and issues the checks do not cover.
- Keep the reference Markdown as the source of truth. Do not rewrite or discard its requirements while implementing; ask before changing it if the scope itself needs revision.
- Maintain concise goal progress with completed requirement IDs, changed areas, validation performed, and any remaining blockers.

## Completion

Complete the goal only when every actionable requirement is implemented and its relevant checks pass. If a requirement cannot be completed or verified, pause the goal and report exactly what remains, why it is blocked, and what input or environment is needed. Report results per requirement with evidence and list the validation commands or manual checks performed. Do not promise that software is entirely free of bugs; state what was checked and any limits on that evidence.
