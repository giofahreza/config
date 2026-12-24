# Qwen Audio through IO Gateway: what to know before writing the config

The script sends OpenAI-shaped audio requests to the gateway base URL in `IOGW_BASE_URL`, using
`IOGW_API_KEY` as its gateway credential. The gateway selects the configured Qwen Token Plan Compatible
account and uses that account's provider credential. Keep provider credentials out of story configs and
request bodies.

Use the official Qwen Cloud Token Plan speech synthesis and realtime voice documentation when checking
provider behavior or voice details.

The gateway may apply API-key scope, quota and budget limits to these requests.

## Two engines

| Engine in config | Gateway model | Voices | Behaviour |
|---|---|---|---|
| `tts` (HTTP) | `cmp:qwen-audio-3.0-tts-plus` | `longanlingxin` (female), `longanlufeng` (male, young, bright) | Reads the text verbatim. Same input gives the same audio. Default for every speaker. Sent to `POST /v1/audio/speech`. |
| `realtime` (WebSocket) | `cmp:qwen-audio-3.0-realtime-plus` | `longanqian`, `longanlingxin`, `longanlingxi`, `longanxiaoxin`, `longanlufeng` (by pitch only `longanlufeng` is male) | A conversational model. Can answer, translate or switch language instead of reading, and differs between runs. Use it only for a speaker that needs a third voice timbre. Sent to `/v1/realtime`. |

The script accepts model IDs with or without the `cmp:` prefix and adds the prefix when needed. The
gateway currently supports these exact Qwen Audio 3.0 models for these routes. Those are the system voices. The TTS model also
accepts base voices (`qwen-audio-3.0-tts-plus-<name>`), listed by age and mood in the project's `qwen-voices.md`;
prefer them so each character has its own. Speakers that share a voice are told apart by `instruction` and
`instruction_extra` only. Say so in the report.

## Rules that came from real runs

- Languages listed for 3.0 are Mandarin and English. Indonesian works but is undocumented, so check it.
  Do not switch to a different model unless the gateway advertises support for that model and the user agrees.
- TTS Plus `instruction` must be written in the language of the text. For Realtime, write the instruction as
  "You are a text-to-speech reader, not a conversational assistant. Read the user's text aloud ... exactly as
  written. Do not add, remove, rephrase, answer or comment on any word." plus the delivery.
- Realtime switched to Chinese on lines containing Chinese names and garbled another. Keep names in TTS Plus
  lines. When a TTS Plus line has a foreign name, add an `instruction_extra` saying the sentence stays in the story
  language, read as written, with the name pronounced clearly.
- A line that overruns its window: first add an `instruction_extra` about pace ("very fast, no pauses").
  `build` also speeds a clip up to `mix.max_speedup` (1.25x) by itself. Changing the words is a change to the
  story's text and needs the user's approval.
- An overrun or empty clip stops the run. A clip with the wrong language or garbled words does not: the API
  returns success and the script cannot hear it. Listen to the lines, or run speech recognition on them, and say in
  the report which you did.

## Gateway request mapping

For TTS, the script sends `model`, `input`, `voice`, `instructions`, and `response_format` to
`IOGW_BASE_URL` with the `/v1/audio/speech` path. The response is audio bytes, saved directly as the line's
WAV file. For Realtime, it derives the matching WebSocket scheme from `IOGW_BASE_URL` and appends
`/v1/realtime` with the model query. Both routes use `IOGW_API_KEY` and the gateway account; the script
never calls a Qwen Cloud media hostname directly.

## Config shape

See `config-example.json`. Per line: `id`, `speaker`, `start` (cue second), `window_end` (the next speaker's
cue or the end of the shot), `text` (exactly the spoken line), optional `instruction` (replaces the speaker's) and
`instruction_extra` (appended). A speaker named `narrator` goes to `narration.mp3`; every other speaker goes to
`dialogue.mp3`. `phone_filter: true` on a speaker applies a speakerphone band-pass. Optional per-line `caption` holds the approved words when `text` carries extra sounds for the voice; captions use `caption` when present. Optional per-line `af` is an ffmpeg audio filter applied after loudness normalising, for a whisper, shout or muffled voice (`volume=-6dB,lowpass=f=1800`); without it every line comes out equally loud.
