#!/bin/bash
# Installs the L4S team's kernel and what aqmt needs inside the VM, see README.md
set -e

here="$(dirname "$(readlink -f "$0")")"
data="${AQMT_VM_DIR:-$HOME/.local/share/aqmt-vm}"
kernel_url=https://github.com/L4STeam/linux-net-next/releases/download/upstream_l4steam-build/l4s-upstream_l4steam.zip

if [ ! -f "$data/dl/l4s-kernel.zip" ]; then
    curl -fL -o "$data/dl/l4s-kernel.zip.part" "$kernel_url"
    mv "$data/dl/l4s-kernel.zip.part" "$data/dl/l4s-kernel.zip"
fi
rm -rf "$data/kernel"
unzip -qo "$data/dl/l4s-kernel.zip" -d "$data/kernel"

until "$here/ssh.sh" true; do sleep 1; done

debs="$(cd "$data/kernel" && find . -name 'linux-image-*.deb' -o -name 'linux-headers-*.deb')"
tar -C "$data/kernel" -cf - $debs | "$here/ssh.sh" 'tar -xf -'

"$here/ssh.sh" "
    set -e
    cloud-init status --wait >/dev/null
    export DEBIAN_FRONTEND=noninteractive
    sudo apt-get update -q
    sudo apt-get install -yq docker.io docker-buildx docker-compose-v2 g++ libpcap-dev make
    sudo apt-get install -yq $(echo $debs)
    sudo usermod -aG docker ubuntu

    # keeps fq_codel out of use, so that our version can replace it
    echo net.core.default_qdisc=pfifo_fast | sudo tee /etc/sysctl.d/99-aqmt.conf
    # containers can only use DCTCP when it is listed here
    # (the setting is ignored at boot unless the module is loaded first)
    echo tcp_dctcp | sudo tee /etc/modules-load.d/aqmt.conf
    echo 'net.ipv4.tcp_allowed_congestion_control=reno cubic dctcp' | sudo tee -a /etc/sysctl.d/99-aqmt.conf"

# the connection may close before the command returns
"$here/ssh.sh" sudo reboot || true
