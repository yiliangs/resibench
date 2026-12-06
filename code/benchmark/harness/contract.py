"""The adapter contract: everything about a vendor's coding agent that the bench needs, and nothing else.

The bench (bench.py) owns the test conditions: a new container per run (sandbox.py) whose work
folder holds only the prompt file, the cell's tool policy, the time limit (the bench kills the
container; an adapter may also pass the limit to its agent, never instead), grading outside the
container, the ledger and the usage-limit stop. A vendor adapter is one file under vendors/ with a
class Agent(Adapter) and an image env/images/<name>/Dockerfile built on frontier-bench/base that
installs the vendor's CLI at a pinned version. The adapter states only:

  image               the vendor image, frontier-bench/<name>
  home_files(cfg)     the files the agent needs in its fresh home, credentials included:
                      {path relative to the home: local path}
  launch(spec)        argv, environment and stdin for one run, inside the container; cwd is
                      always spec.work_dir
  version_argv(cfg)   the command whose stdout is the agent version, run in the image
  output_text(...)    the answer text (default: the file cells.OUTPUT_NAME in the copied-out work folder)
  usage(...)          the usage record found in the transcript, or None when the agent reports none
  model_id(...)       the model identifier the agent reports it ran, or None when it reports none
  usage_limit(...)    None, or the reset text ("" when unstated) when the run ended on the vendor's usage limit

Every adapter's launch disallows, in every cell, each of its agent's tools that starts or schedules work
outside the run's container or after the run ends, or publishes content to a service, and keeps the tools
that start agents inside the container; the tool names live in the adapter (clause:C-NO-OUTSIDE-TOOLS).

The transcript is the agent's stdout, captured by the bench. Nothing here assumes a model flag,
a turn cap or usage data.
"""
from __future__ import annotations

import importlib.util
import sys
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import Optional

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from cells import OUTPUT_NAME, ToolPolicy  # noqa: E402

VENDORS = HERE / "vendors"


@dataclass(frozen=True)
class RunSpec:
    work_dir: PurePosixPath  # in the container, empty but for the prompt file; the agent's cwd
    prompt: bytes           # the content of work_dir / cells.PROMPT_NAME
    policy: ToolPolicy
    time_limit_s: float     # enforced by the bench
    config: dict            # the pinned model or configuration, vendor-specific, recorded per run
    env: dict = field(default_factory=dict)   # the bench's variables for the agent (the vendor's proxy, sandbox.proxy_env)


@dataclass
class Launch:
    argv: list
    env: dict
    stdin: Optional[bytes] = None


class NotDrafted(RuntimeError):
    pass


class Adapter:
    name = "abstract"
    image = ""

    def home_files(self, config: dict) -> dict:
        return {}

    def launch(self, spec: RunSpec) -> Launch:
        raise NotImplementedError

    def version_argv(self, config: dict) -> list:
        raise NotImplementedError

    def output_text(self, work: Path, transcript: str) -> Optional[str]:
        """work: the local copy of the run's work folder, taken after the run."""
        p = work / OUTPUT_NAME
        return p.read_text(encoding="utf-8", errors="replace") if p.is_file() else None

    def usage(self, transcript: str) -> Optional[dict]:
        return None

    def model_id(self, transcript: str) -> Optional[str]:
        return None

    def usage_limit(self, transcript: str, stderr: str) -> Optional[str]:
        return None


class Placeholder(Adapter):
    """A vendor whose adapter is not drafted yet: every call fails with one clear message."""
    def _no(self, *a, **k):
        raise NotDrafted(f"the {self.name} adapter is not drafted: vendors/{self.name}.py states no launch "
                         "command yet; the vendor's agent drafts it against contract.py")
    home_files = launch = version_argv = output_text = usage = model_id = usage_limit = _no


def load_adapter(name: str) -> Adapter:
    path = VENDORS / f"{name}.py"
    if not path.is_file():
        raise ValueError(f"unknown vendor {name}; vendors: {', '.join(sorted(p.stem for p in VENDORS.glob('*.py')))}")
    spec = importlib.util.spec_from_file_location(f"frontier_v1_vendor_{name}", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod.Agent()
