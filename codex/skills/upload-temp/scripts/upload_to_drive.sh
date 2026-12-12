#!/bin/bash
# Upload local files to one configured Google Workspace Shared Drive folder.
set -euo pipefail

DRIVE_SCOPE="https://www.googleapis.com/auth/drive"
TOKEN_URL="https://oauth2.googleapis.com/token"
DRIVE_API="https://www.googleapis.com/drive/v3"
UPLOAD_API="https://www.googleapis.com/upload/drive/v3"

fail() {
  printf 'Error: %s\n' "$*" >&2
  exit 2
}

require_command() {
  command -v "$1" >/dev/null 2>&1 || fail "Required command not found: $1"
}

for command_name in curl openssl python3 base64 file awk tail tr wc mktemp date basename cat; do
  require_command "$command_name"
done

json_extract() {
  local document="$1"
  local key_path="$2"
  printf '%s' "$document" | python3 -c '
import json
import sys

try:
    value = json.load(sys.stdin)
    for part in sys.argv[1].split("."):
        value = value[int(part)] if isinstance(value, list) else value[part]
except (IndexError, KeyError, TypeError, ValueError):
    sys.exit(1)

if isinstance(value, list):
    print(len(value))
elif isinstance(value, dict):
    json.dump(value, sys.stdout, separators=(",", ":"))
elif isinstance(value, bool):
    sys.stdout.write("true" if value else "false")
elif value is None:
    sys.stdout.write("null")
else:
    sys.stdout.write(str(value))
' "$key_path" 2>/dev/null
}

decode_json_string() {
  printf '%s' "$1" | python3 -c '
import json
import sys

try:
    value = json.load(sys.stdin)
except ValueError:
    sys.exit(1)

if not isinstance(value, str):
    sys.exit(1)
sys.stdout.write(value)
' 2>/dev/null
}

json_upload_metadata() {
  python3 -c '
import json
import sys

metadata = {
    "name": sys.argv[1],
    "mimeType": sys.argv[2],
    "parents": [sys.argv[3]],
}
json.dump(metadata, sys.stdout, separators=(",", ":"))
' "$1" "$2" "$3"
}

base64url() {
  base64 | tr -d '\n' | tr '/+' '_-' | tr -d '='
}

if [[ "${1:-}" == "--help" || "${1:-}" == "-h" ]]; then
  cat <<'HELP'
Usage: upload_to_drive.sh [--allow-duplicate] FILE [FILE ...]

Uploads selected files to GOOGLE_DRIVE_FOLDER_ID using a service account.
Set GOOGLE_APPLICATION_CREDENTIALS to the complete service account JSON text.

By default, the script stops if a same-name file is already in the folder.
Pass --allow-duplicate only when you intend to create another copy.
HELP
  exit 0
fi

allow_duplicate=0
if [[ "${1:-}" == "--allow-duplicate" ]]; then
  allow_duplicate=1
  shift
fi
if [[ "${1:-}" == "--" ]]; then
  shift
fi
[[ "$#" -gt 0 ]] || fail "Give one or more local file paths."
files=("$@")

folder_id="${GOOGLE_DRIVE_FOLDER_ID:-}"
[[ -n "$folder_id" ]] || fail "Set GOOGLE_DRIVE_FOLDER_ID to the destination folder ID."
[[ "$folder_id" =~ ^[-_A-Za-z0-9]+$ ]] || fail "GOOGLE_DRIVE_FOLDER_ID contains unexpected characters."

key_json="${GOOGLE_APPLICATION_CREDENTIALS:-}"
[[ -n "$key_json" ]] || fail "Set GOOGLE_APPLICATION_CREDENTIALS to the complete service account JSON text."
if [[ "${key_json:0:1}" == '"' ]]; then
  if ! key_json="$(decode_json_string "$key_json")"; then
    fail "GOOGLE_APPLICATION_CREDENTIALS is an incomplete or invalid quoted JSON string. Set the complete JSON object text."
  fi
fi

if ! key_type="$(json_extract "$key_json" type 2>/dev/null)" || [[ "$key_type" != "service_account" ]]; then
  fail "GOOGLE_APPLICATION_CREDENTIALS must contain a complete service account JSON object, raw or JSON-stringified once."
fi
if ! client_email="$(json_extract "$key_json" client_email 2>/dev/null)"; then
  fail "Service account JSON is missing client_email."
fi
if ! private_key="$(json_extract "$key_json" private_key 2>/dev/null)"; then
  fail "Service account JSON is missing private_key."
fi
[[ -n "$private_key" ]] || fail "Service account JSON has an empty private_key."
[[ "$client_email" =~ ^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+$ ]] || fail "Service account JSON has an invalid client_email."

for path in "${files[@]}"; do
  [[ -f "$path" && -r "$path" ]] || fail "Not a readable regular file: $path"
done

if [[ "$allow_duplicate" -eq 0 ]]; then
  for ((i = 0; i < ${#files[@]}; i++)); do
    name_i="$(basename "${files[$i]}")"
    for ((j = 0; j < i; j++)); do
      name_j="$(basename "${files[$j]}")"
      [[ "$name_i" != "$name_j" ]] || fail "Selected files share the name '$name_i'. Choose one file or confirm a duplicate upload."
    done
  done
fi

now="$(date +%s)"
jwt_header='{"alg":"RS256","typ":"JWT"}'
jwt_claims="$(printf '{\"iss\":\"%s\",\"scope\":\"%s\",\"aud\":\"%s\",\"iat\":%s,\"exp\":%s}' \
  "$client_email" "$DRIVE_SCOPE" "$TOKEN_URL" "$now" "$((now + 3600))")"
jwt_unsigned="$(printf '%s' "$jwt_header" | base64url).$(printf '%s' "$jwt_claims" | base64url)"
if ! jwt_signature="$(printf '%s' "$jwt_unsigned" | openssl dgst -sha256 -sign <(printf '%s\n' "$private_key") -binary | base64url)"; then
  fail "Could not sign the service account token. Check that the key is a valid RSA private key."
fi
jwt_assertion="$jwt_unsigned.$jwt_signature"

if ! token_response="$(curl --silent --show-error --fail \
  --header 'Content-Type: application/x-www-form-urlencoded' \
  --data-urlencode 'grant_type=urn:ietf:params:oauth:grant-type:jwt-bearer' \
  --data-urlencode "assertion=$jwt_assertion" \
  "$TOKEN_URL")"; then
  fail "Google rejected the service account token request. Check the key and service account status."
fi
if ! access_token="$(json_extract "$token_response" access_token 2>/dev/null)" || [[ -z "$access_token" ]]; then
  fail "Google's token response did not contain an access token."
fi

if ! folder_response="$(curl --silent --show-error --fail --get \
  --header "Authorization: Bearer $access_token" \
  --data-urlencode 'supportsAllDrives=true' \
  --data-urlencode 'fields=id,name,mimeType,driveId' \
  "$DRIVE_API/files/$folder_id")"; then
  fail "Cannot read the target folder. Check the folder ID and service account Shared Drive membership."
fi
if ! folder_mime="$(json_extract "$folder_response" mimeType 2>/dev/null)" || [[ "$folder_mime" != "application/vnd.google-apps.folder" ]]; then
  fail "GOOGLE_DRIVE_FOLDER_ID does not identify a Drive folder."
fi
if ! drive_id="$(json_extract "$folder_response" driveId 2>/dev/null)" || [[ -z "$drive_id" ]]; then
  fail "The configured folder is not inside a Shared Drive."
fi

temporary_dir="$(mktemp -d "${TMPDIR:-/tmp}/upload-temp.XXXXXX")" || fail "Could not create a temporary working directory."
trap 'rm -rf "$temporary_dir"' EXIT HUP INT TERM

duplicate_detail=""
find_same_name_file() {
  local target_name="$1"
  local query page_token response count index existing_name existing_id existing_link
  local -a request_args
  query="'$folder_id' in parents and trashed = false"
  page_token=""

  while true; do
    request_args=(--silent --show-error --fail --get
      --header "Authorization: Bearer $access_token"
      --data-urlencode "q=$query"
      --data-urlencode 'corpora=drive'
      --data-urlencode "driveId=$drive_id"
      --data-urlencode 'includeItemsFromAllDrives=true'
      --data-urlencode 'supportsAllDrives=true'
      --data-urlencode 'pageSize=1000'
      --data-urlencode 'fields=nextPageToken,files(id,name,webViewLink)')
    if [[ -n "$page_token" ]]; then
      request_args+=(--data-urlencode "pageToken=$page_token")
    fi
    if ! response="$(curl "${request_args[@]}" "$DRIVE_API/files")"; then
      fail "Could not check the destination folder for duplicate names."
    fi
    if ! count="$(json_extract "$response" files 2>/dev/null)"; then
      fail "Google Drive returned an unreadable file list."
    fi

    for ((index = 0; index < count; index++)); do
      if ! existing_name="$(json_extract "$response" "files.$index.name" 2>/dev/null)"; then
        continue
      fi
      if [[ "$existing_name" == "$target_name" ]]; then
        existing_id="$(json_extract "$response" "files.$index.id" 2>/dev/null || true)"
        existing_link="$(json_extract "$response" "files.$index.webViewLink" 2>/dev/null || true)"
        duplicate_detail="$existing_name (ID $existing_id)"
        [[ -z "$existing_link" ]] || duplicate_detail="$duplicate_detail: $existing_link"
        return 0
      fi
    done

    page_token="$(json_extract "$response" nextPageToken 2>/dev/null || true)"
    [[ -n "$page_token" ]] || break
  done
  return 1
}

if [[ "$allow_duplicate" -eq 0 ]]; then
  conflicts=()
  for path in "${files[@]}"; do
    file_name="$(basename "$path")"
    if find_same_name_file "$file_name"; then
      conflicts+=("$file_name already exists: $duplicate_detail")
    fi
  done
  if [[ "${#conflicts[@]}" -gt 0 ]]; then
    for conflict in "${conflicts[@]}"; do
      printf 'Conflict: %s\n' "$conflict" >&2
    done
    fail "No files were uploaded. Ask before creating a same-name copy."
  fi
fi

upload_file() {
  local path="$1"
  local file_name mime_type file_size metadata_json headers_file response_file upload_url response uploaded_name uploaded_link uploaded_id
  file_name="$(basename "$path")"
  mime_type="$(file -b --mime-type "$path" 2>/dev/null || printf 'application/octet-stream')"
  file_size="$(wc -c < "$path" | tr -d '[:space:]')"
  headers_file="$temporary_dir/upload.headers"
  response_file="$temporary_dir/upload.response.json"

  metadata_json="$(json_upload_metadata "$file_name" "$mime_type" "$folder_id")" || fail "Could not build upload metadata for '$file_name'."

  if ! curl --silent --show-error --fail --dump-header "$headers_file" --output /dev/null \
    --request POST \
    --header "Authorization: Bearer $access_token" \
    --header "X-Upload-Content-Type: $mime_type" \
    --header "X-Upload-Content-Length: $file_size" \
    --header 'Content-Type: application/json; charset=UTF-8' \
    --data-binary "$metadata_json" \
    "$UPLOAD_API/files?uploadType=resumable&supportsAllDrives=true&fields=id,name,webViewLink"; then
    fail "Could not start the Drive upload for '$file_name'."
  fi

  upload_url="$(awk 'tolower($1) == "location:" { print $2 }' "$headers_file" | tr -d '\r' | tail -n 1)"
  [[ -n "$upload_url" ]] || fail "Google Drive did not return a resumable upload URL for '$file_name'."

  if ! curl --silent --show-error --fail --output "$response_file" \
    --request PUT \
    --header "Authorization: Bearer $access_token" \
    --header "Content-Type: $mime_type" \
    --data-binary "@$path" \
    "$upload_url"; then
    fail "The file transfer failed for '$file_name'."
  fi

  response="$(cat "$response_file")"
  uploaded_name="$(json_extract "$response" name 2>/dev/null || printf '%s' "$file_name")"
  uploaded_link="$(json_extract "$response" webViewLink 2>/dev/null || true)"
  uploaded_id="$(json_extract "$response" id 2>/dev/null || true)"
  if [[ -n "$uploaded_link" ]]; then
    printf 'Uploaded: %s — %s\n' "$uploaded_name" "$uploaded_link"
  else
    printf 'Uploaded: %s (ID %s)\n' "$uploaded_name" "$uploaded_id"
  fi
}

for path in "${files[@]}"; do
  upload_file "$path"
done
