"""Qwen Code adapter: one headless `qwen` process per run in the image frontier-bench/qwen
(env/images/qwen/Dockerfile, the pinned CLI version 0.28.4), on the QwenCloud Token Plan.

Qwen Code runs all four cells. The process gets a settings file of its own, written into the fresh
~/.qwen of the container just before exec (SETTINGS), and these flags:

  --auth-type openai, -m                 the QwenCloud Token Plan endpoint (BASE_URL) through the
                                         OpenAI-compatible provider entry the login writes, model
                                         config "model", default MODEL (clause:C-QWEN-MODEL)
  model.reasoningEffort (settings)       config "effort", default EFFORT (clause:C-QWEN-EFFORT)
  --approval-mode yolo                   no approval prompts: the container is the sandbox
  --output-format stream-json            one JSON event per line; the result event carries the usage
  --exclude-tools OUTSIDE_TOOLS,...      no tool that reaches a service outside the container or keeps
                                         state after the run, in any cell (clause:C-QWEN-NO-OUTSIDE-TOOLS),
                                         and no question tool: nobody answers in a headless run
  once mode                              --core-tools write_file and --exclude-tools AGENT_TOOLS, the
                                         built-ins core-tools leaves on (clause:C-QWEN-ONCE-TOOLS)
  tools mode                             every other built-in tool, sub-agents (agent) included; the
                                         built-in sub-agents claude-code and codex run the
                                         claude-agent-acp and codex commands, which the image does not
                                         hold and the proxy cannot fetch, so they fail if called

The settings turn off web search (tools.webSearch.enabled: on by default for a Token Plan key), the
managed memory and its extraction sub-agent (a second model request after the answer, with its own
file tools), usage statistics (Aliyun RUM and the models.dev catalog refresh), telemetry, update
checks and the IDE link. The launch environment turns off the CLI's 15-minute cap on one response
stream (LIFETIME_ENV "0"; default 900000 ms in CLI 0.28.4): in the smoke runs of 2026-11-22 qwen4-max
at high thought for over 15 minutes in one response of a once cell, and the CLI cut the stream with
ETIMEDOUT and restarted it from scratch, discarding the response, so the cell timed out with no
answer; the bench's time limit bounds the run instead. The variable, not the provider entry's
streamMaxLifetimeMs, sets the cap for an OpenAI provider (fake endpoint streaming for 45 s: the entry
at 10000 cut nothing, the variable at 10000 cut the stream even with the entry at 0). Basis: the tool list of every request recorded against a local fake
endpoint, CLI 0.28.4, 2026-11-22 (once: write_file only, one request; tools: edit, glob, grep_search,
notebook_edit, read_file, run_shell_command, skill, tool_call, tool_search, write_file, and behind
tool_search agent, enter_worktree, exit_worktree, get_goal, list_agents, monitor, record_artifact,
report_findings, send_message, task_stop, update_goal and zoom_image). In a once cell write_file takes
an absolute path and writes it anywhere the agent user may (probed: a file outside the work folder was
written); the container bounds it, unlike Claude's Edit(./**) rule, and with no shell nothing written
outside runs. The CLI sends reasoning_effort from the efforts the model's provider entry lists, and
moves an effort the entry does not list to a listed one without a warning (recorded request, CLI
0.28.4, 2026-11-22: with the qwen4-max entry low, medium, high and xhigh sent low, high, high and xhigh;
with the qwen3.8-max entry high sent xhigh). So each model carries the entry its login wrote
(CAPABILITIES), and launch refuses a model with no entry and an effort its entry does not list, so
that the effort recorded is the effort sent; EFFORT sends reasoning_effort "high" for MODEL.

The prompt goes on stdin. Config: {"model", "effort"}, both optional. Credentials: the Token Plan API
key, which does not refresh or rotate, kept outside the repository at
~/.config/frontier-bench/qwen-api-key.txt, goes into the fresh home of each run's container as a file,
and a shell reads it into KEY_ENV just before exec, so the key is never on a command line, in
launch.json or in the ledger.

Login (the first author's step): `qwen`, then /auth, QwenCloud Token Plan, paste the key; the CLI keeps it in
~/.qwen/settings.json under env.QWENCLOUD_TOKEN_PLAN_API_KEY. Copy it to the bench's file without
printing it, in PowerShell:

  New-Item -ItemType Directory -Force "$HOME\\.config\\frontier-bench" | Out-Null
  (Get-Content "$HOME\\.qwen\\settings.json" -Raw | ConvertFrom-Json).env.QWENCLOUD_TOKEN_PLAN_API_KEY |
      Set-Content -NoNewline "$HOME\\.config\\frontier-bench\\qwen-api-key.txt"

Smoke run, one floor per cell, from the repository root:

  python -E benchmark/harness/bench.py --vendor qwen --out benchmark/harness/runs/smoke-qwen
      --cells all --floors 45758 --seeds 1 --pool 1 --time-limit 1800

Then read the ledger rows: usage.model is qwen4-max, usage.output_tokens is set, and launch.json of
a once run names write_file as the one core tool.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from contract import Adapter, Launch

MODEL = "qwen4-max"
EFFORT = "high"
BASE_URL = "https://token-plan.maas.qwencloudapi.com/compatible-mode/v1"
KEY_ENV = "QWENCLOUD_TOKEN_PLAN_API_KEY"
CONTEXT_WINDOW = 1000000
# The capabilities of each model's provider entry the QwenCloud login wrote (CLI 0.28.4, 2026-11-22).
CAPABILITIES = {
    "qwen4-max": {"reasoning": {"thinking": True, "efforts": ["low", "high", "xhigh"], "defaultEffort": "high",
                                "disableField": "reasoning_effort"}},
    "qwen3.8-max": {"reasoning": {"thinking": True, "efforts": ["low", "medium", "xhigh"], "defaultEffort": "xhigh",
                                  "disableField": "reasoning_effort"}},
}
ONCE_TOOLS = ["write_file"]
# Built-ins that --core-tools does not remove (recorded request, 2026-11-22); off in once cells only.
AGENT_TOOLS = ["skill", "tool_call", "tool_search", "agent", "enter_worktree", "exit_worktree", "get_goal",
               "list_agents", "record_artifact", "report_findings", "send_message", "task_stop", "update_goal"]
# Tools of CLI 0.28.4 (ToolNames) that reach a service outside the container, schedule work after the
# run, or keep state after it (clause:C-QWEN-NO-OUTSIDE-TOOLS). A list, so it equals the clause's TOML list.
OUTSIDE_TOOLS = ["web_fetch", "web_search", "image_gen", "autofix_pr", "cron_create", "cron_delete", "cron_list",
                 "loop_wakeup", "read_mcp_resource", "save_memory", "manage_memory", "search_memory"]
NO_QUESTION = ["ask_user_question"]
KEY_LOCAL = Path.home() / ".config" / "frontier-bench" / "qwen-api-key.txt"
KEY_HOME = ".qwen/api-key"   # relative to the container home; the default QWEN_HOME is ~/.qwen
SETTINGS_ENV = "QWEN_BENCH_SETTINGS"
LIFETIME_ENV = "QWEN_STREAM_MAX_LIFETIME_MS"   # "0" turns the cap on one response stream off
PREP = ('mkdir -p "$HOME/.qwen" && printf "%%s" "$%s" > "$HOME/.qwen/settings.json" && unset %s && '
        '%s="$(tr -d " \\r\\n" < "$HOME/%s")" exec "$@"') % (SETTINGS_ENV, SETTINGS_ENV, KEY_ENV, KEY_HOME)
LIMIT_RE = re.compile(r"used up your (?:weekly )?credits|insufficient_quota|quota exceeded|\b429\b", re.I)
RESET_RE = re.compile(r"reset in ([^.(\n]+)", re.I)


def settings(model, effort):
    """The settings file of one run; refuses a model with no provider entry here and an effort that
    entry does not list, which the CLI would move to another level without a warning."""
    if model not in CAPABILITIES:
        raise ValueError(f"no provider entry for Qwen model {model!r}: add the capabilities its login wrote "
                         "to vendors/qwen.py CAPABILITIES")
    efforts = CAPABILITIES[model]["reasoning"]["efforts"]
    if effort not in efforts:
        raise ValueError(f"{model} offers the efforts {efforts}, not {effort!r}")
    return {"security": {"auth": {"selectedType": "openai"}},
            "model": {"name": model, "reasoningEffort": effort, "catalogRefresh": False},
            "modelProviders": {"openai": [{"id": model, "name": model, "baseUrl": BASE_URL, "envKey": KEY_ENV,
                                           "capabilities": CAPABILITIES[model],
                                           "generationConfig": {"contextWindowSize": CONTEXT_WINDOW,
                                                                "modalities": {"image": True, "video": True}}}]},
            "tools": {"webSearch": {"enabled": False}},
            "memory": {"enableManagedAutoMemory": False, "enableManagedAutoDream": False},
            "privacy": {"usageStatisticsEnabled": False},
            "telemetry": {"enabled": False},
            "general": {"enableAutoUpdate": False},
            "ide": {"enabled": False}}


def events(transcript):
    out = []
    for ln in transcript.splitlines():
        try:
            e = json.loads(ln)
        except ValueError:
            continue
        if isinstance(e, dict):
            out.append(e)
    return out


def summary(evs):
    init = next((e for e in evs if e.get("type") == "system" and e.get("subtype") == "init"), {})
    res = next((e for e in reversed(evs) if e.get("type") == "result"), {})
    return init, res


class Agent(Adapter):
    name = "qwen"
    image = "frontier-bench/qwen"

    def home_files(self, config):
        if not KEY_LOCAL.is_file():
            raise FileNotFoundError(f"no Qwen Code key at {KEY_LOCAL}: log in to the QwenCloud Token Plan and "
                                    "copy the key there (vendors/qwen.py docstring)")
        return {KEY_HOME: KEY_LOCAL}

    def launch(self, spec):
        model, effort = spec.config.get("model", MODEL), spec.config.get("effort", EFFORT)
        exclude = [*OUTSIDE_TOOLS, *NO_QUESTION]
        argv = ["sh", "-c", PREP, "sh", "qwen", "--auth-type", "openai", "-m", model,
                "--approval-mode", "yolo", "--output-format", "stream-json"]
        if not spec.policy.shell:
            argv += ["--core-tools", ",".join(ONCE_TOOLS)]
            exclude += AGENT_TOOLS
        argv += ["--exclude-tools", ",".join(exclude)]
        env = dict(spec.env)
        env[SETTINGS_ENV] = json.dumps(settings(model, effort), separators=(",", ":"))
        env[LIFETIME_ENV] = "0"
        return Launch(argv, env, spec.prompt)

    def version_argv(self, config):
        return ["qwen", "--version"]

    def usage(self, transcript):
        """Token figures of the result event (run totals); null when the run ended without one (the
        time limit). The stream-json result carries no thoughts count."""
        init, res = summary(events(transcript))
        if not res and not init:
            return None
        u = res.get("usage") or {}
        return {"session_id": init.get("session_id") or res.get("session_id"), "model": init.get("model"),
                "tools": init.get("tools"), "num_turns": res.get("num_turns"),
                "duration_ms": res.get("duration_ms"), "duration_api_ms": res.get("duration_api_ms"),
                "result_subtype": res.get("subtype"), "is_error": res.get("is_error"),
                "error": (res.get("error") or {}).get("message"),
                "input_tokens": u.get("input_tokens"), "cache_read_input_tokens": u.get("cache_read_input_tokens"),
                "output_tokens": u.get("output_tokens"), "total_tokens": u.get("total_tokens"),
                "permission_denials": res.get("permission_denials")}

    def model_id(self, transcript):
        """The model of the stream's init event, or None when the stream has none."""
        return summary(events(transcript))[0].get("model")

    def usage_limit(self, transcript, stderr):
        """Only for a run that did not end in a successful result, and only in Qwen Code's own texts: the
        result's error message and the last API error line of stderr (the CLI retries a 429 and prints
        "Retrying in ...: [API Error: 429 ...]"), never the model's output, so a 429 that a retry
        cleared, or a 429 in a coordinate, cannot read as a usage limit."""
        _, res = summary(events(transcript))
        if res and not res.get("is_error"):
            return None
        api = [ln for ln in (stderr or "").splitlines() if "API Error" in ln or "credits" in ln]
        for t in [str((res.get("error") or {}).get("message") or ""), api[-1] if api else ""]:
            if t and LIMIT_RE.search(t):
                m = RESET_RE.search(t)
                return m.group(1).strip() if m else ""
        return None
