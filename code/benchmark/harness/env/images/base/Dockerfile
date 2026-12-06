# The tool set every vendor's agent gets (the first author, 2026-11-16: Python 3 with NumPy and Shapely,
# Node.js 24): Ubuntu 24.04 pinned by digest, its archive's python3-numpy 1.26.4 and
# python3-shapely 2.0.3, Node.js 24.22.3 from nodejs.org checked against its SHASUMS256.txt, and
# the user "agent" (uid 1000) the agent runs as.
# The archive's python3-matplotlib and python3-pil are added (author decision, 2026-12-02: the
# agent can draw the plan and look at it, since the prompt of the tools cells invites it to write
# code that draws the layout, and the condition tests the upper limit of the agent), with NumPy
# and Shapely held at the versions installed before them (agent judgment: the new packages must
# not move the agent's geometry libraries).
#
# The grader of the explicit-grader cell has its own libraries in /opt/grader-site, readable by
# root only, which only the grade command (grader_tool.py) puts on its path: the versions the bench
# grades every final answer with on Windows (numpy 2.4.2, scipy 1.17.1, shapely 2.1.2 on
# 2026-11-17), so a mid-run grade and the final grade agree. The agent's Shapely 2.0.3 lacks
# maximum_inscribed_circle, which the room proportion check calls (smoke run of 2026-11-17).
FROM ubuntu:24.04@sha256:73b999393d07f2bf65a40373778a44dc9a6d54ad7718d29247d8ff9413c4d6a8 AS grader
RUN apt-get update && apt-get install -y --no-install-recommends python3-pip \
 && pip install --no-cache-dir --break-system-packages --target /opt/grader-site \
        numpy==2.4.2 scipy==1.17.1 shapely==2.1.2

FROM ubuntu:24.04@sha256:73b999393d07f2bf65a40373778a44dc9a6d54ad7718d29247d8ff9413c4d6a8
RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates python3 \
        python3-numpy=1:1.26.4+ds-6ubuntu1 python3-shapely=2.0.3-1build2 \
        python3-matplotlib python3-pil sudo xz-utils \
 && rm -rf /var/lib/apt/lists/*
COPY --from=grader /opt/grader-site /opt/grader-site
RUN chmod 0700 /opt/grader-site

ADD --checksum=sha256:4f2b175a6d53a5c617a80dba2676238a0688cef28c6da4eba35c7d844e66fcfb \
    https://nodejs.org/dist/v24.22.3/node-v24.22.3-linux-x64.tar.xz /tmp/node.tar.xz
RUN tar -xJf /tmp/node.tar.xz -C /usr/local --strip-components=1 \
        --exclude='*/CHANGELOG.md' --exclude='*/README.md' --exclude='*/LICENSE' \
 && rm /tmp/node.tar.xz

RUN userdel --remove ubuntu \
 && useradd --create-home --uid 1000 --shell /bin/bash agent \
 && install -d -o agent -g agent /home/agent/work
COPY --chmod=0755 images/base/bench-exec /usr/local/bin/bench-exec
