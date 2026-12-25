#!/bin/bash
# uso: chat.sh <casa> <progetto> <messaggi...> · monta le due cartelle fuori dalla scratchpad, solo per questo processo
C=$1; R=$2; shift 2; P=/tmp/claude-0/s/221577547265/scratchpad/guscio-vero/prove
mkdir -p $C
exec unshare -m bash -c 'mount --bind "$0" /mnt && mkdir -p /mnt/casa /mnt/lavoro; git config --global safe.directory "*" && exec timeout 100 python3 -I '$P'/aperta.py /mnt/casa /mnt/lavoro '$P' "$@"' "$C" "$@"
