#!/usr/bin/env bash
# Build the run environment of the vendor coding agents inside WSL 2 (Ubuntu 24.04): Docker
# Engine, the agents' internal network with its allow-list proxy, and the images. Every run is a
# new container of a vendor image (sandbox.py), deleted after the run; nothing of a run stays on
# this host.
#
# Run from Windows, which streams this folder in (Windows drives are not mounted here):
#   python -E benchmark/harness/sandbox.py setup
# The script is idempotent: a rerun rewrites the same files and rebuilds only what changed.
#
# Environment (the first author, 2026-11-17: one container per run, after Terminal-Bench/Harbor and METR):
#   1. Docker Engine (docker-ce) from Docker's apt repository, not Docker Desktop, which needs a
#      paid subscription in a company of the size of the authors' organisation (docs.docker.com/subscription/desktop-license).
#   2. Per vendor whose image folder holds an allowlist.txt (author decision, 2026-11-22: each
#      vendor's containers reach only that vendor's own API): an internal network (no route out)
#      for that vendor's agent containers, and a proxy container on that network and on the
#      default bridge: the only way out, CONNECT to port 443 of the domains in that vendor's
#      images/<vendor>/allowlist.txt, mounted read-only, every other request refused. The names
#      come from endpoints.tsv, which sandbox.py setup writes from sandbox.endpoints():
#      "frontier-agents" and "frontier-proxy" for Claude, "frontier-agents-<vendor>" and
#      "frontier-proxy-<vendor>" for the others.
#   3. Images: frontier-bench/base (Ubuntu 24.04 pinned by digest, Python 3 with NumPy and Shapely,
#      Node.js 24, user "agent"), one image per vendor adding its CLI at a pinned version
#      (images/<vendor>/Dockerfile), and frontier-bench/proxy, which holds no allow list.
#   4. /etc/wsl.conf: Windows drives not mounted, Windows interop off, Windows PATH not appended,
#      so nothing on this host reaches the repository. Takes effect after `wsl --shutdown`.
#   5. Removes the host-level environment of 2026-11-16 (user "bench", host tinyproxy, the
#      nftables egress table, host Node.js, NumPy and Shapely), which the containers replace.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
export DEBIAN_FRONTEND=noninteractive

# 5: remove the host-level environment of 2026-11-16, before Docker writes its own rules.
if nft list table inet bench_egress >/dev/null 2>&1; then nft delete table inet bench_egress; fi
systemctl disable --now --quiet nftables 2>/dev/null || true
printf '#!/usr/sbin/nft -f\n' > /etc/nftables.conf
if id bench >/dev/null 2>&1; then userdel --remove bench 2>/dev/null || true; fi
apt-get purge -y -qq tinyproxy tinyproxy-bin nodejs python3-numpy python3-shapely >/dev/null 2>&1 || true
rm -f /etc/apt/sources.list.d/nodesource.list /etc/apt/sources.list.d/nodesource.sources \
      /etc/apt/keyrings/nodesource.gpg /usr/share/keyrings/nodesource.gpg
apt-get autoremove -y -qq >/dev/null

# 1: Docker Engine (docs.docker.com/engine/install/ubuntu).
if ! command -v docker >/dev/null; then
    apt-get update -qq
    apt-get install -y -qq ca-certificates curl >/dev/null
    install -m 0755 -d /etc/apt/keyrings
    curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
    chmod a+r /etc/apt/keyrings/docker.asc
    echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" \
        > /etc/apt/sources.list.d/docker.list
    apt-get update -qq
    apt-get install -y -qq docker-ce docker-ce-cli containerd.io docker-buildx-plugin >/dev/null
fi
# Restarted, so that Docker rewrites its NAT rules (stopping nftables above flushes every rule).
systemctl enable --quiet docker
systemctl restart docker

# 3: images.
docker build -q -t frontier-bench/base -f "$HERE/images/base/Dockerfile" "$HERE" >/dev/null
docker build -q -t frontier-bench/proxy -f "$HERE/images/proxy/Dockerfile" "$HERE" >/dev/null
for d in "$HERE"/images/*/; do
    v="$(basename "$d")"
    case "$v" in base|proxy) continue ;; esac
    docker build -q -t "frontier-bench/$v" -f "$d/Dockerfile" "$HERE" >/dev/null
done

# 2: per vendor, the internal network and the proxy, recreated so that it runs the image just
# built with the list just copied. The list is copied out of this folder, which the next setup
# deletes, so that a proxy restarted after a reboot still finds its mount.
LISTS=/etc/frontier-bench/allowlist
install -d -m 0755 "$LISTS"
while read -r v net proxy <&3; do
    install -m 0644 "$HERE/images/$v/allowlist.txt" "$LISTS/$v.txt"
    docker network inspect "$net" >/dev/null 2>&1 || docker network create --internal "$net" >/dev/null
    docker rm -f "$proxy" >/dev/null 2>&1 || true
    docker run -d --name "$proxy" --restart unless-stopped --network bridge \
        -v "$LISTS/$v.txt:/etc/tinyproxy/allowlist.txt:ro" frontier-bench/proxy >/dev/null
    docker network connect "$net" "$proxy"
    echo "proxy $proxy on $net: $(wc -l < "$LISTS/$v.txt") allowed domain(s) of $v"
done 3< "$HERE/endpoints.tsv"

# 4: cut this host off from Windows.
cat > /etc/wsl.conf <<EOF
[boot]
systemd=true

[user]
default=user

[automount]
enabled=false
mountFsTab=false

[interop]
enabled=false
appendWindowsPath=false
EOF

echo "setup done: $(docker --version)"
docker images --format '{{.Repository}} {{.ID}}' 'frontier-bench/*'
