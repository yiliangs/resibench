# Codex CLI at a pinned version on the shared base. The version is the one current on npm on
# 2026-11-21 (agent judgment: the newest release when the image was first built); a new version
# is a new image and is recorded per run (bench.py records the agent version and the image id).
FROM frontier-bench/base
RUN npm install -g @openai/codex@0.171.0 && npm cache clean --force
