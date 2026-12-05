---
name: requirement-test-loop
description: Use for feature work, multi-step implementation, or behavior changes that must satisfy explicit requirements and tests.
---

# Requirement-to-test implementation loop

Use this workflow for behavior changes. For discussion-only requests, do not edit code or create an active acceptance contract.

1. Use Superpowers brainstorming once to clarify intent, constraints, edge cases, and exclusions. Do not edit implementation code before the user approves the design and acceptance criteria.
2. After approval, create `.agent-work/acceptance.md` as the single source of truth. Give each observable requirement a unique `AC-001`-style ID. Record its expected behavior, negative/edge cases, and exact test file/name. Prefer integration or end-to-end tests for user-visible behavior; use unit tests for isolated logic.
3. Review the AC-to-test mapping with the user before implementation. Add or update executable tests, include each AC ID in the test name, then run them against unchanged implementation. Confirm each fails for the expected missing behavior; fix the test or clarify the requirement if it does not.
4. Make one concise implementation plan with every task linked to AC IDs. Use Superpowers TDD for implementation. Load other Superpowers workflows only when a distinct need is not covered here; do not repeat brainstorming or create duplicate plans/reviews.
5. Implement the smallest useful slice, run its focused tests, fix failures, and repeat. Do not weaken, delete, or retarget acceptance tests to get a green result. If behavior or scope needs to change, pause and get the acceptance contract updated with user approval.
6. Keep context compact: refer to approved AC IDs instead of restating the discussion; inspect focused files and summarize test output rather than pasting full logs. Use one primary implementation session. For the fresh read-only review, provide only the AC-to-test map, relevant diff, and test/verification results; check every AC against both implementation and tests.
7. Before finishing, run `scripts/agent-verify.sh`. The global stop hook also runs it for code changes. Run the same verification script in hosted CI and confirm the CI result before claiming completion. If the repo has no hosted CI or remote, report that gate as unverified. Do not push branches or open PRs without user approval.
8. If verification fails, fix and rerun. If it cannot be fixed safely or needs user input, end with `[VERIFICATION BLOCKED]` and the reason. In the final response, list each AC with its test and result, exact verification commands, fresh-review result, CI status, and any unverified requirement.

The contract and gate are separate: this skill guides the agent, while the hook executes the repository's verification script and prevents a normal stop when checks fail. Tests and CI provide evidence for their exercised cases, not exhaustive proof of correctness.
