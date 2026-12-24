#!/bin/bash
# go.sh n name... : makes the named pictures, n at a time; skips those already there
cd "C:/Users/HP/AppData/Local/Temp/claude/s/046638664533/scratchpad/ap2"; N=$1; shift
one(){ [ -f "$1.png" ] && { echo "$1 there"; return; }; mkdir -p "w_$1"; for r in $(cat $1.refs); do cp $r "w_$1/"; done; I=""; for r in $(cat $1.refs); do I="$I -i $r"; done
 (cd "w_$1"; timeout 540 codex exec --skip-git-repo-check -s workspace-write -C . $I -o out.txt - < "../$1.txt" > log.txt 2>&1); if [ -f "w_$1/$1.png" ]; then mv "w_$1/$1.png" .; echo "$1 ok $(date +%H:%M:%S)"; else echo "$1 NONE $(tail -3 w_$1/log.txt | tr '\n' ' ' | cut -c1-300)"; fi; }
export -f one; printf '%s\n' "$@" | xargs -P $N -I{} bash -c 'one {}'
