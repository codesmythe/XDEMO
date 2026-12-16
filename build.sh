#!/bin/bash
# Build XDEMO.COM. Needs z88dk.
set -e
cd "$(dirname "$0")"

if ! command -v zcc >/dev/null; then
    echo "zcc not found. Install z88dk and make sure it is in your PATH."
    echo "https://github.com/z88dk/z88dk"
    exit 1
fi

zcc +cpm -O2 -create-app xdemo.c xlow.asm -o XDEMO.COM
rm -f XDEMO.map
ls -l XDEMO.COM
