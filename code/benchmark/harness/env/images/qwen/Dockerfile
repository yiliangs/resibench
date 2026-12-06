# Qwen Code at a pinned version on the shared base. The version is the one current on npm on
# 2026-11-22 (agent judgment: the newest release when the image was first built); a new version
# is a new image and is recorded per run (bench.py records the agent version and the image id).
FROM frontier-bench/base
RUN npm install -g @qwen-code/qwen-code@0.28.4 && npm cache clean --force
