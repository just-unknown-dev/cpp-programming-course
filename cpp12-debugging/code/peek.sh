#!/usr/bin/env bash
# Read 4 bytes of a running program's memory: peek.sh <program> <address>
dd if="/proc/$(pidof "$1")/mem" bs=1 skip=$(($2)) count=4 status=none | od -An -tx1
