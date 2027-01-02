# st.sh out.jpg width k:.. k:..   stills of several shots, joined
o=$1;w=$2;shift 2;L="";for a in "$@";do python3 film.py still $w $a 2>&1 | grep -vE "^drape" | tail -4;L="$L ${a%%:*}";done;python3 m.py $o $L
