#!/usr/bin/env python3
"""render.py <post-dir>: draws <post-dir>/post.json (+ shots/) into <post-dir>/out/."""
import json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

skill = Path(__file__).resolve().parent
post_dir = Path(sys.argv[1]).resolve()
post = json.loads((post_dir / "post.json").read_text())
modules = Path(os.environ.get("REMOTION_NODE_MODULES",
    Path.home() / "dev/yow/animated-content-ai/templates/node_modules"))
if not (modules / ".bin/remotion").exists():
    sys.exit(f"No Remotion in {modules}; set REMOTION_NODE_MODULES")

out = post_dir / "out"
out.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp)
    for name in ("src", "public"):
        shutil.copytree(skill / "template" / name, work / name)
    shutil.copy(skill / "template/tsconfig.json", work)
    if (post_dir / "shots").is_dir():
        shutil.copytree(post_dir / "shots", work / "public/shots")
    (work / "node_modules").symlink_to(modules)
    slides = range(len(post["slides"])) if post["layout"] == "slides" else [None]
    for i in slides:
        props = {"post": post if i is None else {**post, "slide": i}}
        (work / "props.json").write_text(json.dumps(props))
        target = out / ("post.png" if i is None else f"slide-{i + 1}.png")
        run = subprocess.run([str(modules / ".bin/remotion"), "still", "src/index.ts", "Post",
            str(target), "--props=props.json"], cwd=work, capture_output=True, text=True)
        if run.returncode:
            sys.exit(run.stdout[-3000:] + run.stderr[-3000:])
        print(target)
