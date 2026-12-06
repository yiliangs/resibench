# The agents' only way out: tinyproxy, CONNECT to port 443 of the domains in /etc/tinyproxy/allowlist.txt,
# every other request refused (FilterDefaultDeny). The image holds no list: setup-wsl.sh runs one
# proxy per vendor with that vendor's images/<vendor>/allowlist.txt mounted read-only there.
FROM ubuntu:24.04@sha256:73b999393d07f2bf65a40373778a44dc9a6d54ad7718d29247d8ff9413c4d6a8
RUN apt-get update && apt-get install -y --no-install-recommends tinyproxy && rm -rf /var/lib/apt/lists/*
COPY images/proxy/tinyproxy.conf /etc/tinyproxy/tinyproxy.conf
USER tinyproxy
CMD ["tinyproxy", "-d", "-c", "/etc/tinyproxy/tinyproxy.conf"]
