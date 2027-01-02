# usage: pv.sh "k:u,u k:u" ... each in own process
for k in "$@"; do python3 film.py still ${SZ:-540} $k 2>&1 | grep -v "^$" | tail -4; done
