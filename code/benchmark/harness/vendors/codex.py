"""Codex CLI adapter: one headless `codex exec --json` process per run in the image frontier-bench/codex
(env/images/codex/Dockerfile, the pinned CLI version 0.171.0).

Codex runs all four cells (CELLS, clause:C-CODEX-CELLS). In 0.171.0 every current model has
"tool_mode": "code_mode_only" in the CLI's bundled model catalog, which gives the model a JavaScript code
tool that no feature switch removes (codex-rs/core/src/tools/mod.rs reads the model's tool_mode first).
A once cell therefore replaces the catalog (-c model_catalog_json, read instead of the bundled one, no
server fetch) with CATALOG_LOCAL: the bundled gpt-6.2-sol entry of codex-rs/models-manager/models.json
at tag rust-v0.171.0, changed only in ONCE_TOOL_FIELDS (four fields; apply_patch_tool_type keeps its
bundled "freeform"), so the model's one tool is apply_patch, the file write of a once cell as Write is
Claude's and write_file Qwen's: no shell, no code tool, no sub-agents. Its instructions, context window
and reasoning settings stay those of the bundled entry. The tools cells' argv is the one of codex part 2.

The process keeps the Codex default instructions and drops the user's context:

  --ignore-user-config, --ignore-rules       no config.toml and no rules from CODEX_HOME
  -c project_doc_max_bytes=0                 no AGENTS.md
  --skip-git-repo-check                      the work folder is not a git repository
  --dangerously-bypass-approvals-and-sandbox no approval prompts and no inner sandbox: the container is
                                             the sandbox (the tools cell of every vendor)
  -c web_search="disabled"                   no web search (task-spec Section 7); without it the bypass
                                             mode turns web search on live (core/src/config/mod.rs,
                                             tag rust-v0.171.0)
  --disable <feature> for OUTSIDE_FEATURES   no feature that reaches a service outside the container or
                                             keeps state after the run (clause:C-CODEX-NO-OUTSIDE-TOOLS);
                                             the in-container tools stay: shell, apply_patch, view_image,
                                             goals and the sub-agent tools
  -c tools.experimental_request_user_input.enabled=false
                                             no question tool: nobody answers in a headless run
  -m, -c model_reasoning_effort              config "model" and "effort", default MODEL and EFFORT
                                             (clause:C-CODEX-MODEL, clause:C-CODEX-EFFORT)

A once cell keeps all of these and adds the once catalog, --disable for ONCE_FEATURES and
agents.enabled=false. It keeps the bypass flag too: without it the run's environment context tells the
model the workspace is read-only (smoke run, 2026-11-23). A once cell with no tool at all, the CLI writing
the final message to the answer file (-o), was tried and dropped: the shared once footer asks the model
to write the file, and it answered that it had no file-writing tool (smoke run, 2026-11-23).

The prompt goes on stdin (`-`). Config: {"model", "effort"}, both optional. Credentials: the ChatGPT
login of `codex login`, kept outside the repository in a CODEX_HOME of its own at
~/.config/frontier-bench/codex-home/auth.json, goes into the fresh ~/.codex of each run's container.
Codex refreshes that login inside the container when it is 8 days old or the access token is near
expiry (codex-rs/login/src/auth/manager.rs, tag rust-v0.171.0), and the refresh rotates the refresh
token, so the copies in other containers then fail ("refresh token was already used"): log in again
just before each batch.

Smoke run, one floor per tools cell, after logging in into the bench's own CODEX_HOME (never ~/.codex;
the login must leave auth.json in that folder), from the repository root in PowerShell:

  $env:CODEX_HOME = "$HOME\\.config\\frontier-bench\\codex-home"
  npx -y @openai/codex@0.171.0 login --device-auth -c cli_auth_credentials_store="file"
  Remove-Item Env:CODEX_HOME
  python -E benchmark/harness/bench.py --vendor codex --out benchmark/harness/runs/smoke-codex
      --cells implicit-tools,explicit-grader --floors 45758 --seeds 1 --pool 1 --time-limit 1800

Then read the ledger rows: usage.items counts the tool items, usage.output_tokens is set, and
model_id is null unless Codex rerouted the model.

The stream (codex-rs/exec/src/exec_events.rs, tag rust-v0.171.0) names no model, so model_id reads only
a "model rerouted" notice; usage comes from the last turn.completed event, whose usage is the thread total.
"""
from __future__ import annotations

import json
import re
from pathlib import Path, PurePosixPath

from contract import Adapter, Launch

HOME = PurePosixPath("/home/agent")   # the container home (sandbox.HOME); home_files paths are relative to it

MODEL = "gpt-6.2-sol"
EFFORT = "high"
CELLS = ["implicit-once", "explicit-once", "implicit-tools", "explicit-grader"]   # a list, as the clause's TOML list
WEB_SEARCH = "disabled"
# Features of codex 0.171.0 (`codex features list`) that reach a service outside the container or keep
# state after the run (clause:C-CODEX-NO-OUTSIDE-TOOLS).
OUTSIDE_FEATURES = ["apps", "plugins", "browser_use", "computer_use", "image_generation", "memories",
                    "hooks", "tool_suggest", "skill_search"]
AUTH_LOCAL = Path.home() / ".config" / "frontier-bench" / "codex-home" / "auth.json"
AUTH_HOME = ".codex/auth.json"   # relative to the container home; the default CODEX_HOME is ~/.codex
# The once cells' model catalog: the bundled MODEL entry with these fields changed and no other.
CATALOG_LOCAL = Path(__file__).resolve().parents[1] / "env" / "images" / "codex" / "catalog-once.json"
CATALOG_HOME = ".codex-bench/catalog-once.json"   # relative to the container home, outside CODEX_HOME
ONCE_TOOL_FIELDS = {"tool_mode": "direct", "shell_type": "disabled", "multi_agent_version": None,
                    "experimental_supported_tools": []}
ONCE_FEATURES = ["view_image", "goals"]   # in-container tools a once cell does not get
LIMIT_RE = re.compile(r"hit your usage limit|\b429\b|Too Many Requests", re.I)
RESET_RE = re.compile(r"try again at ([^\n]+?)\.?[ \t]*$", re.I | re.M)
REROUTE_RE = re.compile(r"model rerouted:\s*\S+\s*->\s*(\S+)", re.I)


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


def cli_texts(evs):
    """The texts Codex itself writes into the stream: error events, failed turns and error items. Never
    the model's messages, reasoning or command output."""
    out = []
    for e in evs:
        t = e.get("type")
        if t == "error":
            out.append(str(e.get("message") or ""))
        elif t == "turn.failed":
            out.append(str((e.get("error") or {}).get("message") or ""))
        elif t in ("item.completed", "item.started", "item.updated"):
            item = e.get("item") or {}
            if item.get("type") == "error":
                out.append(str(item.get("message") or ""))
    return out


class Agent(Adapter):
    name = "codex"
    image = "frontier-bench/codex"

    def home_files(self, config):
        if not AUTH_LOCAL.is_file():
            raise FileNotFoundError(f"no Codex login at {AUTH_LOCAL}: log in with CODEX_HOME set to "
                                    f"{AUTH_LOCAL.parent} (benchmark/harness/README.md, Codex smoke run)")
        # the catalog goes into every run's home (home_files knows no cell); only a once cell names it
        return {AUTH_HOME: AUTH_LOCAL, CATALOG_HOME: CATALOG_LOCAL}

    def launch(self, spec):
        once = not spec.policy.shell
        if once and spec.config.get("model", MODEL) != MODEL:
            raise ValueError(f"the once cells' catalog ({CATALOG_LOCAL.name}) holds {MODEL} only")
        argv = ["codex", "exec", "--json", "--skip-git-repo-check", "--ignore-user-config", "--ignore-rules",
                "-m", spec.config.get("model", MODEL),
                "-c", f'model_reasoning_effort="{spec.config.get("effort", EFFORT)}"',
                "-c", "project_doc_max_bytes=0", "-c", f'web_search="{WEB_SEARCH}"',
                "-c", "tools.experimental_request_user_input.enabled=false",
                "--dangerously-bypass-approvals-and-sandbox"]
        if once:
            argv += ["-c", f'model_catalog_json="{HOME / CATALOG_HOME}"', "-c", "agents.enabled=false"]
            for f in ONCE_FEATURES:
                argv += ["--disable", f]
        for f in OUTSIDE_FEATURES:
            argv += ["--disable", f]
        argv.append("-")
        return Launch(argv, dict(spec.env), spec.prompt)

    def version_argv(self, config):
        return ["codex", "--version"]

    def usage(self, transcript):
        """Token figures of the last turn.completed event (thread totals); null when the run ended
        without one (a failed turn or the time limit)."""
        evs = events(transcript)
        start = next((e for e in evs if e.get("type") == "thread.started"), None)
        done = [e for e in evs if e.get("type") == "turn.completed"]
        if start is None and not done:
            return None
        u = (done[-1].get("usage") or {}) if done else {}
        items = [e.get("item") or {} for e in evs if e.get("type") == "item.completed"]
        kinds = {}
        for it in items:
            kinds[it.get("type")] = kinds.get(it.get("type"), 0) + 1
        failed = next((e for e in reversed(evs) if e.get("type") == "turn.failed"), None)
        return {"thread_id": (start or {}).get("thread_id"), "model": self.model_id(transcript),
                "num_turns": len(done), "turn_failed": (failed.get("error") or {}).get("message") if failed else None,
                "input_tokens": u.get("input_tokens"), "cached_input_tokens": u.get("cached_input_tokens"),
                "cache_write_input_tokens": u.get("cache_write_input_tokens"),
                "output_tokens": u.get("output_tokens"), "reasoning_output_tokens": u.get("reasoning_output_tokens"),
                "items": kinds}

    def model_id(self, transcript):
        """The stream names no model; a "model rerouted: X -> Y" notice is the one place it does."""
        for t in cli_texts(events(transcript)):
            m = REROUTE_RE.search(t)
            if m:
                return m.group(1)
        return None

    def usage_limit(self, transcript, stderr):
        """Search only Codex's own texts (cli_texts and stderr), never the model's output. The message
        is "You’ve hit your usage limit... try again at {time}." with U+2019 (codex-rs/protocol/src/error.rs,
        tag rust-v0.171.0); the pattern matches either apostrophe since it starts after it."""
        for t in [*cli_texts(events(transcript)), stderr or ""]:
            if t and LIMIT_RE.search(t):
                m = RESET_RE.search(t)
                return m.group(1).strip() if m else ""
        return None
