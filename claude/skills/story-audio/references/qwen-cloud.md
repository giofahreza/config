# Qwen Cloud voices: what to know before writing the config

Docs: https://docs.qwencloud.com/token-plan/best-practices/speech-synthesis (TTS) and
https://docs.qwencloud.com/token-plan/best-practices/realtime-voice (Realtime).
Key: env var `QWEN_API_KEY`. Host: `token-plan.maas.qwencloudapi.com` (default in the script).
Cost is about 1.4 CNY per 10,000 characters, limit 180 requests/minute.

## Two engines

| Engine in config | Model | Voices | Behaviour |
|---|---|---|---|
| `tts` (HTTP) | `qwen-audio-3.0-tts-plus` | `longanlingxin` (female), `longanlufeng` (male, young, bright) | Reads the text verbatim. Same input gives the same audio. Default for every speaker. |
| `realtime` (WebSocket) | `qwen-audio-3.0-realtime-plus` | `longanqian`, `longanlingxin`, `longanlingxi`, `longanxiaoxin`, `longanlufeng` (by pitch only `longanlufeng` is male) | A conversational model. Can answer, translate or switch language instead of reading, and differs between runs. Use it only for a speaker that needs a third voice timbre. |

So a story has at most three distinct voices (narrator female, one male, one more female via Realtime).
Speakers that share a voice (every male character shares `longanlufeng`) are told apart by `instruction`
and `instruction_extra` only. Say so in the report.

## Rules that came from real runs

- Languages listed for 3.0 are Mandarin and English. Indonesian works but is undocumented, so check it.
  `qwen-audio-3.1` models list Indonesian officially; switch with `"tts": {"model": ...}` and
  `"realtime": {"model": ...}` in the config if the user agrees.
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

## Config shape

See `config-example.json`. Per line: `id`, `speaker`, `start` (cue second), `window_end` (the next speaker's
cue or the end of the shot), `text` (exactly the spoken line), optional `instruction` (replaces the speaker's) and
`instruction_extra` (appended). A speaker named `narrator` goes to `narration.mp3`; every other speaker goes to
`dialogue.mp3`. `phone_filter: true` on a speaker applies a speakerphone band-pass.
