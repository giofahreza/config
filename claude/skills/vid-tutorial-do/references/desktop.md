# Recording a desktop app, website or terminal

`T` is `${CLAUDE_SKILL_DIR}/../vid-tutorial-do/scripts`.

```
bash $T/desk.sh start <state> 2880x1620 <command...>     # hidden screen, app maximised, settings in <state>/home
bash $T/desk.sh shot  <state> <file.png>
python3 $T/drive.py   <state> tap:1163,474 "type:=B2-C2" key:Return wait:1 shot:a.png
bash $T/desk.sh stop  <state>
```

`<state>` is a folder in the scratch directory. Record at 2880x1620 with the app scaled to 150%, so that zooms stay sharp. There is no way to look up a button by name: read coordinates off a full-size screenshot (the picture you see may be scaled down) and check each with a click.

## Which app

Look for what is installed first. Excel is not available on Linux and Google Sheets needs a sign-in, so do not promise them.

- **Spreadsheets, documents:** ONLYOFFICE looks closest to Excel, and formulas behave the same. Take the `.deb` from its GitHub releases, compare the published SHA-256, and unpack it in the scratch folder with `bsdtar` (no install, about 1.1 GB). Tell the user which app is shown. Make the sample file with openpyxl: 22 pt text and tall rows, font Open Sans (the app has no Arial here and falls back to a typewriter font). Put it in `<state>/demo/` and start:

  ```
  bash $T/desk.sh start <state> 2880x1620 bash $T/sandbox.sh <state>/demo --ro <app>/opt/onlyoffice/desktopeditors /opt/oo -- \
    env LD_LIBRARY_PATH=/opt/oo QT_PLUGIN_PATH=/opt/oo QT_QPA_PLATFORM=xcb /opt/oo/DesktopEditors --force-scale=1.5 /home/demo/<file>
  ```
- **Websites and web apps:** a Chrome from `~/.cache/puppeteer/chrome/` with `--user-data-dir=<state>/home/chrome --no-first-run --force-device-scale-factor=1.5 --app=<url>`. A new profile, never the user's.
- **Terminal, command-line tools:** a terminal at a large font, with its shell inside `sandbox.sh`, so that the prompt says `demo` and no real path or name shows.

**A new home folder is not enough.** Apps also read the login name: ONLYOFFICE shows its first letter as an avatar. Run whatever can run there inside `sandbox.sh`, where the user is `demo`. For what cannot, look in every corner of the first screenshot.

A server the app needs runs inside `sandbox.sh` as well; see `android.md`.

## Take

`Desk` in `drive.py` moves the pointer smoothly, so leave `sec` at 0.5 to 0.8 for moves the viewer follows. Drag a spreadsheet's fill handle with `drag`; its end is logged as `<name>.`. After pressing Enter the selection moves down a cell: click the result again if it should be marked. The pointer hides what lies under it, so move it off a result (`d.move(x, y)`).

**A sheet the viewer must read.** Headings stand on the same side as their values: right over numbers, else a number seems to belong to the next column. ONLYOFFICE ignores the zoom stored in the file; click its + at the bottom right (2842,1592 at this size) ten times for 200% before the take. `d.scroll("down", 12, each=.2)` shows how long the list is.

**Claude Desktop** (official Linux beta, unpacked `.deb`) runs in `sandbox.sh` with `--no-sandbox --ozone-platform=x11 --force-device-scale-factor=1.5 --password-store=basic --disable-gpu`. The user signs in personally. Its home page shows the account's name and projects: open an incognito chat before the recorder starts. Answers differ between takes, so check every number against your own calculation.

**Formulas.** The suggestion list can catch Enter and add a function you did not type; the cell then stays in edit mode and later clicks do nothing. Type the closing bracket as its own `type` after a second, and look at a screenshot before Return during the rehearsal. After the take, read the formulas back from the saved file.

`sync` may give a small negative offset here; that is normal.
