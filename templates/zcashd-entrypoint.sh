#!/bin/sh
set -eu

mkdir -p /data

exec zcashd -datadir=/data -conf=/data/zcash.conf -printtoconsole