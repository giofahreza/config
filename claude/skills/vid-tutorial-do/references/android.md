# Recording an Android app

`T` is `${CLAUDE_SKILL_DIR}/../vid-tutorial-do/scripts`.

```
bash $T/phone.sh start <state>                          # own emulator, 1080x2280, clean status bar; about 30 s, 2 GB of memory
adb -s $(cat <state>/serial) install -r <x86_64 apk>
bash $T/phone.sh app   <state> <package>                # start it like new; run it again before every take
python3 $T/drive.py    <state> ls find:Continue type:demo key:BACK shot:a.png
bash $T/phone.sh stop  <state>
```

`<state>` is a folder in the scratch directory. Always pass the serial to adb: other emulators may be running and belong to other work. The apk must be x86_64 or universal; an arm64 one does not start here. Use the build the user names, else the newest release build in their project, and note its version.

## A server behind the app

Run a demo copy in the sandbox, never the user's real one (it holds their projects and sessions):

```
setsid nohup bash $T/sandbox.sh <home> --ro <folder with the program> /opt/app -- /opt/app/<program> ... </dev/null >host.log 2>&1 &
bash $T/phone.sh route <state> 192.168.1.10 <port>      # the phone then reaches it as http://192.168.1.10:<port>
```

`<home>` becomes `/home/demo`; put a small sample project there. Without `route` the only address is `10.0.2.2`, which would confuse viewers. Mark the address as an example in the video, and use a port nothing else listens on. When a screen shows an error such as 404, compare the versions of app and server first: an app newer than its server is the usual cause.

## Take

- `tap("name", "Text")` finds a control by its text or description at that moment, which survives layout shifts. Two controls can share a text (a label and its field): then use coordinates from `ls`.
- The keyboard covers the lower half. Press `BACK` once to close it before tapping a button there; a second `BACK` leaves the screen.
- Looking up a text takes 2 to 3 s and Android stops a recording after 178 s, so a take holds about 25 looked-up taps. Use coordinates for spots that never move. For the caret in an editor, tap just right of the character and press `DEL`.
- Passwords are typed on camera: use a demo one.
- Android shows no sign of touches; the video draws them from the log.
