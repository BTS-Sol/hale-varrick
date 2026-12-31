#!/bin/bash
# final.sh <parallel> <samples> scene[@res[@p]] ... : resumable final renders (default 960 px, @p = portrait)
cd "$(dirname "$0")"; export SMP=$2; n=$1; shift 2; export L=$HOME/.hv-render/log; mkdir -p $L
one(){ IFS=@ read -r s r p <<<"$1"; o=$s${p:+-p}; ${BPY:-python} render.py $s --skip --res ${r:-960} --samples $SMP ${p:+--portrait} > $L/$o.txt 2>&1; echo "$o $(ls $HOME/.hv-render/out/$o | wc -l) frames, errors: $(grep -c Traceback $L/$o.txt)"; }
export -f one; printf '%s\n' "$@" | xargs -P $n -I{} bash -c 'one {}'
