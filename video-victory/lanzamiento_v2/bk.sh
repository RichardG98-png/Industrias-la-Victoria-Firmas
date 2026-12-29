S=/tmp/claude-0/s/292899439173/scratchpad; R=/home/user/Industrias-la-Victoria-Firmas; B=$R/video-victory/lanzamiento_v2/respaldo_final; mkdir -p $B
while true; do n=0; for k in $(seq 0 30 870); do o=$B/$(printf %03d $k).mkv; [ -f $o ] && continue; c=0; for f in $(seq $k $((k+29))); do [ -f $S/fr/$(printf %03d $f).png ] && c=$((c+1)); done; [ $c = 30 ] || continue
 nice ffmpeg -v error -y -framerate 30 -start_number $k -i $S/fr/%03d.png -frames:v 30 -threads 1 -c:v libx264rgb -preset medium -crf 14 $B/tmp.mkv && mv $B/tmp.mkv $o && n=1; done
if [ $n = 1 ]; then cd $R && git add video-victory/lanzamiento_v2/respaldo_final && git commit -qm "Back up final render frames

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01CjvzKED7rZnDLd5iUaM1Ek" && git push -q origin claude/laughing-lovelace-c42vj6; fi
[ $(ls $B/*.mkv 2>/dev/null | wc -l) = 30 ] && break; sleep 600; done; du -sh $B
