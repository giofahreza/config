---
name: story-draft
description: Turn a story idea, brief, or source into a complete story summary for this project's story workflow. Use when drafting or revising story/<id>/summary.md before creating production breakdown documents.
argument-hint: <story idea, source, or story folder> [output folder]
---

# Story draft

Create or revise the story's `summary.md`. This is the creative and production-input brief consumed by `story-breakdown`; it is not one of the four production breakdowns.

## Guided interview

Keep the user's effort low. Do not ask them to fill out the template or send a long questionnaire. Briefly interview them, one question at a time, then write the summary yourself.

1. First use the current request, prior answers in this conversation, and any supplied source/reference. Do not ask for information they already gave.
2. Ask the next missing core question with one short `AskUserQuestion` call containing only one question. Wait for the answer before asking another, remember it, and do not repeat it in later questions. Ask in the user's language. If `AskUserQuestion` is unavailable, ask one concise question in the conversation and wait. Use this order, skipping answered items:
   - **Story premise:** “What should the story be about? A sentence or rough idea is enough.”
   - **Character preferences:** “Who would you like as the main character? Any preferences for their personality, appearance, identity, or supporting cast—or should I design them?”
   - **Video length:** “How long should the video be? You can choose 30, 60, or 80 seconds, or give me a custom length. If you have no preference, I can use 80 seconds as a proposal.”
   - **Design reference:** “Do you have a visual reference, image, link, or style in mind? If not, I’ll propose a look that fits the story.”
3. Ask a fifth question only when a consequential choice cannot be inferred—for example, an adaptation has unclear must-keep facts or the language is genuinely ambiguous. Ask only about that one decision.
4. If the user says “you choose,” “surprise me,” “skip,” or equivalent, stop asking about that item and make a fitting proposal. Do not ask them to approve each proposal before drafting.
5. Once the premise and the essential preferences are clear, stop interviewing and write the summary. Infer audience, tone, supporting details, and ending when reasonable; label material creative choices as **Usulan**. Do not ask about production minutiae such as frame rate, camera lenses, individual sound effects, or asset licenses unless the user raises them.

The interview is a short dialogue, not a gate that requires every field to be user-specified. Use the template to record sensible proposals and `Belum ditentukan` only when a missing fact truly cannot be inferred.

## Scope

- Write only `<story-folder>/summary.md`. Do not create `asset-manifest.md`, `av-script.md`, `creative-brief-style-spec.md`, or `scene-shot-timeline.md` in this skill.
- Do not generate, download, or render audio, images, models, or video.
- Write in the language requested by the user. If none is specified, use the language of the user's brief and mark the language separately for dialogue and screen text (and for narration only if the user asked for it) when they differ.

## Choose the story folder

1. Resolve the project root from the current workspace and locate its `story/` directory. Read this skill's internal scaffold, `references/summary-template.md`, in full before drafting. The scaffold lives in the Claude skill and is not stored inside the project.
2. If the user gives a story folder or a `summary.md` path, use that target. Read any existing summary fully before revising it. Preserve its confirmed decisions and only make the changes requested.
3. If the user gives an idea but no destination, create the next unused numeric folder under `story/` (`story/5` after `story/4`, for example) and write its `summary.md`. Never reuse a numbered folder or overwrite a summary from a different story.
4. Create only the needed folder and summary file. Leave other story folders and generated materials untouched.

## Drafting process

1. Read the user's full brief and every source file or reference they identify. For an adaptation, preserve source facts and the requested adaptation boundaries. Do not present invented events as source facts.
2. Turn the premise into a complete, causally clear story with a hook, conflict, turning point, climax, and ending. Develop enough character motivation and scene action that a later production breakdown can stage the story without guessing its central events.
3. Use the sections in this skill's `references/summary-template.md` to structure the story folder's `summary.md`. Replace all instructional placeholders with project-specific content. Do not leave empty bullets, blank tables, or template instructions in the final summary. For information that truly cannot be established, write `Belum ditentukan` and explain what depends on it.
4. Give each character and scene a stable ID (`C01`, `S01`, and so on). List scenes in story order and describe visible action, location, participants, continuity, and the story information each beat conveys.
5. Tell the story through visible action and dialogue between characters. Write no narration or voice-over unless the user asked for it; because no narrator will explain anything, give every scene at least one visible beat that carries its story fact. Read `references/dialogue.md` before writing any line, then write the proposed dialogue as complete, speakable lines. Size the dialogue to the runtime: `story-breakdown` needs at least 70% of the runtime spoken, so write about 1.6 words per second of runtime (80 s → about 130 words, 60 s → about 100), spread over every scene so each one opens on a line within about 1 s. Fill that room with the short turns of rule 3 (reactions, interruptions, repeats, dodges), and keep silent beats to at most three of 2–3 s. Identify the speaker, preserve any user-provided exact wording, and state whether new lines are proposed or fixed. Include required on-screen copy verbatim. Keep spoken facts, captions, and story events consistent.
6. Fill the visual, audio, audience, language, runtime, format, asset, licensing, and production-constraint fields as far as the brief supports. Label proposals and assumptions. Never invent asset ownership, source URLs, licenses, or factual claims. When an asset source is unknown, record what kind of asset is needed and mark its source/license as `Belum ditentukan`.
7. Make the summary usable by `story-breakdown`: state a target runtime and technical format, or clearly mark them as proposals; include the intended style, cast, locations, required assets, exact story boundaries, and ordered scene beats. Include exact dialogue where the user has supplied it.
8. Re-read the completed summary against the source and the user's answers. Resolve contradictions that can be resolved from the brief. Keep unresolved material conflicts visible; do not silently decide source facts or adaptation boundaries. Check every proposed line against the checks at the end of `references/dialogue.md` and rewrite the lines that fail.

## Writing rules

- Treat user-provided facts and instructions as authoritative. Keep the distinction between **Disetujui**, **Usulan**, and **Belum ditentukan** where it matters.
- Do not silently change names, relationships, motivations, chronology, ending, or required dialogue.
- Keep the story summary readable as a narrative, then use the template's structured fields to make production requirements explicit.
- Keep descriptions filmable: describe what can be seen or heard, not only what a character thinks.
- Do not over-specify implementation details that the user has not selected. Offer a concrete proposal and label it when a later production decision needs a value.

## Completion report

After saving, report the path to `summary.md`, its draft status, and any material assumptions or unresolved source/rights questions. Do not start the breakdown automatically; `story-breakdown` is the next stage.
