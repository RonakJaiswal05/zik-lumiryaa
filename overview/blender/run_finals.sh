B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; D='C:/Users/HP/AppData/Local/Temp/claude/s/046638664533/scratchpad/bl'
for job in "warm A 1600 900 64" "warm B 1600 900 64" "morning A 1280 720 48" "noon A 1280 720 48" "night A 1280 720 48"; do
  set -- $job
  "$B" -b --factory-startup -P "$D/scene.py" -- $1 $2 $3 $4 $5 "$D/f_$1_$2.png" "$D/serum_label.png" "$D/jaali.png" 2>&1 | grep -E "Error|Traceback|RENDER_SECONDS" >> "$D/finals.log"
done
echo DONE >> "$D/finals.log"
