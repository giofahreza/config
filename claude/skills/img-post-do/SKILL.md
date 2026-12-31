---
name: img-post-do
description: Use when the user wants a static social media image or carousel made, such as a comparison card, a news or release roundup, a ranked list, an app promo from screenshots, or "make a post/image about X", or wants such a post changed. Not for videos (vid-*) or app UI design.
argument-hint: "<topic, app or reference image> [upload]"
---

# img-post-do

Draw posts with code (Remotion stills), never with an image model: text, code and prices must be exact. Rendering uses the Remotion install in `~/dev/yow/animated-content-ai/templates/node_modules`; override with `REMOTION_NODE_MODULES`.

## Steps

1. **Pick a layout** and copy `examples/<layout>.json` to `image/<id>/post.json` in the current project (`<id>`: short kebab-case).

| Layout | For | Size | Fits |
|---|---|---|---|
| `compare` | old vs new, code beside a tree | 1200x1200 | code ≤9 lines of ≤28 chars; tree 2 top boxes, 2 columns of ≤4 rows |
| `list` | releases, rankings, prices with bars | 1080x1350 | exactly 4 items; name ≤22, meta ≤24, note ≤40, label ≤22 chars (nothing shrinks to fit). `value`/`label` only for real numbers: omit both otherwise, never invent numbers to get bars |
| `slides` | carousel, app promo | 1080x1350 each | 5-7 slides; screenshots 1080 px wide in `image/<id>/shots/`, `crop` is [top, bottom] in their pixels, `fan` is 3 full screens of 2280 px height |

If none fits, say so and add a layout component under `template/src/` (and its type and branch in `Root.tsx`) rather than forcing content into a wrong one.

2. **Get the content right** (table below).
3. **Render:** `python3 <skill-dir>/render.py image/<id>`
4. **Look at every PNG** with Read. Fix clipped, overlapping, or unreadable text and empty areas, then render again.
5. **Check:** ask whether the image could advertise any other product. If yes, replace decoration with the real input, output, number or screen. For a general tip, the specific commands or steps are enough.
6. **Report** file paths, a suggested caption, and what is sample or unverified. Upload only when asked (`upload-temp`).

## Content rules

| Rule | How |
|---|---|
| Facts and dates come from the source | News: confirm on the company's own pages and put the check date in `source`. Otherwise `source` is a one-line basis or caveat |
| No invented claims | No speed, user-count or quality claim nobody supplied |
| Invented data is labelled | Say "Sample data" on the image, and in the report |
| Opinion reads as opinion | A ranking or tip nobody measured says so in the title or `source` ("My rule of thumb") |
| App promos show the real app | Capture screens; do not draw mock-ups |
| Product colours first | `slides` has `theme` for the app's own colours; `compare` and `list` are always red |
| Footer | The user's own product: its site. Anything else, third-party tools included: `www.giofahreza.com` |
| Plain copy | One idea per slide; no "seamless", "unlock", em dashes or middle-dot chains |

## Capturing app screenshots

- Use a throwaway server or account with demo data; never real projects, databases or credentials.
- Nothing personal on screen: usernames in paths, tokens, server addresses. Re-run under a neutral path (`bwrap --bind <demo> /srv/demo`).
- Android: `google_atd` emulator images give black screenshots; use a `google_apis` AVD with `-read-only`. Set `wm size 1080x2280`.
- Android apps may set `FLAG_SECURE` on secret screens; do not work around it.
