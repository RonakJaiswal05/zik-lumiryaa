# motion.sh <pair> [from] : every frame small on the processor at low priority -> out/motion/<pair>.mp4 + a strip of all frames + the jump between neighbours
cd "$(dirname "$0")"; p=$1; o="$(pwd -W)/out/motion/$p"; mkdir -p "out/motion/$p"
powershell -NoProfile -Command "\$x=Start-Process 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -ArgumentList '-b','-t','6','--factory-startup','-P','$(pwd -W)/lab_kit.py','--','$p','CPU','all','480','12','$o' -NoNewWindow -PassThru -RedirectStandardOutput 'out/motion/$p.log' -RedirectStandardError 'out/motion/$p.err'; \$x.PriorityClass='BelowNormal'; \$x.WaitForExit()"
grep -cE "LABFRAME" out/motion/$p.log; grep -E "Traceback|Error" out/motion/$p.log out/motion/$p.err | head -3
ffmpeg -v error -y -framerate 26 -i "out/motion/$p/f_%04d.png" -vf format=yuv420p -crf 14 out/motion/$p.mp4
ffmpeg -v error -y -i "out/motion/$p/f_%04d.png" -vf "crop=300:240:90:10,scale=200:-1,tile=13x6" -frames:v 1 out/motion/${p}_all.png
ffmpeg -v error -i "out/motion/$p/f_%04d.png" -vf "tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-" -f null - | grep YAVG | cut -d= -f2 | awk '{printf "%d:%.2f ",NR,$1-16*0}END{print ""}'
