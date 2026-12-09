---
name: endpoint-to-implementation-plan
description: Create a repo-aware app implementation plan from endpoint-inventory output, including candidate pages, navigation, API integration, and verification. Use before implementing a client feature; planning only.
---

# Plan an app from endpoint inventory

Turn output from the `endpoint-inventory` skill into a review-ready implementation plan for the target app. Use the inventory to understand backend API capabilities, then use product decisions and the app repository to determine what user workflows, pages, and navigation should be planned. This skill plans only; do not edit or implement the app.

## Establish the inputs

- Find the `endpoint-inventory` result in the current conversation or at a file the user identified. Accept its actual format, such as Markdown tables or structured data; do not assume a fixed filename or schema.
- If no usable inventory is available, ask the user to provide or identify it. Continue independent repository discovery while waiting, but do not present an endpoint-derived page plan without the inventory.
- Preserve the inventory's scope, completeness status, authentication notes, unresolved routes, exclusions, and source references. Do not silently upgrade a partial inventory to a complete one.
- An endpoint inventory describes network capabilities, not necessarily app requirements or screens. If the supplied material also contains workflow, page, or navigation proposals, retain them as proposals and validate their fit against the repository; do not present them as established product decisions unless the user accepted them.
- Treat explicit user and product decisions as the source of intended behavior. If they do not specify the app experience, propose candidate workflows and pages from the endpoint capabilities and label those decisions as inferred.
- Do not repeat a full endpoint inventory. Re-open source only to resolve a plan-critical ambiguity or confirm how the target app currently integrates with an API.

## Inspect the target app

1. Confirm the target app and repository. If the user has not identified one and the context does not make it clear, ask instead of choosing a repository by guess.
2. Read applicable `AGENTS.md` instructions. Identify the app entry points, framework, module boundaries, and current navigation model.
3. Check the branch and working tree. Keep exploration read-only: do not edit files, install dependencies, run builds, or run tests.
4. Trace the closest existing screens and flows through their navigation, state holders, API client, data layer, authentication, and design system. Read focused tests for conventions when useful, but do not run them.
5. Name only repository locations confirmed by inspection. Mark unverified locations as likely and state what must be confirmed before implementation.

## Map capabilities to app experience

- Start from user tasks and group related endpoint operations into workflows such as browse, inspect details, create, update, or perform an action. Do not make one page per endpoint or assume each endpoint needs visible UI.
- Use API paths, methods, parameters, payloads, response shapes, and auth notes only to the extent they are present in the inventory or confirmed in source. Never invent fields, permissions, or business rules.
- Treat inbound backend routes as capabilities the app may consume, then check the target app's API client and requirements before mapping them to screens. Treat outbound service destinations as backend dependencies; do not map them to client calls or screens unless the target app demonstrably calls them directly.
- For each proposed page or destination, state its user purpose, route and arguments, navigation entry and transitions, relevant endpoint operations, and expected loading, empty, success, and error states when the contract supports them.
- Follow the app's existing navigation and screen patterns. Distinguish top-level destinations, nested routes, dialogs/sheets, and external or deep-link entry points where relevant. Include a deep link only when a requirement or existing app behavior supports it.
- Identify inventory entries that do not map to a client workflow, such as operational or server-to-server endpoints, and briefly explain their exclusion. Do not turn outbound service destinations into app screens.
- Keep evidence and inference separate. A backend capability can support a UI action, but it does not by itself establish the product requirement for that action.

If an unresolved choice would materially change pages, navigation, data, access, or behavior, ask a focused question before finalizing the dependent part of the plan. Continue independent repository analysis while waiting. If the user asks you to decide, choose the smallest reasonable assumption and state its impact. If the user explicitly defers it, record the dependency and limit the plan accordingly.

## Present the plan

Begin with `Source: endpoint-inventory` and name any discussion, ticket, or repository evidence used. Include:

1. **Goal** — the user outcome and the scope supported by the available requirements.
2. **Decisions and assumptions** — separate accepted requirements from inferred page or navigation recommendations. Preserve the inventory's known gaps.
3. **Pages and navigation** — a table with workflow, page/destination, route and arguments, entry/transitions, mapped API operations, and evidence or inference. Add a compact route tree or Mermaid flow when there are several destinations or meaningful branches.
4. **Implementation steps** — an ordered table with the workflow/decision, verified file or layer, smallest concrete change, existing code to reuse, and dependencies. Include navigation, UI/state, data integration, and focused tests only where the feature requires them.
5. **Verification** — planned checks derived from requirements, mapped screens, and API outcomes. Make clear they were not run; this skill does not execute them.
6. **Out of scope** — only explicit exclusions; omit when none were stated.
7. **Open questions and dependencies** — include only choices explicitly deferred by the user or work waiting on another owner. Do not use this section to hide unanswered material questions.

Keep the plan ordered by dependency and scoped to the requested feature. Cite inventory rows and repository files so each mapping can be reviewed. Do not claim a route, file, API contract, acceptance criterion, or test command that was not verified. Finish by presenting the plan for review and stop before implementation.
