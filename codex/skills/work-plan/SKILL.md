---
name: work-plan
description: Create a repo-aware requirements and implementation plan as a Markdown file under docs for Claude Code, including every relevant QA case from linked sources. Use before coding; planning only.
---

# Write requirements and implementation plan to Markdown

Use the current conversation as the source of agreed behavior. The result is a concrete, repository-aware requirements and implementation plan that Claude Code can follow and the user can review before implementation starts. Every completed run creates one Markdown artifact at the path described below.

## Source of truth

- Treat the user's latest explicit decisions as authoritative. Keep earlier decisions that were not changed.
- Separate accepted decisions from brainstorms, rejected options, and questions. Do not turn a suggestion into a requirement unless the user accepted it.
- Reuse a `work-requirement` result already present in the conversation. Keep its scope, requirement sources, exclusions, conflicts, and unanswered questions intact. Do not repeat broad ticket research when that result is available.
- If a ticket ID or link is available but there is no `work-requirement` result, invoke `work-requirement` to gather requirements and identify linked QA sources.
- If a `work-requirement` result summarizes QA cases without their full details, follow only the relevant case source and read every in-scope case. Do not repeat unrelated ticket, design, or repository research.
- If no ticket context is present, plan from the discussion and mark missing requirement context plainly. Never invent acceptance criteria.
- Keep an itemized ledger of every item under the ticket context's **Open questions** and every decision question raised during the discussion. Track each separately as pending, answered, explicitly deferred, or delegated to Claude. A reply resolves only the questions it clearly addresses.
- If two user decisions still conflict and the difference changes behavior, scope, data, or external effects, ask one focused question before finalizing the affected plan. Continue planning independent work where possible.

## Output file and filename

- Create the artifact at `./docs/{primary_ticket_id}-{related_ticket_id}...md`, relative to the repository root. For one ticket, use `./docs/{ticket_id}.md`; for example, `./docs/1234.md` or `./docs/1234-2345-3456.md`.
- Use the primary ticket ID first, followed by unique related ticket IDs whose requirements or QA cases are in scope. Preserve each ID as written in its source and order related IDs by their first relevant appearance. Do not include unrelated ticket IDs, PR numbers, or commit SHAs in the filename.
- If no ticket ID can be found in the discussion or ticket context, ask the user for one before finalizing the artifact. Do not invent an ID or silently choose a different filename.
- Create `./docs/` if it does not exist. Before writing, inspect the target path. If it already contains a work-plan artifact for the same ticket IDs, update it while preserving relevant user-authored material. If it contains unrelated content, ask before overwriting it.
- The authorized write for this skill is only this requirements-and-plan Markdown file. Do not edit implementation files or other repository files.

## QA test case completeness

Treat QA test cases as first-class requirements and prioritize their complete transcription into the artifact before implementation steps.

- Include every QA test case in scope from linked spreadsheets, Jira test-case issues, or other test-case sources. Apply the scope established by `work-requirement`; do not omit an in-scope case or include cases owned by excluded work.
- If a spreadsheet is linked, read every relevant row/case, not just a summary or selected examples. Reuse complete case details already available in `work-requirement`; if details are missing, read only the linked spreadsheet source needed to fill them in.
- Preserve every populated field for each case, including its ID, priority, scenario/title, preconditions, test data, steps, expected result, and any other case-specific columns. Keep the source wording and order where possible. Do not merge, shorten, or paraphrase cases, and do not invent missing fields or priorities.
- Cite the source for each case, including the workbook or ticket, sheet/tab and row or case ID, and link when available. Keep the source's priority and ordering; do not silently re-rank cases.
- Represent each test case as a checklist item. Represent ordered test steps as checklist items too. Leave them unchecked because this document plans tests; it does not claim they were run.
- If no QA test-case source is found after following the ticket links, say so plainly and do not invent test cases. If a linked QA source is unreadable, ask for access or an export before finalizing the artifact; do not claim the QA cases are complete. The user may explicitly choose to defer access, in which case record that dependency.

## Resolve open questions before finalizing

Before submitting the plan, find every pending question that could change the planned behavior, scope, data, integration, or verification. Ask the user before presenting the plan, using `AskUserQuestion` when available or a direct chat question otherwise. Number the questions so each reply can be matched to the right item. Bundle independent questions into one short prompt; ask dependent questions in the order needed to answer them. Do not treat silence, an earlier brainstorm, or an assistant suggestion as an answer.

This is a required question-and-answer loop; asking once does not resolve a question:

1. Wait for the user's reply and map it to the numbered questions.
2. Mark a question answered only when the reply clearly provides the needed decision. A partial reply answers only the questions it addresses. Silence, an unrelated reply, or an ambiguous response leaves the question pending.
3. If any question remains pending, ask again about only those unanswered questions. Briefly clarify what is still needed, and keep waiting. Repeat until every question is answered or the user explicitly chooses to defer it or asks Claude to decide.

Do not stop after the first ask, infer that an unanswered question was deferred, or write a final artifact while a decision remains pending. Keep the work in plan mode while waiting; independent repository exploration may continue, but the file must not be finalized until the loop is resolved.

If the user explicitly chooses to defer a question, record that choice and its impact under **Deferred questions and dependencies**. If the user asks Claude to decide, choose the smallest reasonable assumption and state it as a decision with its impact; do not leave it as an open question. If another owner must answer and the user chooses to wait, mark only the dependent work as blocked and plan the independent work. Never use the deferred section as a parking lot for questions the user has not answered yet.

## Explore the repository

1. Enter Claude Code plan mode before inspecting the repository, unless already in plan mode.
2. Read the applicable `CLAUDE.md` files, starting at the repository root and including directories likely to change.
3. Check the current branch and working tree so the plan does not assume away existing work. Check whether the target Markdown path already exists.
4. Search for the existing behavior, closest implementation, relevant contracts, and focused tests. Read the files that establish where the change belongs. Keep exploration proportional to the discussed scope.
5. Use repository evidence to name affected files and reusable code. If a location is not confirmed, label it as a likely location and say what must be checked before editing.

Keep repository exploration read-only. Do not edit implementation files, install dependencies, run builds or tests, or make external changes. After the plan and QA case extraction are complete and all blocking questions are resolved, write only the authorized Markdown artifact.

## Build the Markdown artifact

Start the file with a source line:

`Source: discussion conclusion` or `Source: <ticket ID> + discussion`

Include these sections in order:

1. **Goal** — one or two sentences describing the agreed outcome.
2. **Requirements and decisions** — atomic, testable checklist items tied to ticket requirements or explicit conversation decisions. Preserve source conflicts and scope limits; do not silently resolve them.
3. **QA test cases** — every in-scope case in full detail from the sources, placed before implementation steps as described above.
4. **Implementation steps** — ordered checklist items by dependency. Each item names its requirement or decision, verified file or layer, smallest concrete change, and existing code or contract to reuse when found.
5. **Verification** — focused automated and manual checks that demonstrate the agreed behavior. Derive them from acceptance criteria and affected flows; do not invent commands or claim checks were run.
6. **Out of scope** — only items explicitly excluded by the user or ticket scope. Omit this section when there are none.
7. **Source conflicts** — include conflicts only when the user explicitly chose to defer them; retain both source statements and owners. Omit this section when there are none.
8. **Deferred questions and dependencies** — only questions the user explicitly chose to defer, or decisions blocked on another owner after the user chose to wait. Say what depends on the answer and who or what can resolve it when known. Omit this section when there are none.

Every list in the generated Markdown must use task-checkbox syntax (`- [ ]` or `- [x]`), including requirements, QA test cases and their steps, implementation steps, verification, out-of-scope items, and deferred dependencies. Do not use plain bullets or numbered lists in the artifact. Leave planned work and tests unchecked. Check an item only when repository or source evidence shows it is already complete; never mark planned verification as run.

Keep the plan small and ordered by dependency. Prefer calling existing code or adapting the closest implementation over adding a new abstraction. Do not add cleanup, refactors, edge cases, or files without a requirement. Include only checks relevant to the change, and make clear that they are planned, not run.

Use concise file references, adding line numbers when they help locate the existing behavior. Do not state a guessed file path as confirmed.

## Finish

After every decision question is answered, explicitly deferred, or delegated to Claude, and all accessible in-scope QA cases have been captured, write the artifact to the specified `./docs/` path. Present its path and contents through Claude Code's plan review flow and stop for the user's review. Do not begin implementation in this skill. If the user changes a decision, update the Markdown artifact before coding starts and repeat the question loop for any newly unresolved decision.
