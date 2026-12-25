# rimette il progetto e la casa come appena nati (cartelle nuove, le vecchie restano di lato)
cd /tmp/claude-0/s/221577547265/scratchpad/guscio-vero/prove; mkdir -p vecchie; mv vera/casa vecchie/casa-$(date +%s%N) 2>/dev/null; mkdir vera/casa; mv vera/lavoro vecchie/lavoro-$(date +%s%N); git clone -q vera/origine.git vera/lavoro; git -C vera/lavoro remote set-url origin /mnt/origine.git
