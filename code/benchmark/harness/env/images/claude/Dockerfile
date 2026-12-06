# Claude Code at a pinned version on the shared base. The version is the one current on
# 2026-11-17 (agent judgment: the newest release when the image was first built); a new version
# is a new image and is recorded per run (bench.py records the agent version and the image id).
FROM frontier-bench/base
RUN npm install -g @anthropic-ai/claude-code@2.1.326 && npm cache clean --force
# No self-update mid-batch, and no telemetry or error reporting to hosts outside the allow list.
ENV DISABLE_AUTOUPDATER=1 CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1
