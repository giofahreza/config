#!/bin/bash
# sandbox.sh <home dir> [--ro <path on this computer> <path inside>]... -- <command...>
# Runs a program as user "demo" in /home/demo on "laptop-demo". It sees the system programs and <home dir>, nothing of the real user:
# no projects, keys, sessions or name can reach the recording. The network is shared, so its ports are reachable on 127.0.0.1.
H=$(realpath "$1"); shift; X=(); while [ "$1" = --ro ]; do X+=(--ro-bind "$(realpath "$2")" "$3"); shift 3; done; shift
E=$H/.sandbox-etc; mkdir -p $E
printf 'root:x:0:0::/root:/bin/bash\ndemo:x:1000:1000:Demo:/home/demo:/bin/bash\n' > $E/passwd; printf 'demo:x:1000:\n' > $E/group
[ -f $H/.bashrc ] || printf 'PS1="\\[\\e[32m\\]demo\\[\\e[0m\\]:\\W$ "\n' | tee $H/.bashrc > $H/.bash_profile
[ -f $H/.gitconfig ] || printf '[user]\n name = Demo\n email = demo@example.com\n[init]\n defaultBranch = main\n' > $H/.gitconfig
exec bwrap --unshare-user --unshare-pid --unshare-uts --hostname laptop-demo --clearenv \
 --ro-bind /usr /usr --symlink usr/lib /lib --symlink usr/lib /lib64 --symlink usr/bin /bin --symlink usr/bin /sbin \
 --ro-bind /etc/ssl /etc/ssl --ro-bind-try /etc/ca-certificates /etc/ca-certificates --ro-bind-try /etc/fonts /etc/fonts --ro-bind-try /etc/resolv.conf /etc/resolv.conf \
 --ro-bind $E/passwd /etc/passwd --ro-bind $E/group /etc/group --proc /proc --dev /dev --tmpfs /tmp --ro-bind-try /tmp/.X11-unix /tmp/.X11-unix \
 --bind "$H" /home/demo --chdir /home/demo "${X[@]}" ${DISPLAY:+--setenv DISPLAY "$DISPLAY"} \
 --setenv HOME /home/demo --setenv USER demo --setenv PATH /usr/bin --setenv SHELL /bin/bash --setenv LANG C.UTF-8 --setenv TERM xterm-256color "$@"
