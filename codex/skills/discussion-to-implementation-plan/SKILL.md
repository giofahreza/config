---
name: discussion-to-implementation-plan
description: Turn a concluded discussion and any gathered ticket context into a repo-aware implementation plan for Claude Code. Use before coding when asked to capture decisions as implementation steps, affected files, and checks; this skill plans only.
---

# Turn the discussion into an implementation plan

Use the current conversation as the source of the agreed behavior. The result
is a concrete plan Claude Code can follow, presented for review before any
implementation starts.

## Source of truth

- Treat the user's latest explicit decisions as authoritative. Keep earlier
  decisions that were not changed.
- Separate accepted decisions from brainstorms, rejected options, and questions.
  Do not turn a suggestion into a requirement unless the user accepted it.
- Reuse a `get-ticket-context` result already present in the conversation. Keep
  its scope, requirement sources, exclusions, conflicts, and unanswered
  questions intact. Do not fetch ticket context again unless asked.
- If no ticket context is present, plan from the discussion and mark any
  missing requirement context plainly. Never invent acceptance criteria.
- Keep an itemized ledger of every item under the ticket context's **Open
  questions** and every decision question raised during the discussion. Track
  each separately as pending, answered, explicitly deferred, or delegated to
  Claude. A reply resolves only the questions it clearly addresses.
- If two user decisions still conflict and the difference changes behavior,
  scope, data, or external effects, ask one focused question before finalizing
  the affected plan. Continue planning independent work where possible.

## Resolve open questions before finalizing

Before submitting the plan, find every pending question that could change the
planned behavior, scope, data, integration, or verification. Ask the user before
presenting the plan, using `AskUserQuestion` when available or a direct chat
question otherwise. Number the questions so each reply can be matched to the
right item. Bundle independent questions into one short prompt; ask dependent
questions in the order needed to answer them. Do not treat silence, an earlier
brainstorm, or an assistant suggestion as an answer.

This is a required question-and-answer loop; asking once does not resolve a
question:

1. Wait for the user's reply and map it to the numbered questions.
2. Mark a question answered only when the reply clearly provides the needed
   decision. A partial reply answers only the questions it addresses. Silence,
   an unrelated reply, or an ambiguous response leaves the question pending.
3. If any question remains pending, ask again about only those unanswered
   questions. Briefly clarify what is still needed, and keep waiting. Repeat
   until every question is answered or the user explicitly chooses to defer it
   or asks Claude to decide.

Do not stop after the first ask, infer that an unanswered question was deferred,
or put a pending question into the implementation plan. Do not present a plan
draft as ready while a question remains pending. Keep the work in plan mode
while waiting; independent repository exploration may continue, but the plan
must not be finalized until the loop is resolved.

If the user explicitly chooses to defer a question, record that choice and its
impact under **Deferred questions and dependencies**. If the user asks Claude
to decide, choose the smallest reasonable assumption and state it as a decision
with its impact; do not leave it as an open question. If another owner must
answer and the user chooses to wait, mark only the dependent work as blocked
and plan the independent work. Never use the deferred section as a parking lot
for questions the user has not answered yet.

## Explore the repository

1. Enter Claude Code plan mode before inspecting the repository, unless already
   in plan mode.
2. Read the applicable `CLAUDE.md` files, starting at the repository root and
   including directories likely to change.
3. Check the current branch and working tree so the plan does not assume away
   existing work.
4. Search for the existing behavior, closest implementation, relevant
   contracts, and focused tests. Read the files that establish where the change
   belongs. Keep exploration proportional to the discussed scope.
5. Use repository evidence to name affected files and reusable code. If a
   location is not confirmed, label it as a likely location and say what must
   be checked before editing.

Keep this pass read-only. Do not edit files, implement the change, install
dependencies, run builds or tests, or make external changes.

## Build the plan

Start with a source line:

`Source: discussion conclusion` or `Source: <ticket key> + discussion`

Then include:

1. **Goal** — one or two sentences describing the agreed outcome.
2. **Decisions to implement** — concise, testable statements tied to the
   conversation or ticket requirement IDs. Preserve important source conflicts
   and scope limits; do not silently resolve them.
3. **Implementation steps** — an ordered table with:
   - requirement or decision;
   - verified file or layer to change;
   - smallest concrete change;
   - existing code or contract to reuse, when found.
4. **Verification** — focused automated and manual checks that demonstrate the
   agreed behavior. Derive these from acceptance criteria and affected flows;
   do not invent commands or claim checks were run.
5. **Out of scope** — only items explicitly excluded by the user or ticket
   scope. Omit this section when there are none.
6. **Deferred questions and dependencies** — include only questions the user
   explicitly chose to defer, or decisions blocked on another owner after the
   user chose to wait. Say what depends on the answer and who or what can
   resolve it when known. Never include a still-pending question here. Omit
   this section when there are none.

Keep the plan small and ordered by dependency. Prefer calling existing code or
adapting the closest implementation over adding a new abstraction. Do not add
cleanup, refactors, edge cases, or files without a requirement. Include only
checks relevant to the change, and make clear that they are planned, not run.

Use concise file references, adding line numbers when they help locate the
existing behavior. Do not state a guessed file path as confirmed.

## Finish

Present the plan through Claude Code's plan review flow only after every
question is answered, explicitly deferred, or delegated to Claude. Stop for the
user's review. Do not begin implementation in this skill. If the user changes a
decision, update the plan before any coding starts and repeat the question loop
for any newly unresolved decision.
