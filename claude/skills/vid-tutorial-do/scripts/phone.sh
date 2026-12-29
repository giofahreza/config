#!/bin/bash
# phone.sh start <state dir>            own emulator (1080x2280, no window), clean status bar. Never use an emulator that was already running: it is someone's work.
# phone.sh app   <state dir> <package>  start the app like new: its data cleared, notifications allowed
# phone.sh route <state dir> <ip> <port>  let the phone reach a server on this computer's 127.0.0.1:<port> as http://<ip>:<port> (an example address for the video)
# phone.sh stop  <state dir>
C=$1; D=$(realpath -m "$2"); mkdir -p $D; SDK=${ANDROID_HOME:-$HOME/Android/Sdk}; N=$(cat $D/serial 2>/dev/null); a(){ adb -s $N "$@"; }
case $C in
start)
  I=$(cd $SDK && ls -d system-images/*/google_apis/x86_64 | sort -V | tail -1); [ -n "$I" ] || { echo "no google_apis x86_64 system image"; exit 1; }
  mkdir -p $D/avd/tut.avd; printf "avd.ini.encoding=UTF-8\npath=$D/avd/tut.avd\ntarget=$(echo $I | cut -d/ -f2)\n" > $D/avd/tut.ini
  printf "AvdId=tut\nabi.type=x86_64\nhw.cpu.arch=x86_64\nhw.cpu.ncore=4\nhw.gpu.enabled=yes\nhw.gpu.mode=swiftshader_indirect\nhw.keyboard=yes\nhw.lcd.density=440\nhw.lcd.height=2280\nhw.lcd.width=1080\nhw.ramSize=2048\ndisk.dataPartition.size=2G\nimage.sysdir.1=$I/\ntag.id=google_apis\nPlayStore.enabled=no\n" > $D/avd/tut.avd/config.ini
  p=5590; while adb devices | grep -q emulator-$p || ss -ltn | grep -q ":$p "; do p=$((p+2)); done; N=emulator-$p; echo $N > $D/serial
  ANDROID_AVD_HOME=$D/avd ANDROID_SDK_ROOT=$SDK setsid $SDK/emulator/emulator -avd tut -port $p -no-window -no-audio -no-boot-anim -no-snapshot -gpu swiftshader_indirect >$D/emulator.log 2>&1 </dev/null &
  for i in $(seq 100); do sleep 1; [ "$(a shell getprop sys.boot_completed 2>/dev/null | tr -d '\r')" = 1 ] && break; done; [ $i = 100 ] && { tail -5 $D/emulator.log; exit 1; }
  a root >/dev/null; sleep 2; a wait-for-device
  a shell "settings put system screen_off_timeout 1800000; settings put secure show_ime_with_hard_keyboard 1; settings put secure immersive_mode_confirmations confirmed; settings put global sysui_demo_allowed 1; settings put system accelerometer_rotation 0; svc power stayon true
d='am broadcast -a com.android.systemui.demo -e command'; \$d enter; \$d clock -e hhmm 1900; \$d notifications -e visible false; \$d network -e wifi show -e level 4 -e fully true; \$d network -e mobile hide; \$d battery -e level 90 -e plugged false" >/dev/null
  echo "$N ready";;
app) a shell pm clear $3 >/dev/null; a shell pm grant $3 android.permission.POST_NOTIFICATIONS 2>/dev/null
  a shell am start -W -n $(a shell cmd package resolve-activity --brief $3 | tail -1) | grep -E "Status|Error";;
route) a shell "ip route replace default via 10.0.2.2 dev wlan0 onlink table wlan0; iptables -t nat -A OUTPUT -d $3 -p tcp --dport $4 -j DNAT --to-destination 10.0.2.2:$4" && echo "http://$3:$4 -> 127.0.0.1:$4";;
stop) a emu kill; rm -rf $D/avd $D/serial;;
esac
