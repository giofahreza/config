#!/usr/bin/env python3
"""Which script choices are off limits, from the fingerprints of finished videos.

  variety.py <explainer dir>                  menus, with what the last 3 videos used
  variety.py <explainer dir> --check FILE     fail if FILE's labels repeat one of them
  variety.py --menu                           menus only, for an independent labeller

Only the "Fingerprint" section of each summary.md is read, never the narration.
A video is finished when <folder>/out/final.mp4 exists. --skip N leaves a folder out
(use it when revising that video).
"""
import argparse, re, sys
from pathlib import Path

WINDOW = 3
# Fixed by the looping short format: not a choice, so never counted as used.
SHORT_ONLY = "loop-bridge"
MENUS = {
    "structure": {
        "journey": "guided tour of one explanation through time, size or cause and effect",
        "investigation": "a puzzle; clues and suspects are weighed until one is left",
        "one-persons-story": "one person's experience carries the facts from start to finish",
        "myth-test": "claims people believe, each tested",
        "countdown": "a ranked or numbered list building to the biggest",
        "experiment": "one study or home experiment, followed from question to result",
        "debate": "rival explanations side by side, then a judgement",
        "day-in-the-life": "one day, hour by hour, each moment showing a fact",
        "rewind": "start at the outcome and work back to what caused it",
    },
    "opening": {
        "try-it-now": "the viewer is asked to do or recall something",
        "everyday-scene": "a small ordinary moment with 'you' or people you know",
        "mystery-event": "something strange happened, no explanation yet",
        "striking-fact": "a surprising number or fact stated first",
        "wrong-belief": "what almost everyone thinks, about to be overturned",
        "mid-action": "dropped into a tense moment already under way",
        "history-moment": "a dated scene from the past",
    },
    "ending": {
        "viewer-question": "the last point is something to ask or think about, also when worded as 'ask yourself'",
        "practical-action": "advice to do something in real life; ends on no question",
        "verdict": "a direct answer or ruling, stated and stopped",
        "new-twist": "one last fact that changes the picture",
        "open-mystery": "what is still unknown, as a statement",
        "story-resolution": "what finally happened to the person in the story",
        "final-image": "a quiet closing picture that echoes the idea",
        SHORT_ONLY: "shorts only: unfinished sentence that runs into the first line",
    },
    "opening place": {
        "home": "any room or yard of a house", "school": "class, campus, library",
        "workplace": "office, shop floor, field work", "street": "road, sidewalk, market",
        "transport": "vehicle, station, airport", "nature": "forest, sea, mountain, sky",
        "lab-clinic": "laboratory or medical room", "public-venue": "cafe, mall, stadium, stage, museum",
        "historical": "a past era", "inside": "inside a body, brain or object",
    },
    "main visual device": {
        "quantity-crowd": "rows of figures", "clock-timeline": "clock or timeline", "map": "map",
        "cutaway": "cutaway of a body or machine", "case-board": "evidence board or case file",
        "split-compare": "side by side panels", "scale-meter": "ruler, gauge or balance",
        "transformation": "one object that changes through the video", "doors-paths": "doors, paths or choices",
        "lineup-stage": "characters or theories on a stage or line-up", "diagram-other": "any other diagram",
    },
    "sign-off": {"thanks": "thanks for watching", "send-off": "a wish or see-you, no thanks",
                 "none": "ends on the content"},
}


def has_fingerprint(text):
    return re.search(r"^## [^\n]*Fingerprint[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)


def fingerprint(text):
    section = has_fingerprint(text)
    lines = re.findall(r"^[ \t]*-?[ \t]*\**([A-Za-z][A-Za-z -]*?)\**[ \t]*:\**[ \t]*(.+?)[ \t]*$",
                       section.group(1) if section else text, re.M)
    return {key.lower(): value.strip("`*. ").lower() for key, value in lines}


def sets_of(fp):
    return [s.strip().replace(" ", "-") for s in fp.get("sets", "").split(",") if s.strip()]


def history(root, skip):
    """Finished videos as (folder, fingerprint), oldest first, and those without one."""
    done, missing = [], []
    folders = [p for p in Path(root).iterdir() if p.name.isdigit() and p.name not in skip]
    for folder in sorted(folders, key=lambda p: int(p.name)):
        summary = folder / "summary.md"
        if not (folder / "out" / "final.mp4").exists() or not summary.exists():
            continue
        text = summary.read_text(encoding="utf-8")
        if has_fingerprint(text):
            done.append((folder.name, fingerprint(text)))
        else:
            missing.append(folder.name)
    return done, missing


def blocked(done):
    """Per field: values used in the last WINDOW videos that had a choice there."""
    off = {}
    for field, menu in MENUS.items():
        votes = [(n, fp) for n, fp in done
                 if not (field in ("ending", "sign-off") and fp.get("ending") == SHORT_ONLY)]
        used = {fp[field]: n for n, fp in votes[-WINDOW:] if fp.get(field) in menu}
        choices = [v for v in menu if v != SHORT_ONLY]
        if all(v in used for v in choices):  # menu ran out: the least recently used is allowed
            last = {fp.get(field): i for i, (_, fp) in enumerate(votes)}
            del used[min(choices, key=last.get)]
        off[field] = used
    off["sets"] = {s: n for n, fp in done[-WINDOW:] for s in sets_of(fp)}
    return off


def print_menu(off):
    for field, menu in MENUS.items():
        print(f"\n{field}:")
        for value, meaning in menu.items():
            used = off.get(field, {}).get(value)
            print(f"  [{'OFF, video ' + used if used else 'ok'}] {value}: {meaning}")
    print("\nsets: up to 4 main places, short lowercase English names (living-room, classroom, cafe)")
    if off.get("sets"):
        print("  OFF: " + ", ".join(sorted(off["sets"])))


def check(labels, off):
    problems = []
    for field, menu in MENUS.items():
        value = labels.get(field)
        if value not in menu:
            problems.append(f"{field}: missing" if value is None else f"{field}: {value!r} is not on the menu")
        elif value in off[field]:
            problems.append(f"{field}: {value} repeats video {off[field][value]}")
    if not sets_of(labels):
        problems.append("sets: missing")
    return problems + [f"sets: {s} repeats video {off['sets'][s]}" for s in sets_of(labels) if s in off["sets"]]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root", nargs="?")
    ap.add_argument("--check", metavar="FILE")
    ap.add_argument("--skip", action="append", default=[])
    ap.add_argument("--menu", action="store_true")
    args = ap.parse_args()
    if args.menu:
        print_menu({})
        return 0
    if not args.root or not Path(args.root).is_dir():
        ap.error("give the explainer directory")
    done, missing = history(args.root, args.skip)
    if missing:
        print(f"WARNING: finished videos with no fingerprint, not counted: {', '.join(missing)}")
    if not args.check:
        print(f"finished videos counted: {', '.join(n for n, _ in done) or 'none'}")
        print_menu(blocked(done))
        return 0
    problems = check(fingerprint(Path(args.check).read_text(encoding="utf-8")), blocked(done))
    print("\n".join(problems) or "OK: nothing repeats the last videos")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
