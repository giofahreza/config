# Strix assessment instructions

`instruction.txt` is a reusable prompt for a Strix security assessment. It asks Strix to examine destructive impact, validate findings with reversible actions, require approval before destructive steps, and report evidence, severity, business impact, and remediation.

## Use it

Create an isolated, disposable copy of the project you are authorized to assess. Use synthetic data and keep the target disconnected from production and external systems. Strix mounts local directory targets writable in its sandbox, so do not point it at your working copy.

Run Strix with the copy as its target and this file as the additional instruction:

```sh
strix \
  --target /path/to/disposable-project-copy \
  --instruction-file "$HOME/config/strix/instruction.txt"
```

Review Strix's findings and confirm any proposed destructive action before allowing it to proceed. For other target types or options, run `strix --help`.
