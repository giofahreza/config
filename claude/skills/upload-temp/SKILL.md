---
name: upload-temp
description: Upload user-selected local files to the configured Google Workspace Shared Drive folder using a service account.
---

# Upload to the configured Shared Drive folder

Use this skill when the user asks to upload local files to their configured Google Workspace Shared Drive folder.

## Upload workflow

1. Use only the file or files the user specified. Do not upload whole directories unless the user names the exact files to include.
2. Confirm that `GOOGLE_DRIVE_FOLDER_ID` and `GOOGLE_APPLICATION_CREDENTIALS` are available without printing their values. The credential variable must contain a complete service account JSON object, either raw or JSON-stringified once. Do not ask the user to paste a key into chat.
3. Run this skill's uploader with the requested file paths:

   ```bash
   bash "$CLAUDE_SKILL_DIR/scripts/upload_to_drive.sh" -- "/path/to/file"
   ```

   Add one quoted path argument for each selected file.
4. If the script reports an existing file with the same name, ask whether the user wants a second copy. Pass `--allow-duplicate` only after they confirm. The script never overwrites or deletes an existing file.
5. Report each uploaded filename and the Drive link returned by the API. If an upload fails, report the error and any files that did upload.

Uploads go to the configured folder and inherit its Drive access. Do not change sharing settings or move/delete existing Drive files as part of this workflow.

The uploader checks that the folder is in a Shared Drive and sets `supportsAllDrives` on Drive API calls. If the folder or account is inaccessible, ask the user to check the service account's Shared Drive membership and upload role.

## Configuration

In this setup, `~/.zshrc` sources `~/.zshrc.secret`. Set the variables there; no separate credential JSON file or skill reference file is needed.

The Bash uploader runs on macOS and Linux. It requires Python 3, `curl`, `openssl`, and standard shell utilities; Python is used only through its built-in JSON library, with no third-party packages.

Store the complete service account JSON object as the value, using shell single quotes around it. The variable value itself should start with `{`:

```sh
export GOOGLE_APPLICATION_CREDENTIALS='{"type":"service_account", ...complete JSON object...}'
export GOOGLE_DRIVE_FOLDER_ID='FOLDER_ID'
```

Replace the example placeholders with the full JSON object and folder ID. Do not put a file path in `GOOGLE_APPLICATION_CREDENTIALS`.

Required environment variables:

- `GOOGLE_APPLICATION_CREDENTIALS`: complete service account JSON object, raw or JSON-stringified once. Raw JSON in the shell assignment above is the preferred format. The uploader does not expect a JSON key file path.
- `GOOGLE_DRIVE_FOLDER_ID`: ID of the destination folder inside the Shared Drive.

Treat the JSON value as a secret. Keep it in `~/.zshrc.secret`, which is git-ignored and owner-readable. Never add its contents to this skill, another config file, or chat.
