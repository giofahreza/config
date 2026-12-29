#!/bin/bash
# desk.sh start <state dir> <WxH> <command...>   private virtual screen with a window manager, then the app, maximised; the app's settings live in <state dir>/home
# desk.sh shot  <state dir> <file.png>           what is on it now
# desk.sh stop  <state dir>
set -e; C=$1; D=$(realpath -m "$2"); shift 2; mkdir -p $D/home
stop(){ for p in app wm x; do [ -f $D/$p.pid ] && kill -- -$(cat $D/$p.pid) 2>/dev/null; rm -f $D/$p.pid; done; true; }
case $C in
stop) stop;;
shot) DISPLAY=$(cat $D/display) ffmpeg -v error -y -f x11grab -i $(cat $D/display) -frames:v 1 "$1"; echo "$1";;
start)
  S=$1; shift; stop; n=90; while [ -e /tmp/.X11-unix/X$n ] || [ -e /tmp/.X$n-lock ]; do n=$((n+1)); done; echo :$n > $D/display; echo $S > $D/size
  export DISPLAY=:$n HOME=$D/home XDG_CONFIG_HOME=$D/home/.config XDG_DATA_HOME=$D/home/.local/share XDG_CACHE_HOME=$D/home/.cache; unset WAYLAND_DISPLAY DBUS_SESSION_BUS_ADDRESS
  setsid Xvfb :$n -screen 0 ${S}x24 -nolisten tcp >$D/x.log 2>&1 & echo $! > $D/x.pid; sleep 1
  setsid openbox >$D/wm.log 2>&1 & echo $! > $D/wm.pid
  setsid "$@" >$D/app.log 2>&1 & echo $! > $D/app.pid
  for i in $(seq 60); do sleep .5; W=$(xdotool search --onlyvisible --name '.+' 2>/dev/null | while read w; do eval $(xdotool getwindowgeometry --shell $w); [ $WIDTH -gt 500 ] && [ $WIDTH -le ${S%x*} ] && xdotool getwindowname $w | grep -qvi openbox && echo $w; done | tail -1); [ -n "$W" ] && break; done
  [ -n "$W" ] || { echo "no window appeared, see $D/app.log"; tail -5 $D/app.log; exit 1; }
  sleep 2; xdotool windowactivate --sync $W windowmove $W 0 0 windowsize $W ${S/x/ }; sleep 1; echo "display :$n, window \"$(xdotool getwindowname $W)\"";;
esac
