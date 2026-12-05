#!/usr/bin/env bash
set -uo pipefail

payload="$(cat)"
cwd="$(printf '%s' "$payload" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("cwd", ""))' 2>/dev/null || true)"
last_message="$(printf '%s' "$payload" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("last_assistant_message", ""))' 2>/dev/null || true)"
[[ -d "$cwd" ]] || exit 0

root="$(git -C "$cwd" rev-parse --show-toplevel 2>/dev/null || true)"
[[ -n "$root" ]] || exit 0

code_changed=0
while IFS= read -r status_line; do
  [[ ${#status_line} -ge 4 ]] || continue
  changed_path="${status_line:3}"
  case "$changed_path" in
    *.md|*.mdx|*.rst|*.txt|*.adoc|*.svg|*.png|*.jpg|*.jpeg|*.webp|*.pdf) continue ;;
  esac
  code_changed=1
  break
done < <(git -C "$root" status --porcelain --untracked-files=all)

[[ "$code_changed" == 1 ]] || exit 0

fail() {
  if [[ "${last_message,,}" == *"[verification blocked]"* ]]; then
    exit 0
  fi
  printf 'AGENT VERIFICATION GATE: %s\n' "$1" >&2
  exit 2
}

cd "$root" || fail 'Unable to enter the repository root before verification.'

acceptance="$root/.agent-work/acceptance.md"
verify="$root/scripts/agent-verify.sh"

[[ -f "$acceptance" ]] || fail 'Before finishing code changes, create .agent-work/acceptance.md with approved AC-001-style requirements and test mappings.'
[[ -f "$verify" ]] || fail 'Create scripts/agent-verify.sh with this project’s required test, typecheck, and lint commands; do not use a placeholder success command.'

mapfile -t acceptance_ids < <(grep -oE 'AC-[0-9]+' "$acceptance" | sort -u)
(( ${#acceptance_ids[@]} > 0 )) || fail 'No AC-<number> requirements found in .agent-work/acceptance.md.'

mapfile -d '' -t test_files < <(find "$root" \
  \( -type d \( -name .git -o -name node_modules -o -name vendor -o -name .venv -o -name dist -o -name build -o -name target -o -name .agent-work \) -prune \) -o \
  \( -type f \( -path '*/tests/*' -o -path '*/test/*' -o -path '*/__tests__/*' -o -name '*.test.*' -o -name '*.spec.*' \) -print0 \))
(( ${#test_files[@]} > 0 )) || fail 'No test files found. Add executable tests for every acceptance criterion before finishing.'

for acceptance_id in "${acceptance_ids[@]}"; do
  grep -Fq -- "$acceptance_id" "${test_files[@]}" || fail "$acceptance_id has no test-file reference. Put the ID in the corresponding test name and map it in .agent-work/acceptance.md."
done

output_file="$(mktemp)"
trap 'rm -f "$output_file"' EXIT

if command -v timeout >/dev/null 2>&1; then
  timeout 600 bash "$verify" >"$output_file" 2>&1
  result=$?
else
  bash "$verify" >"$output_file" 2>&1
  result=$?
fi

if [[ "$result" != 0 ]]; then
  if [[ "${last_message,,}" == *"[verification blocked]"* ]]; then
    exit 0
  fi
  printf 'AGENT VERIFICATION GATE: scripts/agent-verify.sh failed (exit %s). Fix the implementation and rerun verification.\n' "$result" >&2
  tail -n 100 "$output_file" >&2
  exit 2
fi

exit 0
