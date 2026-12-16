---
name: work-review
description: Brutally review a GitHub pull request against requirements and repo rules, and post eligible findings unless --no-comment is set. Use --repeat to recheck prior feedback, capture PR-author reasons, and draft replies without posting them.
---

Review the PR in $ARGUMENTS (URL or number). Add `--local` to also review uncommitted and unpushed local work, or use `--local` alone to review local work before any PR exists (see step 1b). Add `--repeat` after a PR reference to recheck feedback you previously left, capture relevant PR-author explanations, and draft replies without posting them: `work-review <PR URL or number> --repeat [--local]`. `--repeat` requires a PR reference and cannot be used with `--local` alone. Add `--no-comment` to complete a standard PR review without posting comments.
Standard PR reviews automatically post eligible findings as GitHub comments unless `--no-comment` is set. `--repeat` is read-only and can include reply drafts, but never makes GitHub writes. With `--local` and a PR, only findings that apply to the PR are posted.

## Stance
Review brutally. Assume the PR is wrong until the evidence shows otherwise. Be direct and blunt about every problem, without softening, praise padding or "consider maybe" phrasing. Attack the design, not the author. Do not approve to be polite: if a requirement is missing, a rule is broken, or a risk is unproven, say so and request changes. Every claim must cite file:line or a requirement. Do not invent problems; brutal means rigorous, not noisy.

Use `natural-text-indonesia` for Indonesian wording in user-facing findings, GitHub comments, and repeat-mode reply drafts. GitHub comments and reply drafts must be in Indonesian. Invoke the skill for their wording, while preserving the finding's meaning, evidence, and severity; natural phrasing must not dilute or obscure a blocker.

## 1. Read the PR
If no PR was given (`--local` alone), skip this step and go to step 1b.

Always use `gh-nikel` for repos owned by `impact-credit-solutions`; use plain `gh` for any other owner. `gh-nikel` is a zsh function in `~/.zshrc`, so it is not available in the Bash tool directly. Run it through an interactive zsh:
- `zsh -ic 'gh-nikel pr view <pr> --json title,body,headRefName,baseRefName,headRefOid,url,number,files,commits,author'`
- `zsh -ic 'gh-nikel pr diff <pr>'`

It passes all arguments to `gh` with `GH_CONFIG_DIR=$HOME/.config/gh-nikel`. Note it also runs `git config user.email` in the current directory, so run it from inside a relevant repo checkout, not from an unrelated repo.

If the PR is in another repo than the working directory, use `--repo <owner>/<repo>`, and read repo rules from a local checkout only if one exists; otherwise fetch CLAUDE.md via `gh-nikel api` (or `gh api` for other owners).

## 1b. Local changes (only with `--local`)
Use this when $ARGUMENTS contains `--local` or the user says to include local changes. Without it, ignore the working tree completely.

**With a PR (`<PR> --local`): review the PR plus what is on top of it locally.**
- Work inside the PR's repo checkout. Do not switch branches, stash, reset or commit.
- Check the checkout matches the PR: `git branch --show-current` against `headRefName`, and that the PR head (`headRefOid`) is HEAD or an ancestor of HEAD (`git fetch origin pull/<n>/head`, then `git merge-base --is-ancestor <headRefOid> HEAD`). If it is not, stop and tell the user the local changes are not on top of this PR (different branch or diverged); offer to review the PR only or the local changes only.
- Collect the local delta: commits ahead of the PR head (`git log --oneline <headRefOid>..HEAD`, `git diff <headRefOid>..HEAD`), staged changes (`git diff --cached`), unstaged changes (`git diff`), and untracked files from `git status --porcelain` (read them with the Read tool). Skip lock files, build output, binaries and files over about 1000 lines unless they matter; say what you skipped.

**Without a PR (`--local` alone): review local work before it is pushed.**
- Base is `git merge-base HEAD origin/<default branch>` (default branch from `git symbolic-ref refs/remotes/origin/HEAD`). The diff is `git diff <base>` (commits ahead, staged and unstaged) plus untracked files.
- The ticket key comes from the branch name or local commit messages. No `gh` call is needed. There is no PR title to check: in step 6 check the local commit messages and suggest a PR title instead.

Without `--repeat`, review the combined change (PR diff plus local delta, or the local diff alone) through steps 2 to 7. Tag every finding `[PR]` or `[Local]`, and in the coverage table mark evidence that exists only locally with `(local)`. With `--repeat`, use the local delta only to recheck prior feedback, as described in step 1c.

## 1c. Repeat prior review feedback (only with `--repeat`)
Repeat mode checks whether your previous review feedback has been addressed. It is not a fresh review. After reading the PR, use this path and skip steps 2–6 unless a specific feedback item needs requirement context.
- Identify the authenticated GitHub login for the same `gh` profile used to read the PR (`gh api user --jq .login`; for `impact-credit-solutions`, run `zsh -ic 'gh-nikel api user --jq .login'`). Use that profile and `--repo <owner>/<repo>` consistently for a cross-repository PR. If the login cannot be confirmed, stop and say so rather than guessing whose comments to repeat.
- Fetch every page of the PR's inline review comments, submitted review summaries, and PR conversation comments. Use the same `gh-nikel`/`gh` rule from step 1. For example, use the paginated REST endpoints `repos/{owner}/{repo}/pulls/{number}/comments`, `.../pulls/{number}/reviews`, and `.../issues/{number}/comments`. For inline comments, also read the review-thread resolution state through GitHub GraphQL `pullRequest.reviewThreads`; include resolved and unresolved threads and paginate the results.
- Select only actionable feedback written by the authenticated login: inline comments, actionable points in submitted review summaries, and PR conversation comments that report a problem or request a change. Include thread replies as context so you can identify the PR author's discussion, but do not count the author's replies as your feedback. Ignore approval-only reviews, acknowledgements, and logistics when selecting your feedback; still capture relevant PR-author responses under the next bullet. Split a comment containing separate actionable points into separate items. Do not treat GitHub's resolved-thread state as proof that code was fixed.
- Identify the PR author's login from PR metadata (`author.login`). For each feedback item, capture substantive replies from that login in its inline thread or PR conversation when the comment clearly addresses the finding. Record any stated reason why the item remains unresolved separately from your status judgment. Treat author comments as context, not as feedback authored by you; the author's explanation and GitHub's thread-resolution state do not prove that the code is fixed.
- If no qualifying feedback authored by that login exists, report that and stop; do not silently run a fresh full review.
- Read the latest PR URL, number, `headRefOid`, and PR author with `gh pr view <pr> --json url,number,headRefOid,author`, then inspect its current patch with `gh pr diff <pr>`. Use `--repo <owner>/<repo>` when needed and the same `gh-nikel`/`gh` profile as above. Read any additional current file context from GitHub at `ref=<headRefOid>`; do not treat a stale local checkout as the PR version.
- Inspect the latest PR head and relevant current code for each item, even when its comment is on an older commit or a resolved thread. With `--local`, first apply step 1b's PR-head and local-delta checks, then compare the PR and local code separately. Do not switch branches or change the checkout. If the latest PR code cannot be inspected, mark the item Unable to verify and explain why.
- Classify each feedback item as **Fixed in PR**, **Partly fixed**, **Unresolved**, **No longer applicable**, or **Unable to verify**. If `--local` shows that a fix exists only in the working tree, use **Fixed locally (not in PR)** and cite the local evidence. Explain the evidence and any remaining action for each item.
- Use `work-requirement` only when a comment's requirement context is needed to judge it. Use step 7's targeted manual-test path only when reading the current code cannot establish the status. Never post a reply, resolve a thread, or otherwise change the PR. Repeat-mode reply drafts are for the user to review and are never posted.

## 2. Get ticket context
Invoke the `work-requirement` skill, passing the ticket key and any links found in the PR title, branch name, and description. If no ticket is found, say so and skip step 3.

## 3. Requirement coverage
For each requirement and acceptance criterion from the context, mark it:
- Implemented (cite file:line)
- Partially implemented (what is missing)
- Not implemented
Rules:
- If any requirement source (PRD, ticket, artifact, design, test case) asks for more than the code does, that is **missing implementation**. Report it as a finding; a requirement marked "Not implemented" or "Partially implemented" is P0 or P1 (P0 if it is a core requirement or acceptance criterion). Do not excuse it as out of scope, to-be-done-later, or implemented by another ticket unless a source explicitly says so.
- If requirement sources conflict with each other (use the "Source conflicts" section from `work-requirement`), do not decide which one is right and do not count the PR as implemented or missing against a disputed requirement. List it separately under **Needs validation**, with both statements, their sources, and the owner of each, and say who must be asked. Judge the PR against only the requirements that are not disputed.
Also flag changes in the PR that no requirement asks for. Check that test cases listed in the ticket have corresponding tests.

## 4. Repo rules and style
- Read CLAUDE.md files that apply to the changed paths (root and subdirectories).
- Read configured style tooling that exists in the repo (e.g. `.editorconfig`, eslint/prettier/ruff/golangci config, lint scripts) and check the diff against it. Run the linter on changed files if it is cheap.
- Report violations with the rule they break.

## 5. Correctness
Scrutinize the diff line by line for bugs, unhandled errors, race conditions, edge cases, security issues, data-loss risks, backward-compatibility breaks, performance problems, dead code, and unnecessary complexity or scope creep. Challenge every new abstraction and dependency. Flag tests that only mirror the implementation or would not fail if the code were wrong. Skip only nitpicks that a configured linter already catches.

## 5a. Structure and readability
Check the new code, not code that was already in the repo, against how this repo writes code. Before calling something wrong, find the closest existing example in the repo and cite it. These are the same rules `work-do` follows.
- **Layer placement.** Business decisions or rules in the repository or data layer, validation outside the place where the repo validates, mapping or rendering logic pulled into a transaction or storage layer. Validation that hand-rolls helpers the repo's validation library already provides.
- **Indirection.** New callbacks, function-typed parameters, closures that write to outer variables, interfaces with one implementation and no test fake, combinator or rule-table frameworks. These are allowed with a reason: the repo already does the same or the language or framework idiom requires it; the callee must control when, whether or how often it runs (a transaction, retry, lock, lazy or per-item work); or it breaks an import cycle through an interface with 2 or more implementations. Calling stdlib or framework APIs that take functions is always fine. A callback with one call site that runs once and only produces a value, or a result handed back by writing to an outer variable, is a finding: say what to pass or return instead.
- **Granularity.** A function with one caller that only names a step, wraps one call or discards a return value, and tiny single-use wrappers (for example a `Validate()` on a request struct that is called once). Count the callers with grep before claiming it. Also the opposite: one function that does several distinct steps and is hard to follow in one read.
- **Leftovers.** A function, type, field, constant or test helper that this change left with no production caller (grep what the diff removed or moved; only tests use it), a field or query kept after the check that used it was removed, a boolean or mode flag parameter that gives different callers different behavior (usually with a named wrapper for each value), and a test that sets a value no code reads, so it could not fail.
- **Readability.** Nesting deeper than 3 levels where guard clauses would flatten it, assignments inside conditions other than `err`, and a long expression repeated several times.
- **Repo precedent.** If the repo's own code does the same thing, cite file:line and say so. It is then P3 at most.
Priority: logic in the wrong layer that breaks a rule in CLAUDE.md or the repo's structure docs is P1. Other wrong-layer logic and indirection without an allowed reason are P2. Granularity and readability findings are P2 when they make the code hard to follow, otherwise P3. Leftovers are P3, or P2 when they mislead (a test that cannot fail, a flag with a dead branch). Each finding names the pattern (`Structure: layer`, `Structure: indirection`, `Structure: granularity`, `Structure: leftovers`, `Structure: readability`), gives `file:line`, why it hurts, and the simpler version. If the requirement makes the structure hard to avoid, say what the alternative would cost instead of just flagging it.

## 5b. Security (frontend and backend)
Review every changed line for security issues, in addition to step 5. Trace untrusted input from where it enters (request, URL, form, storage, third-party response) to where it is used (query, command, file path, HTML, redirect, log, response). Cover only the areas the diff touches; read the surrounding code (auth middleware, validators, shared helpers) before calling something missing, because the protection may already exist upstream. Do not report a generic risk with no path through this code.

**Backend**
- Authentication and authorization on every new or changed endpoint, handler, job or consumer: missing auth, missing role or permission check, and object-level access (IDOR: an id from the request used without checking it belongs to the caller or tenant).
- Injection: SQL/NoSQL built from strings, shell or process commands, template injection, path traversal in file paths or uploads, SSRF in server-side fetches of user-supplied URLs, unsafe deserialization, XML external entities.
- Input validation at the boundary: missing or weak validation of type, length, range and format; mass assignment (binding a whole request body to a model or update).
- Secrets and data exposure: hardcoded secrets or keys, tokens or personal data in logs, error messages or stack traces returned to clients, response bodies that return more fields than the contract or the caller may see.
- Sessions and tokens: weak or missing expiry, tokens in URLs, missing CSRF protection on cookie-authenticated state changes, unsafe CORS (wildcard origin with credentials), missing rate limiting or lockout on login, OTP, reset and other abuse-prone endpoints.
- Crypto and data handling: homemade crypto, weak hashing for passwords, predictable ids or tokens, `Math.random` or similar for security values, disabled TLS verification, sensitive data stored or sent in clear text.
- Dependencies and config: new or upgraded dependencies with known vulnerabilities (check the lock file diff; run the repo's audit command only if it is cheap), debug or permissive settings enabled in non-local config.
- Data changes: migrations or queries that expose, delete or widen access to data.

**Frontend**
- XSS: `dangerouslySetInnerHTML`, `innerHTML`, `v-html`, unsanitized HTML or markdown rendering, user input in `href`/`src` (`javascript:` URLs), dynamic script or style injection.
- Open redirects: navigation or `window.location` from a query parameter or response value without an allowlist.
- Sensitive data on the client: tokens, passwords, OTPs, personal data or API keys in `localStorage`/`sessionStorage`, URLs, query strings, console logs, analytics events, source maps, or committed env files; secrets in `NEXT_PUBLIC_*`, `VITE_*` or similar public env vars.
- Trusting the client: authorization or business rules enforced only in the UI (hidden or disabled buttons, route guards) with no matching server check; client-side price, role or status values sent to the server as truth.
- Requests: credentials or tokens sent to third-party origins, missing CSRF handling for cookie auth, unsafe `postMessage` handlers (no origin check), insecure iframes or `target="_blank"` without `rel="noopener"`, user-controlled data in `eval`, `new Function` or dynamic imports.
- Input handling: file upload type and size checks only on the client, validation messages or error handling that leak whether an account or record exists (user enumeration).

**Priority**
- **P0**: a reachable exploit through the changed code: auth bypass, IDOR, injection, secret or personal data exposure, stored or reflected XSS.
- **P1**: a security weakness that needs a condition to exploit (missing rate limit on an OTP or login endpoint, weak validation, sensitive data in logs or storage, a client-only authorization check on a sensitive action).
- **P2**: a hardening gap with limited impact (missing security header, verbose error, overly broad CORS on a non-sensitive endpoint).
Each security finding gives `file:line`, the attack path in one or two sentences (who sends what and what they get), and the fix. Tag the category (for example `Security: IDOR`) in the finding. If a security-relevant requirement is in the ticket (permissions, validation, masking), it is also checked in step 3.

## 6. PR naming and commit standard (commitizen / Conventional Commits)
Check the PR title first, then the commit messages (`commits` from step 1). If the repo defines its own convention (a commitizen config such as `.cz.toml`/`pyproject.toml`, commitlint config, or a rule in CLAUDE.md or a PR template), that overrides the defaults below.

PR title format: `<type>(<scope>): <description>`; the scope is optional.
- **type** is one of: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, `revert`. It must match what the PR actually does (e.g. a bug fix titled `feat` is wrong; a new capability titled `fix` is wrong).
- **scope** is a short noun for the area changed (module, service, page), lowercase, no spaces.
- **description** is imperative, present tense ("add", not "added" or "adds"), lowercase first letter, no trailing period, concise (about 72 characters or less, not counting the trailing ticket key), and says what the change does, not how or why.
- A breaking change is marked with `!` before the colon (`feat(api)!: ...`) and/or a `BREAKING CHANGE:` footer in the body. Flag a PR that breaks behavior, an API or a contract but is not marked.
- The title must describe the whole PR. Flag vague titles ("update", "fix bug", "changes", "wip") and titles that name only one part of a multi-part change.
- Flag a PR that mixes unrelated types (for example `feat` and `refactor` of unrelated code) and should be split.
- The ticket key goes at the end of the title in parentheses, e.g. `feat(registration): route borrower registration to onboarding service (LC-2075)`. Flag a missing key, or a key at the start of the title, inside the scope, or in another format (including square brackets). Some older titles in the repo history use `[KEY]`, but parentheses are the standard to apply here. A repo-specific convention found in step 6 (commitlint, CLAUDE.md, PR template) still overrides this.

Commit messages follow the same format. Body and footers are optional but a footer such as `BREAKING CHANGE:` or `Refs: <ticket>` must be well-formed when present. Flag `fixup!`, `wip`, `merge` or `update` commits that would end up in the history if the repo does not squash. If the repo squash-merges, the PR title is what lands in history, so weigh the title more than the individual commits.

For every naming problem, give the corrected title or message. Priority: every naming finding in this step is P1, regardless of how minor.

## 7. Manual test (normal review; targeted in repeat mode)
Without `--repeat`, run the `work-child-manual-test` skill on the requirements the PR claims and the behavior the diff changes: Playwright MCP for FE, curl for BE endpoints, the real command or trigger for anything else. Follow its safety rules (local or dev environment only, no writes to shared environments).
- In repeat mode, test only a specific prior feedback item when code inspection cannot establish whether it is fixed, partly fixed, or no longer applicable. Use `work-child-manual-test` for that targeted scenario and report the result against the item; do not run a full test pass.
- Also try the security suspicions from step 5b that can be checked safely on the local or dev instance during a normal review. In repeat mode, do so only when repeating prior security feedback and code inspection is insufficient. For example, call a changed endpoint without a token or with another user's id, send an over-long or malformed value, or enter `<script>`-style text in a changed field and see whether it renders. Keep probes minimal and non-destructive; never run scanners, brute force or load against any environment. A suspicion that cannot be tested stays a code-reading finding and is marked "not exploited, from code".
- The code has to be what is running. Test only when the checkout is at the PR head, or with `--local`. Do not switch branches or create worktrees on your own; if the checkout is elsewhere, report Not tested with that reason and ask the user whether to test another way. In repeat mode, mark the affected item Unable to verify if a test is needed but cannot safely run against the matching code.
- In a normal review, a Failed scenario is a finding with the reproduction steps from `work-child-manual-test`: P0 if it breaks an acceptance criterion or core behavior, otherwise P1. Source: manual test. In repeat mode, use a targeted test result as evidence for the relevant feedback item's status.
- In a normal review, Not tested is not a pass: say why in the verdict reason. In repeat mode, explain the reason in the affected feedback item's status and evidence.

## Output
When `--repeat` is present, report the PR URL/number, current PR head SHA, and the authenticated GitHub login; then provide a table with one row per actionable feedback item and columns for original feedback (or a concise faithful summary), source (inline/review summary/conversation), date and file:line or thread link when available, status, evidence, remaining action, the PR author's reason (quote or faithfully summarize it when stated), and drafted reply or replies. Include an author's reason only when one was given; keep it separate from your status judgment and assess the current code independently. For each relevant thread where the PR author substantively discusses the feedback, draft one concise, contextual reply that addresses the author's point and any remaining action. Drafts are for the user to review and must not be posted; use `—` when no response is needed. Give status counts and note whether any fix exists only locally. State when there was no qualifying feedback or any item could not be verified. Do not issue a fresh-review verdict or produce the standard review sections below in repeat mode.

Without `--repeat`, use the standard review output below.
- **Verdict**: approve / request changes / reject, with a one-line blunt reason. Approve only if there are no P0 or P1 findings.
- **Requirement coverage**: table with columns, left to right: Source → Requirement → Status → Evidence. Source is where the requirement comes from: test case (sheet/tab and row), PRD (page and section), ticket ID, artifact, Figma, or other, with a link or key. Status is Implemented / Partially implemented / Not implemented.
- **Reviewed commit**: the PR head sha (or `git rev-parse HEAD` for a local-only review), and with `--local` a note that uncommitted changes were included. Later skills use it to detect a stale review.
- **Local changes reviewed** (only with `--local`): the files included (committed-ahead, staged, unstaged, untracked), anything skipped, and any warning such as a branch mismatch. Omit this line without `--local`.
- **Findings grouped by priority**, in this order. With `--local`, prefix each finding with `[PR]` or `[Local]`. Merge bugs, security issues, structure problems, requirement gaps and rule/style violations into one list per level. Each finding: `file:line`, problem, why it matters, fix. Omit empty levels, but state the count per level at the top (e.g. `P0: 1 · P1: 3 · P2: 2 · P3: 4`).
  - **P0 – Blocker**: must not merge. Data loss, security hole, crash or outage risk, broken core requirement, or an unmet acceptance criterion.
  - **P1 – Major**: must fix before merge. Likely bug, missing requirement, missing or fake tests for changed behavior, violation of a CLAUDE.md rule, breaking change.
  - **P2 – Moderate**: should fix. Poor design, unnecessary complexity, structure problems from step 5a (layer, indirection, granularity), edge cases, performance issues, unrequested scope creep.
  - **P3 – Minor**: nice to fix. Style or naming not caught by the linter, small cleanups.
- **Manual test results**: the table from `work-child-manual-test` (Target, Scenario, Method, Expected, Actual, Result, Evidence). Failed rows also appear in the priority list above.
- **PR naming**: the current PR title, pass/fail against the standard, and a suggested corrected title. Add commit message problems with their corrected messages. Naming findings also appear in the priority list above.
- **Needs validation**: each conflict between requirement sources: topic, statement A (source, owner) vs statement B (source, owner), what the PR currently does, and the person to ask. Say "none" if there are none.
- **Unreadable context / open questions**

Findings tagged `[Local]` sit on lines that are not in the PR yet, so they cannot be posted to the PR until the changes are pushed.

## Automatic PR comments (standard review only)

After completing the standard review, post eligible findings to the PR unless `$ARGUMENTS` contains `--no-comment`. The user's request to run `work-review` authorizes posting those findings; do not pause to show a draft or ask for confirmation. Apply any explicit corrections, rejections, or exclusions the user gave in the conversation before posting.

- Do not post in `--repeat` mode or for `--local` without a PR. Repeat mode is read-only.
- With a PR and `--local`, post only findings tagged `[PR]`. Never post `[Local]` findings; report them as not posted because they are not in the PR.
- Do not post items still under **Needs validation** or otherwise explicitly marked unresolved. If the user resolved an item in the conversation, restate it as a normal finding or drop it as the user directed.
- If `--no-comment` is present, complete the review and report that comments were suppressed; make no GitHub write. If there are no eligible findings after filtering, make no GitHub write.
- Default the GitHub review event to `COMMENT`. Use `REQUEST_CHANGES` or `APPROVE` only when the user explicitly requests that event. Never use `APPROVE` with P0 or P1 findings, and never approve automatically.

### Comment content

- Post one inline comment for each finding with a `file:line` inside the PR diff. Start with the priority in bold (`**P1**`), then state the problem, why it matters, and the fix. Keep it short. Do not force a finding onto an unrelated line.
- Post findings with no honest diff line as individual standalone PR comments. These include missing code or requirements, PR title or commit naming, an empty description, wrong base branch, and config or deploy concerns. Use one finding per comment, one to three short sentences, and begin with the priority in bold. Do not post a summary comment; keep the review body empty.
- Keep identifiers, file names, code, PR titles, and Conventional Commit type prefixes in their original form; do not translate them.
- Every PR title or commit naming comment must include <https://commitizen-tools.github.io/commitizen/tutorials/writing_commits/>. If a repo-specific convention overrides the default and has a URL, include that link too. Suggested titles keep the ticket key in parentheses at the end and the title itself to about 72 characters.

### Post safely

- Before any write, fetch the current `headRefOid` using the same GitHub profile as step 1 and compare it with **Reviewed commit** in the review output. If they differ, stop without posting and tell the user to rerun `work-review` against the latest head.
- Use `gh-nikel` for `impact-credit-solutions` and plain `gh` for other owners, including the correct `--repo <owner>/<repo>` when needed. Run `gh-nikel` through `zsh -ic` from a relevant repository checkout, as in step 1.
- Submit all inline comments together in one review API call, with an empty review body and the selected event. Write the JSON payload in the scratchpad directory and call `gh api repos/<owner>/<repo>/pulls/<n>/reviews --method POST --input <file>`. Include the reviewed head SHA as `commit_id` and each inline comment's `path`, `line`, `side: "RIGHT"`, and comment body. If there are no inline comments, skip this API call.
- Post each standalone finding separately through `gh api repos/<owner>/<repo>/issues/<n>/comments --method POST -f body="<comment>"` using the same `gh-nikel` rule. If GitHub rejects an inline comment because its line is not in the diff, post that finding as a standalone comment instead and report the fallback.
- If the head changes during posting or an API call fails for another reason, stop remaining writes and report exactly what posted and what did not. Do not retry a write that may already have succeeded.
- After posting, report the review link and counts of inline and standalone comments, plus anything withheld and why. Do not post a review summary, verdict, priority counts, coverage table, naming result, or open questions as a PR comment.
