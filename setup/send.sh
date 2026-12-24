#!/bin/sh
# Rebuild the pre-launch theme and send what changed to the two UNPUBLISHED themes. Never the live one (theme_files.mjs refuses it).
export OPT_OUT_INSTRUMENTATION=true
# one at a time: wait up to three minutes for another run, then go ahead (a lock that old was left by a run that died)
n=0; until mkdir setup/.send.lock 2>/dev/null; do n=$((n+1)); [ $n -gt 90 ] && break; sleep 2; done
trap 'rmdir setup/.send.lock 2>/dev/null' EXIT INT TERM
node setup/build_inline_css.mjs > /dev/null || { echo "STOP: the inline styles were not built, nothing sent"; exit 1; }
python setup/build_prelaunch_theme.py > /dev/null || exit 1
( node setup/theme_files.mjs diff 192910295318 theme setup/full.files.json | head -1; node setup/theme_files.mjs push 192910295318 theme setup/full.files.json 2>&1 | grep -v UNPUBLISHED ) &
( node setup/theme_files.mjs diff 193258455318 theme_prelaunch setup/pre.files.json | head -1; node setup/theme_files.mjs push 193258455318 theme_prelaunch setup/pre.files.json 2>&1 | grep -v UNPUBLISHED ) &
wait
