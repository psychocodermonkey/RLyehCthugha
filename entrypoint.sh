#!/bin/sh

set -eu

# Initialize mounted storage directories.
mkdir -p /upload /output

chown cthugha:cthugha /upload /output

chmod 0775 /upload
chmod 0755 /output

# Launch RLyehCthugha as PID 1.
exec python3 /app/cthugha.py
