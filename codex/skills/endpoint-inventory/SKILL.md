---
name: endpoint-inventory
description: Exhaustively inventory a repository's reachable inbound backend endpoints and configured outbound service endpoints, with source evidence and completeness checks. Use for repo-wide endpoint inventories; exclude ordinary web links.
---

# Endpoint inventory

Produce a complete, source-backed inventory of the requested repository's network endpoints. Treat the current code and its registration/configuration paths as the source of truth. Existing endpoint docs, API specs, route tests, and generated manifests are independent cross-checks: compare them with code instead of assuming any one of them is complete.

## Define scope

- Inventory reachable inbound HTTP endpoints, including REST routes, protocol and webhook ingress, health/metrics endpoints, standalone or optional listeners, WebSocket upgrades, and dynamically registered extension routes.
- For a broad request for “all endpoints,” include configured outbound service destinations in a separate section. Omit them when the user or a supplied reference narrows scope to inbound/backend ingress. Include actual HTTP, WebSocket, or RPC destinations formed by the application; do not mix these with endpoints the repository serves.
- Follow the repository's stated scope for production, development, optional, and test-only services. If the request is broad or says “all,” include reachable, independently launchable optional/configuration-gated services and label their conditions. Exclude test fixtures, ordinary browser links, and generic frontend dev servers unless requested or they are part of the backend service being inventoried. Do not mistake per-request loopback callbacks, port probes, Unix-socket IPC, or internal bridges for user-facing backend services; include them only when the task covers those local interfaces or the repository treats them as standalone services.
- Read applicable `AGENTS.md` files and identify the repository's language, framework, package/workspace boundaries, and application entry points before searching. Respect explicit user boundaries on files and side effects.

## Discover inbound endpoints

Do not stop after finding a conventional `routes/` directory, a primary router, or an OpenAPI document. Trace the full path from each network listener to its registered handlers:

1. Find server entry points and listener creation (`listen`, HTTP/HTTPS servers, framework bootstraps, workers that expose a listener, and upgrade handlers). Inspect package scripts and deployment/configuration entry points to find independently launched services.
2. From each bootstrap, follow imported routers/controllers, mounts, prefixes, aliases, path constants, nested routers, middleware registration, and conditional/dynamic registration. Combine mount prefixes and local paths into the externally reachable path. Record which listener serves it.
3. Enumerate methods and paths from handler declarations. Search framework-specific registration forms as well as common forms such as `get/post/put/patch/delete/head/options/all`, router mounts, decorators, RPC procedure registration, WebSocket upgrade hooks, and serverless route manifests. Resolve route arrays, template literals, shared constants, and parameter syntax from their definitions. Do not guess unresolved paths.
4. Search outside the primary router tree for ingress: webhook callbacks, OAuth/discovery/protocol routes, raw Node handlers, maintenance and demo servers, MCP servers, plugin/extension routes, static/catch-all handlers, SSE, and WebSocket upgrades. Inspect their launch conditions and authentication/configuration gates.
5. Account for framework behavior accurately. List explicit route declarations. Describe framework-generated `HEAD` or `OPTIONS` behavior separately unless the repository explicitly registers those methods. Include a catch-all only when it is a reachable backend handler relevant to the requested scope.

Search results are leads, not proof of completeness. For every route module or registration file found, verify that it is mounted or otherwise reachable; for every mount, verify that its handlers are included. Track unmounted, dead, test-only, or ambiguous declarations separately rather than silently counting or dropping them.

## Cross-check completeness

Build an independent source census, then compare it in both directions against every useful repository inventory: OpenAPI or API specs, route-coverage tests, generated manifests, existing endpoint docs, and client route constants where relevant.

- Identify every route file/module and registration source discovered by the bootstrap trace. Confirm each has been examined, including modules whose routes are mounted at nonstandard prefixes or outside the main API prefix.
- Compare normalized `(listener, method, path)` entries from code to documented/spec/test entries. Report code-only routes, documented-but-unreachable or missing routes, method differences, prefix differences, and intentional exclusions with their source evidence.
- Specs and coverage tests may intentionally omit signed webhooks, OAuth, internal protocols, dynamically supplied routes, or optional listeners. Find and inventory those from their actual registration code; record why an exclusion exists.
- Resolve route constants and dynamic registration enough to state the concrete paths or a bounded path template. If a plugin supplies routes only at runtime, identify the registration mechanism, route owner, and paths that can be established from the available source. Mark genuinely unknowable portions as unresolved; do not claim complete coverage while such gaps remain.
- Check outbound destinations independently by tracing actual request/client construction and the configuration that supplies base URLs. Exclude sample URLs, documentation links, and unused constants.

Use a compact completeness ledger before finishing:

| Check | Result |
| --- | --- |
| Network listeners and their launch conditions identified | Complete / gap |
| Mounted and dynamically registered route sources examined | examined / discovered |
| Inbound code routes reconciled with specs, tests, and existing docs | counts and differences |
| Protocol, webhook, WebSocket, and standalone ingress checked | Complete / gap |
| Outbound destinations reconciled, if in scope | counts and differences |
| Unresolved paths or scope exclusions | explicit list or none |

Do not label the inventory exhaustive if any required check has a gap. Continue discovery until the gap is resolved; if source/runtime information prevents resolution, say exactly what remains unverified and limit the completeness claim.

## Present the result

- Group inbound routes by listener and owning module, preserving useful distinctions between the primary REST API, protocol ingress, standalone/optional services, WebSocket upgrades, and dynamic extension routes.
- Use one row per method and normalized path, or grouped methods only when the pairing is unambiguous. Normalize path parameters consistently (for example, `:id` to `{id}`), preserve meaningful version and wildcard segments, and show mount prefixes in the final path.
- Put the source file (and line when practical) beside each group or route. Note authentication, availability gates, listener address/port, or transport semantics when they affect reachability. Do not imply that a listed route is anonymous just because its registration is visible.
- Keep outbound service/destination endpoints in a separate section with the call site and the source of the configured base URL. Distinguish fixed destinations from configurable templates.
- Return every discovered endpoint. Never replace route rows with a sample, ellipsis, aggregate count, or “remaining routes” statement. If the complete result exceeds one response, emit numbered parts, keep a running coverage ledger, and continue in order until the final route and completeness ledger are delivered. If the interface requires a continuation, state the next section precisely and resume from that point.
- Finish with counts that define what was counted (for example, unique method/path pairs versus grouped table rows), cross-check differences, exclusions, and a clear complete/partial status.
