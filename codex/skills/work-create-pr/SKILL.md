---
name: work-create-pr
description: Prepare completed work on a new branch, commit and push scoped changes, and open a GitHub pull request. Attach real screenshots when the changes affect the UI. Use when asked to package repository work into a new PR.
---

# Create a pull request

Package completed repository work into a new, reviewable pull request. Keep the change within the user's existing scope. Do not implement extra product work as part of PR preparation.

## Inspect the repository and preserve work

1. Confirm the repository root and read applicable repository instructions and contribution guidance, including `AGENTS.md`, `CLAUDE.md`, and any PR template that applies.
2. Inspect the current branch, remotes, worktree status, staged and unstaged diffs, and relevant untracked files. Separate the requested work from unrelated local changes. Never use `git reset --hard`, `git clean`, or a force push to make the workflow easier.
3. Determine the base branch from the user's instruction first. Otherwise use the repository's configured default branch, such as the remote `HEAD` target. Fetch the base branch when possible so the new branch starts from its current remote tip.
4. Choose a new branch name by inspecting existing local and remote branch names and following the repository's established prefix, separator, and ticket convention. Use a short description of the work; include an issue or ticket identifier only when the user provided one or the repository consistently uses it. Check that the name is unused.

Protect all existing work while moving to the base branch. If the requested changes are uncommitted, a named stash including untracked files may be used; apply that exact stash on the new branch and confirm the files were restored before staging. Leave unrelated restored changes out of the commit. If relevant work exists in commits on another branch, transfer only the relevant commits onto the new branch. Do not silently include unrelated commits or discard work. If the required commits cannot be separated confidently, ask the user before changing branch history.

## Commit and push only the requested work

Create the new branch from the selected base, restore or transfer the requested changes, and inspect the resulting diff. Stage explicit paths for the completed work rather than using `git add -A` when other work is present. Review the staged diff and status to confirm the commit contains only intended files; keep planning documents and unrelated local files out unless requested. Follow the repository's commit message style.

Commit the scoped changes, then push the new branch with upstream tracking. Do not amend or force-push an existing published branch. If there are no meaningful changes to commit, do not create an empty commit or PR.

## Use GitHub CLI with the configured fallback

Before relying on GitHub CLI access, try the plain `gh` command first against the current repository, for example with `gh repo view`. If `gh` is unauthenticated or lacks access to the repository, retry with the configured `gh-nikel` command. When `gh-nikel` is a zsh function, invoke it through a login shell, for example:

```sh
zsh -lic 'gh-nikel repo view --json nameWithOwner,defaultBranchRef'
```

Once one CLI profile has access, use that same profile for PR creation, attachment, and verification. Do not expose authentication tokens. Do not treat unrelated network, command, or repository errors as proof that a different profile is needed.

Create the PR against the selected base branch. Follow a repository PR template when present. Write a concise title and description covering the user-visible change, relevant issue references, and verification that actually occurred. Never claim tests, manual checks, or screenshots that were not completed. Check whether a PR already exists for the branch before creating one; avoid duplicates.

## Attach screenshots for UI changes

Decide from the scoped diff whether the work changes a user-facing screen or interaction. For backend-only, documentation-only, or other changes without a UI change, do not attach screenshots.

For UI changes, use genuine screenshots from the completed manual or visual validation, or screenshots supplied by the user. Confirm each local file exists and use its full path. Do not attach unrelated or synthetic images. If screenshots are required but none are available, continue independent commit and push work, then ask for the files or for authorization to open the PR without them.

Use the native GitHub CLI `--attach` option once the PR exists. Add one flag per image and include concise, accurate alt text after `#`:

```sh
gh pr edit <PR> \
  --attach "/absolute/path/first.png#What this screenshot shows" \
  --attach "/absolute/path/second.png#What this screenshot shows"
```

Use the equivalent `gh-nikel` invocation through `zsh -lic` when the plain `gh` profile has no repository access. Do not substitute ordinary links or external file previews for GitHub attachments.

Before attaching, read the current PR body. If it contains old screenshot embeds or screenshot links, preserve the summary and other useful content while removing only those stale screenshot lines. Update the body with `--body-file`, then attach the new files. Do not remove unrelated links or replace the description with an incomplete body. For a newly created PR with no old screenshot links, `--attach` can append the images directly.

Verify the saved body with:

```sh
gh pr view <PR> --json body
```

Confirm each requested screenshot is present as inline Markdown image syntax, `![description](GitHub image URL)`, and that stale screenshot links are gone. If attachment or verification fails, report the exact failure and do not claim the images were attached.

## Report completion

Give the user the branch name, commit, pushed status, PR URL, and validation status. Mention any relevant local files that were intentionally kept out of the commit or any operation that could not be completed.
