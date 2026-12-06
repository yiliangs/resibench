"""Claude Code adapter: one headless `claude -p` process per run in the image frontier-bench/claude
(env/images/claude/Dockerfile, the pinned CLI version), ported from the pilot driver.

The process keeps the Claude Code default system prompt and drops the user's context:

  --setting-sources ""                     no user, project or local settings: no CLAUDE.md, no
                                           hooks, no output style, no plugins
  --strict-mcp-config                      no MCP servers, the claude.ai connectors included
  --settings {"autoMemoryEnabled": false}  no memory index and no memory section in the prompt
  --disallowedTools WebFetch,WebSearch,... no web tool in any cell (task-spec Section 7) and no tool
                                           that acts outside the run (OUTSIDE_TOOLS)
  once mode                                Write only, into the work folder only: --tools Write,
                                           --allowedTools "Edit(./**)", --permission-mode dontAsk.
                                           File writes match Edit rules and a bare Write rule allows
                                           any path (code.claude.com/docs/en/permissions); probed on
                                           CLI 2.1.325, 2026-11-16: a write outside is denied
  tools mode                              every other built-in tool (--permission-mode bypassPermissions)
  --model, --effort                        config "model" and "effort", default MODEL and EFFORT
                                           (clause:C-MODEL, clause:C-EFFORT)

The prompt goes on stdin. Config: {"model": what --model takes, "effort"}, both optional. Credentials:
a long-lived subscription token from `claude setup-token`, kept outside the repository at
~/.config/frontier-bench/claude-oauth-token.txt, goes into the fresh home of each run's container as a
file, and a shell reads it into CLAUDE_CODE_OAUTH_TOKEN just before exec, so the token is never on a
command line, in launch.json or in the ledger. The token does not refresh, so a container never holds
a refreshed login that dies with it (the first author, 2026-11-17; the copied ~/.claude/.credentials.json it
replaced refreshed inside the container and lost the new token).
"""
from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path

from contract import Adapter, Launch

MODEL = "claude-opus-5-5"
EFFORT = "high"
WEB_TOOLS = ("WebFetch", "WebSearch")
# Tools that start or schedule work outside the run's container or after the run ends (clause:C-NO-OUTSIDE-TOOLS);
# every name is in the tool list CLI 2.1.326 recorded in a smoke run, 2026-11-20.
# A list, not a tuple, so it equals the TOML list the clause binds.
OUTSIDE_TOOLS = ["RemoteTrigger", "CronCreate", "CronDelete", "CronList", "ScheduleWakeup"]
DISALLOWED = [*WEB_TOOLS, *OUTSIDE_TOOLS]
ONCE_ALLOW = "Edit(./**)"   # file writes under the working directory only; see the module docstring
TOKEN_LOCAL = Path.home() / ".config" / "frontier-bench" / "claude-oauth-token.txt"
TOKEN_HOME = ".claude/oauth-token"   # relative to the container home
WITH_TOKEN = 'CLAUDE_CODE_OAUTH_TOKEN="$(tr -d " \\r\\n" < "$HOME/%s")" exec "$@"' % TOKEN_HOME
LIMIT_RE = re.compile(r"hit your\b.{0,60}?\blimit|\b429\b|rate_limit_error", re.I | re.S)
RESET_RE = re.compile(r"resets?\s+(?:at\s+)?([^\n|·]+)", re.I)


def events(transcript):
    out = []
    for ln in transcript.splitlines():
        try:
            out.append(json.loads(ln))
        except ValueError:
            pass
    return out


def summary(evs):
    init = next((e for e in evs if e.get("type") == "system" and e.get("subtype") == "init"), {})
    res = next((e for e in reversed(evs) if e.get("type") == "result"), {})
    rl = [e.get("rate_limit_info") or {} for e in evs if e.get("type") == "rate_limit_event"]
    rejected = [r for r in rl if r.get("status") == "rejected"]
    return {"init": init, "result": res, "resets_at": rejected[-1].get("resetsAt") if rejected else None}


class Agent(Adapter):
    name = "claude"
    image = "frontier-bench/claude"

    def home_files(self, config):
        if not TOKEN_LOCAL.is_file():
            raise FileNotFoundError(f"no Claude Code token at {TOKEN_LOCAL}: run `claude setup-token` "
                                    "and save the printed token there")
        return {TOKEN_HOME: TOKEN_LOCAL}

    def launch(self, spec):
        p = spec.policy
        argv = ["sh", "-c", WITH_TOKEN, "sh", "claude", "-p", "--model", spec.config.get("model", MODEL),
                "--effort", spec.config.get("effort", EFFORT),
                "--setting-sources", "", "--strict-mcp-config",
                "--settings", json.dumps({"autoMemoryEnabled": False}),
                "--output-format", "stream-json", "--verbose"]
        if p.shell:
            argv += ["--permission-mode", "bypassPermissions"]
        else:
            argv += ["--tools", "Write", "--allowedTools", ONCE_ALLOW, "--permission-mode", "dontAsk"]
        argv += ["--disallowedTools", ",".join(DISALLOWED)]
        return Launch(argv, dict(spec.env), spec.prompt)

    def version_argv(self, config):
        return ["claude", "--version"]

    def usage(self, transcript):
        """Token and cost figures come from the result event only. A run stopped at the time limit
        has none, so they are null: the assistant events' usage is a snapshot taken when each
        message starts (output_tokens 8 against 34,770 in the result, smoke run 2026-11-16)."""
        s = summary(events(transcript))
        res, init = s["result"], s["init"]
        if not res and not init:
            return None
        u = res.get("usage") or {}
        return {"session_id": init.get("session_id") or res.get("session_id"), "model": init.get("model"),
                "tools": init.get("tools"), "num_turns": res.get("num_turns"),
                "duration_ms": res.get("duration_ms"), "result_subtype": res.get("subtype"),
                "is_error": res.get("is_error"), "input_tokens": u.get("input_tokens"),
                "cache_creation_input_tokens": u.get("cache_creation_input_tokens"),
                "cache_read_input_tokens": u.get("cache_read_input_tokens"),
                "output_tokens": u.get("output_tokens"), "total_cost_usd": res.get("total_cost_usd"),
                "model_usage": res.get("modelUsage"), "permission_denials": res.get("permission_denials")}

    def model_id(self, transcript):
        """The model of the stream's init event: what the CLI resolved --model to, or None when the
        stream has no init event."""
        return summary(events(transcript))["init"].get("model")

    def usage_limit(self, transcript, stderr):
        """Search only the texts that come from Claude Code, never the model's own output, so a 429
        in a coordinate cannot read as a usage limit."""
        s = summary(events(transcript))
        res = s["result"]
        xs = [stderr or ""]
        if res.get("is_error") or str(res.get("result") or "").startswith(("API Error", "You")):
            xs.append(str(res.get("result") or ""))
        if res.get("api_error_status") is not None:
            xs.append(f"HTTP {res['api_error_status']}")
        for t in xs:
            if t and LIMIT_RE.search(t):
                if s["resets_at"]:
                    return datetime.fromtimestamp(s["resets_at"]).astimezone().isoformat(timespec="minutes")
                m = RESET_RE.search(t)
                return m.group(1).strip() if m else ""
        return None
