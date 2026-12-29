cd /tmp/claude-0/s/292899439173/scratchpad; rm -f fr/*.lock fr/*_tmp.png
# camisetas: ~8.5 GB por proceso -> uno solo con 4 hilos
for i in 1 2 3; do TH=4 python3 frun.py tee >> fr/l1 2>&1 && break; echo "retry tee $i"; rm -f fr/*.lock fr/*_tmp.png; done
for m in rest knit; do for i in 1 2 3 4 5 6; do
  python3 frun.py $m >> fr/l1 2>&1 & a=$!; sleep 5; python3 frun.py $m >> fr/l2 2>&1 & b=$!; wait $a; ra=$?; wait $b; rb=$?
  [ $ra = 0 ] && [ $rb = 0 ] && break; echo "retry $m $i ($ra $rb)"; rm -f fr/*.lock fr/*_tmp.png; done; done
ls fr/[0-9][0-9][0-9].png | wc -l
