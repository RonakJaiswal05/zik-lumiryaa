# prints: runner log lines, every 25th finished frame, a stall of 8 minutes, any error in a job log
cd "$(dirname "$0")/out" || exit 1
seen=$(wc -l < queue_log.txt); count(){ ls ../../nightcream_film/out/{night,serum,cleanser,spf}/{desk,phone}/f_*.png ../out/final/*/f_*.png 2>/dev/null | wc -l; }
last=$(count); idle=0; : > .err_seen
grep -lE "Traceback|[Oo]ut of memory|EXCEPTION|OPTIX_ERROR|CUDA error" log_*.txt 2>/dev/null | sort > .err_seen
while true; do
  n=$(wc -l < queue_log.txt); [ "$n" -gt "$seen" ] && { tail -n +$((seen+1)) queue_log.txt; seen=$n; }
  c=$(count); [ $((c/25)) -gt $((last/25)) ] && echo "frames so far: $c"
  if [ "$c" -eq "$last" ]; then idle=$((idle+1)); else idle=0; fi
  [ "$idle" -eq 32 ] && echo "WARNING: no new frame for 8 minutes"
  last=$c
  grep -lE "Traceback|[Oo]ut of memory|EXCEPTION|OPTIX_ERROR|CUDA error" log_*.txt 2>/dev/null | sort > .err_now
  cmp -s .err_now .err_seen || { comm -13 .err_seen .err_now | sed 's/^/ERROR in /'; cp .err_now .err_seen; }
  sleep 15
done
