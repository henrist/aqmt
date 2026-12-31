#!/bin/bash
# Runs a command in, or logs in to, the test VM
data="${AQMT_VM_DIR:-$HOME/.local/share/aqmt-vm}"
exec ssh -i "$data/id_ed25519" -p "${AQMT_VM_PORT:-2222}" \
    -o LogLevel=ERROR -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
    ubuntu@127.0.0.1 "$@"
