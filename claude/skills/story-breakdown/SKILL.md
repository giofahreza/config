---
name: story-breakdown
description: Create the four production documents for a story from its summary.md, with cue-level AV timing and a shot timeline ready for the story-audio and story-video skills.
argument-hint: <story folder or summary.md path>
---

# Story breakdown

From one story `summary.md`, create or update exactly these four files in the same story folder:

- `asset-manifest.md`
- `av-script.md`
- `creative-brief-style-spec.md`
- `scene-shot-timeline.md`

These documents are the production specification for the downstream `story-audio` and `story-video` skills. This skill writes the specifications only; it does not generate audio, acquire assets, build a Remotion project, or render video.

## 1. Read the inputs and downstream contracts

1. Resolve the argument. If it is a `summary.md` path, use its parent as the story folder; otherwise use the supplied story folder and locate its `summary.md`.
2. Read `summary.md` in full. Read the four target documents in full if they already exist, so that a requested revision preserves valid decisions and does not lose useful production detail. Do not read unrelated story folders as story source.
3. Read the current downstream contracts in full:
   - `~/.claude/skills/story-audio/SKILL.md`
   - `~/.claude/skills/story-audio/references/qwen-cloud.md`
   - `~/.claude/skills/story-audio/references/config-example.json`
   - `~/.claude/skills/story-video/SKILL.md`
4. Read `~/.claude/skills/story-draft/references/summary-template.md` to understand the summary's field names and status labels. The scaffold is maintained inside the `story-draft` skill, not in the project story folder. Use the summary and downstream contracts as the requirements source; use existing target documents only to preserve relevant decisions and formats.

If the summary is missing, stop and report the expected path. If it contains a material contradiction that changes the plot, source facts, or ending, do not choose silently: preserve the conflicting statements in a short issue note in the relevant document and report the conflict. Continue independent work where possible.

## 2. Establish the shared production specification

Before writing, establish one consistent set of values for title, language, audience, aspect ratio, resolution, frame rate, runtime in seconds, cast, scene IDs, shot IDs, asset IDs, and audio roles.

- Treat decisions marked **Disetujui** as fixed. Label breakdown additions that are not in the summary as **Usulan**; do not present them as approved story facts.
- If a production value is missing, use a project default only when applicable and label it **Usulan**. This project commonly uses 720 × 1280, 9:16, and 30 fps. For missing runtime, derive a practical proposed runtime from the story and spoken-word load. Record these assumptions in `creative-brief-style-spec.md` and in the completion report.
- If dialogue is required but the summary has only a beat description, write a complete candidate line and label it **Usulan**; read `~/.claude/skills/story-draft/references/dialogue.md` first and follow it. Add no narration or voice-over: the story is shown through action and dialogue, and narration exists only where the summary already has narrator lines. Never invent factual story claims. If an exact user-approved line exists, reproduce it verbatim.
- If a speaker's identity or role is known but a voice is not, define a concise vocal-performance brief and leave the engine/model choice to `story-audio`. Use stable lowercase speaker IDs. Use IDs such as `lin`, `su`, and `zhang` for dialogue; use `narrator` only when the summary has narrator lines. If aliases are one character, preserve that identity relationship and note whether they share a voice.
- Use stable IDs across all files: `S01` scenes, `S01-SH01` shots, `C01` characters, `A01` assets, and short unique cue IDs such as `n1` or `s1`.

## 3. Write `creative-brief-style-spec.md`

Make this the complete global direction for the piece, not a short mood paragraph. Include:

- Title, logline, story intent, audience, language, format, aspect ratio, resolution, frame rate, exact target runtime, and production approach.
- Tone, emotional arc, pacing, hook, reveal/withholding rules, and ending intent.
- Visual medium/render style, palette, contrast, lighting, typography, captions, screen copy, and safe areas.
- Location interpretation, character identity/casting and performance, camera/composition rules, sound/voice/music direction, and continuity.
- Explicit production constraints and negative rules: what must not be changed, shown, attached to a character, claimed, or added.
- Proposed choices clearly labeled; source facts and approved decisions kept distinct.

Include enough direction that `story-video` can implement the style without inferring character design, palette, camera language, sound roles, or continuity from unrelated examples.

## 4. Write `av-script.md` for `story-audio` and `story-video`

Include project metadata with both human-readable runtime and a numeric `duration_s` exactly matching the total timeline. Separate spoken cues from non-spoken sound cues.

### Spoken cue table

Use one row per spoken utterance, not one row per scene. Include these columns:

| Cue ID (`id`) | `start` (seconds) | `window_end` (seconds) | Timecode | Scene/shot | Speaker ID (`speaker`) | Exact spoken text (`text`) | Caption text | Performance/pronunciation |
|---|---:|---:|---|---|---|---|---|---|

Requirements:

- Every spoken line has a unique cue ID, a stable speaker ID, exact text, numeric `start` and `window_end` values in seconds, and a timecode. These values must map directly to the `lines[].id`, `speaker`, `text`, `start`, and `window_end` fields in the Qwen config consumed by `story-audio`.
- Set `duration_s` to the story's exact runtime in seconds. Use seconds as numeric values (for example `12.35`), not `MM:SS` strings, for the cue fields.
- Give each cue a valid window: `0 <= start < window_end <= duration_s`. Schedule spoken lines in story order. Avoid speech overlap unless the story explicitly requires it and the downstream config supports it.
- Keep each line short enough to fit its window at a natural pace. Never shorten approved wording silently to make it fit. If a fixed line cannot fit the fixed runtime, label the timing or runtime proposal and report the conflict.
- Pace every exchange from each line's estimated speech time, not from the free time around it. In the Qwen config `window_end` is the next speaker's cue, so slack inside a window becomes silence between speakers. Estimate speech seconds as `words ÷ 2.4` (at least 1.0 s), plus 0.3 s for each sentence stop inside the line, plus the length of any pause the performance note asks for. On the 99 Qwen Indonesian clips of story 5 this estimate came out within 4% of the real total, so re-measure it for another language or voice. Set `window_end = start + estimate × 1.1 + 0.4`, and start the next line of the same exchange (same scene, speakers answering each other) at that `window_end`. On story 5's clips that leaves an audible gap near 0.8 s (0.2–1.8 s); 5 of 99 clips ran past their window, and `story-audio` speeds up a clip that overruns, by up to 1.25×. A longer gap is a chosen beat (a reveal, a held look, a shot change), and the performance column says so.
- Plan for a spoken share of at least 70% of `duration_s` (total estimated speech seconds ÷ `duration_s`). Open each scene on its first line within about 1 s, allow at most three deliberate beats of 2–3 s over the whole piece, and run the closing title or hold over or right after the last line. Where the story's lines total less than 70%, do not widen turn gaps to fill the time: report the shortfall as a conflict and propose more dialogue lines, labelled **Usulan** (about 2.4 words per missing second), or a shorter runtime.
- Add a speaker-direction table defining role, character, vocal quality, delivery, pronunciation notes, and whether the same voice is intentionally shared. Write voice instructions in the language of that speaker's text so `story-audio` can use them for Qwen TTS. Keep narrator separate from character dialogue when the story calls for a narrator.
- Captions must match spoken wording unless the summary explicitly requests adapted captions. Include their timing/line association and placement/safe-area rules. Keep signage, title cards, interface labels, and other non-spoken screen text distinct from captions.
- If the story has no narration or dialogue, state explicitly: `No spoken cues; story-audio is not required.`

### Non-spoken sound and visual script

Add a timecoded scene-level table for visual action, sound effects, ambience, music, and on-screen text. Keep SFX/music out of spoken cue text. Include cue IDs or shot IDs so `scene-shot-timeline.md` can reference each event. Specify whether each sound is planned as an original/custom effect, a sourced asset, or a later mix item.

## 5. Write `scene-shot-timeline.md`

Include total runtime, frame rate, resolution/aspect ratio, number of scenes/shots, and a concise blocking key. Use one row per shot, with at least:

| Shot ID | Scene ID | Start frame (inclusive) | End frame (exclusive) | Timecode | Duration (frames / seconds) | Framing and camera | Blocking/action | Asset IDs and prop state | Audio cue IDs / screen text | Lighting / transition |
|---|---|---:|---:|---|---|---|---|---|---|

Requirements:

- Start at frame 0 and end at `duration_s * fps`. Use integer frame boundaries and an exclusive end-frame convention. Shot intervals must be contiguous and non-overlapping unless an intentional overlap is explicitly described. Their durations must sum exactly to the target runtime.
- Describe framing, camera angle/movement, subject placement, actor entrances/exits, action, expression/gesture, prop position and state, text, lighting, transition, and linked sound/voice cues precisely enough to build each shot.
- Link every visible or audible asset to an `A##` ID in `asset-manifest.md`; link every spoken line to its AV cue ID. Do not put an unlisted prop or character into a shot.
- Make the scene progression and continuity clear: screen direction, eyelines, handoffs, prop state, character position, reveals, and final hold.
- Timecodes in this document must agree with the cue start/window values in `av-script.md`. A cue must fit within the shot or explicitly identify the cross-shot range it uses.

## 6. Write `asset-manifest.md` for `story-video`

Inventory every asset required to produce the planned video: characters/models, locations/environments, props, vehicles, graphics/UI, and any sourced or custom audio/visual items. Use stable IDs matching the timeline. For each asset include:

- ID, name/type, scene and shot use, visual role, and specific design/appearance requirements.
- Intended framing, crop, placement, layer, animation, and interaction with the set where relevant.
- Acquisition route, which must be explicit: verified local file, external download, custom implementation, or generated by another named workflow such as `story-audio`.
- For an external download: official source page and direct download location when available; exact asset/pack name; verified license and attribution requirements; format/dependencies; and status. Research source and license rather than guessing. Prefer the actual rights-holder or official source.
- For a local existing asset: exact project-relative path and status; inspect that path before calling it available.
- For a custom asset: a production-ready visual/technical brief detailed enough for implementation, not a fake URL or invented provenance.
- For audio stems produced by `story-audio`: identify the expected `dialogue.mp3` output, and `narration.mp3` only when the AV script has `narrator` cues (`story-audio` skips a stem that has no lines), and their relationship to the AV cue roles; mark them as generated by that skill, not as external downloads.
- Rights/provenance status. Never call an asset licensed, downloaded, or available without evidence. If rights or access cannot be verified, mark the row `BLOCKED — verification/source needed` and report it. Do not disguise a blocked source as custom or approved.

State which assets are for external download and which must be created in the Remotion/Three.js project. Include pack/source references and attribution in the manifest itself so `story-video` can acquire and check the right files. Do not download files or create assets during breakdown.

## 7. Cross-document readiness audit

Before finishing, compare all four documents against the summary and each other:

- Same project title, target runtime, frame rate, resolution, aspect ratio, language, cast, and approved story facts.
- Every scene and shot ID is stable and referenced consistently; every shot's asset IDs exist in the manifest.
- Every spoken cue is verbatim across the AV script, captions, and timeline references; each cue has a valid speaker, numeric start, numeric window end, and enough room to speak.
- The AV script's `duration_s` equals the timeline frame count divided by fps. Shot frame intervals cover the full runtime without accidental gaps or overlaps.
- Within every exchange, the gap from a line's estimated end (`start + estimate`) to the next line's `start` is at most 2 s, unless the performance column marks it as a chosen beat. List the pairs that break this and fix them.
- The spoken share is at least 70% of `duration_s`. If it is lower, apply the shortfall rule in section 4 and report it.
- Every external source has a usable URL and verified license/provenance, or is explicitly blocked. Every custom asset has an implementation brief. No asset is falsely labeled as present.
- Creative brief guardrails are not contradicted by shot actions, asset choices, or screen text.
- Mark any generated line, timing, style choice, or asset design not explicitly fixed by the summary as **Usulan**.
- Every candidate line you wrote passes the checks at the end of `~/.claude/skills/story-draft/references/dialogue.md`; rewrite the lines that fail.

If a mismatch is fixable from the summary, fix the documents. If it depends on an unresolved rights issue or a story decision that cannot be inferred, keep the affected requirement explicitly blocked or proposed and report it; do not claim downstream readiness for that item.

## 8. Write and report

Write exactly the four named Markdown files in the story folder. Do not invoke `story-audio` or `story-video`, create the Qwen config, download sources, create project code, or render media.

Report the four paths, runtime/frame-rate used, whether the AV cues are ready for `story-audio`, whether external/custom assets are specified for `story-video`, and any proposals or blockers. Do not claim a blocked item is ready.

Also report the spoken share of the runtime (total estimated speech seconds ÷ `duration_s`, target at least 70%) and the longest stretch with no spoken line. If the share is below the target, do not widen turn gaps to fill the time: report the shortfall as a conflict and propose either more dialogue lines, labelled **Usulan**, or a shorter runtime.
