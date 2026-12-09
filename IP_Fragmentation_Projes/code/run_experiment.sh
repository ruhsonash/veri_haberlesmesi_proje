#!/bin/bash
# IP Fragmentation deneyi: MTU x paket kaybi
# Kullanim: sudo bash code/run_experiment.sh
cd "$(dirname "$0")/.."
OUT=data/results.csv
SIZE=4000
N=1000
REPEAT=3

# Eski sonucu silmemek icin yedekle
[ -f $OUT ] && [ $(wc -l < $OUT) -gt 1 ] && cp $OUT data/results_backup_$(date +%H%M%S).csv

# Birlestirme tamponunu buyut, yarim paketleri 1 sn'de temizle
sysctl -w net.ipv4.ipfrag_high_thresh=268435456 > /dev/null
sysctl -w net.ipv4.ipfrag_low_thresh=201326592 > /dev/null 2>&1
sysctl -w net.ipv4.ipfrag_time=1 > /dev/null

echo "mtu,loss_pct,run,sent,received" > $OUT

for MTU in 1500 1000 576; do
  ip link set dev lo mtu $MTU
  for LOSS in 0 1 2 5 10; do
    for RUN in $(seq 1 $REPEAT); do
      tc qdisc del dev lo root 2>/dev/null
      if [ "$LOSS" != "0" ]; then
        tc qdisc add dev lo root netem loss ${LOSS}%
      fi
      sleep 2    # onceki olcumun yarim paketleri temizlensin
      python3 code/receiver.py > data/tmp_rx.txt &
      sleep 1
      python3 code/sender.py $N $SIZE > /dev/null
      wait
      RX=$(grep -o "[0-9]*" data/tmp_rx.txt)
      echo "$MTU,$LOSS,$RUN,$N,$RX" | tee -a $OUT
    done
  done
done

tc qdisc del dev lo root 2>/dev/null
ip link set dev lo mtu 65536
sysctl -w net.ipv4.ipfrag_time=30 > /dev/null
sysctl -w net.ipv4.ipfrag_high_thresh=4194304 > /dev/null
rm -f data/tmp_rx.txt
echo "BITTI -> $OUT"
