#!/bin/bash
# go.sh n name[:v]... : makes the pictures, n at a time; a letter after ":" makes another version
cd "C:/Users/HP/AppData/Local/Temp/claude/s/046638664533/scratchpad/ap3"; N=$1; shift
one(){ b=${1%%:*}; v=${1#*:}; [ "$v" = "$1" ] && v=a; o=${b}_$v; [ -f "$o.png" ] && { echo "$o there"; return; }; mkdir -p w_$o; I=""; while read -r r || [ -n "$r" ]; do cp "$r" w_$o/in_$(basename $r); I="$I -i in_$(basename $r)"; done < $b.refs
 (cd w_$o; timeout 500 codex exec --skip-git-repo-check -s workspace-write -C . $I -o out.txt - < ../$b.txt > log.txt 2>&1); if [ -f w_$o/$b.png ]; then mv w_$o/$b.png $o.png; echo "$o ok $(date +%H:%M:%S)"; else echo "$o NONE $(tail -3 w_$o/log.txt | tr '\n' ' ' | cut -c1-300)"; fi; }
export -f one; printf '%s\n' "$@" | xargs -P $N -I{} bash -c 'one {}'
