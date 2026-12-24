---
name: gh-pr-attach-image
description: Attach local screenshots or images to GitHub pull request descriptions as inline images with `gh pr edit --attach`. Use when asked to add, embed, upload, or replace screenshots in a PR description.
---

# Attach images to a GitHub pull request

Use GitHub CLI's native `--attach` option. It uploads the image to GitHub and adds a Markdown image embed to the PR description. Do not use an ordinary Markdown link or a Google Drive preview URL when the user asks for an inline image.

## Choose the PR and CLI profile

- Use the PR number or URL from the user. If they did not provide one, identify the PR for the current branch with `gh pr view`.
- For repositories owned by `impact-credit-solutions`, use the configured `gh-nikel` function from `~/.zshrc`. It is a zsh function, so invoke it through `zsh -ic 'gh-nikel ...'` when the shell does not load `.zshrc`. Use plain `gh` for other owners.
- Do not print or expose authentication tokens.

## Attach images

Pass each local image with `--attach`; repeat the flag for multiple images. Add useful alt text after `#`:

```sh
gh pr edit <PR> \
  --attach "/absolute/path/first.png#Short description" \
  --attach "/absolute/path/second.png#Short description"
```

When no body option is supplied, `gh pr edit` preserves the existing description and appends the image embeds. The CLI supports up to 50 attachments in one command.

For `impact-credit-solutions`, use the configured profile, for example:

```sh
zsh -ic 'gh-nikel pr edit 907 --attach "/tmp/screenshot.png#Success screen"'
```

## Replace old image links or place images in a specific section

`--attach` alone appends embeds; it does not remove existing Drive links. If the user asks to replace links or control image placement:

1. Read the current body with `gh pr view <PR> --json body --jq .body` and preserve its other content.
2. In a body file, replace the old image-link lines with local image references in the desired position, such as `![Success screen](./screenshot.png)`.
3. Run `gh pr edit <PR> --body-file <body-file> --attach "/path/to/screenshot.png#Success screen"` for each referenced image. Keep the body file and images together when using `./filename` references. The CLI rewrites references for attached files to GitHub-hosted image URLs.

Do not replace the description with an incomplete body. Keep its summary, verification, and other relevant sections.

## Verify

Read the saved body with `gh pr view <PR> --json body --jq .body`. Confirm each screenshot uses image syntax (`![alt](...)`) and a GitHub attachment URL, and that stale image links requested for replacement are gone. If available, open the PR to confirm the images render inline.

If the installed CLI lacks `--attach` or the upload fails, do not silently substitute Drive or ordinary file links. Report the failure and continue only with a supported GitHub attachment path.
