#!/bin/bash
# Boots the test VM with QEMU inside a container, see README.md
set -e

here="$(dirname "$(readlink -f "$0")")"
data="${AQMT_VM_DIR:-$HOME/.local/share/aqmt-vm}"
port="${AQMT_VM_PORT:-2222}"
image_url=https://cloud-images.ubuntu.com/releases/26.04/release/ubuntu-26.04-server-cloudimg-amd64.img

mkdir -p "$data/dl"
if [ ! -f "$data/dl/ubuntu-26.04.img" ]; then
    curl -fL -o "$data/dl/ubuntu-26.04.img.part" "$image_url"
    mv "$data/dl/ubuntu-26.04.img.part" "$data/dl/ubuntu-26.04.img"
fi
test -f "$data/id_ed25519" || ssh-keygen -q -t ed25519 -N '' -C aqmt-vm -f "$data/id_ed25519"

cat >"$data/user-data" <<EOF
#cloud-config
hostname: aqmt-vm
ssh_authorized_keys:
  - $(cat "$data/id_ed25519.pub")
EOF

docker build -q -t aqmt-vm "$here"
docker run -d --rm --name aqmt-vm \
    --device /dev/kvm \
    --network host \
    -e PORT="$port" \
    -v "$data:/vm" \
    aqmt-vm bash -c '
        set -e
        cd /vm
        test -f disk.qcow2 || qemu-img create -q -f qcow2 -b dl/ubuntu-26.04.img -F qcow2 disk.qcow2 40G
        cloud-localds seed.img user-data
        exec qemu-system-x86_64 -enable-kvm -cpu host -smp 8 -m 8G -nographic \
            -drive file=disk.qcow2,if=virtio \
            -drive file=seed.img,format=raw,if=virtio \
            -nic user,model=virtio-net-pci,hostfwd=tcp:127.0.0.1:$PORT-:22'
