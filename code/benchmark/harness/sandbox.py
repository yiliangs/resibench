"""Every agent run in a new Docker container inside WSL 2, deleted after the run.

The pattern is Terminal-Bench/Harbor's (one container per trial, the agent's CLI installed in the
image) with METR's protected scoring for the grader (grader_tool.py); the first author chose it on
2026-11-17. env/setup-wsl.sh builds the images and, per vendor, an internal network and a proxy: a
vendor's container joins that vendor's network (endpoints(vendor)), whose only way out is that
vendor's proxy, which passes only the domains of env/images/<vendor>/allowlist.txt (author decision, 2026-11-22: each vendor's containers reach only that vendor's own API), and runs the
agent as the user "agent".

The bench runs on Windows and reaches Docker only through `wsl.exe -d DISTRO -u root -e docker`
(the Linux side cannot reach Windows: its drives are not mounted and interop is off). Files cross
as tar streams on the stdin and stdout of `docker cp`, so nothing of a run is staged on the WSL
file system (agent judgment: no run can see another's files and nothing is left to clean up).
Commands go through the image's bench-exec launcher as base64 JSON, because wsl.exe does not keep
empty or quoted arguments intact.

  python -E sandbox.py setup     stream env/ into WSL and run env/setup-wsl.sh as root (idempotent)
"""
from __future__ import annotations

import base64
import io
import json
import shutil
import subprocess
import sys
import tarfile
import time
import uuid
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Optional

HERE = Path(__file__).resolve().parent
DISTRO = "Ubuntu-24.04"
IMAGES = HERE / "env" / "images"
ALLOWLIST = "allowlist.txt"
# Agent judgment: Claude keeps the unsuffixed names of freeze 12, so the Claude rerun needs no new
# network or proxy name; every other vendor's names carry its name.
DEFAULT_VENDOR = "claude"
PROXY_PORT = 8888   # no clause: the Port of env/images/proxy/tinyproxy.conf, not a rule
USER, UID = "agent", 1000
HOME = PurePosixPath("/home/agent")
WORK = HOME / "work"
# Agent judgment: a pool of 2 on a shared 24-core, 46 GB machine leaves more than half of it free.
LIMITS = ("--cpus", "4", "--memory", "8g")


@dataclass(frozen=True)
class Endpoints:
    """A vendor's internal network, its proxy container and the proxy's URL on that network."""
    network: str
    proxy: str
    proxy_url: str


def endpoints(vendor: str) -> Endpoints:
    """The one source of the per-vendor names; setup() hands them to env/setup-wsl.sh."""
    sfx = "" if vendor == DEFAULT_VENDOR else f"-{vendor}"
    return Endpoints(f"frontier-agents{sfx}", f"frontier-proxy{sfx}", f"http://frontier-proxy{sfx}:{PROXY_PORT}")


def network_vendors() -> list:
    """The vendors whose image folder holds an allow list: each gets its own network and proxy."""
    return sorted(p.parent.name for p in IMAGES.glob(f"*/{ALLOWLIST}"))


def proxy_env(vendor: str) -> dict:
    """The agent's proxy variables. Node reads them only with NODE_USE_ENV_PROXY (Node.js 24
    documentation, "Built-in proxy support"); Python's urllib and most CLIs read them as they are."""
    p = endpoints(vendor).proxy_url
    return {"HTTPS_PROXY": p, "HTTP_PROXY": p, "https_proxy": p, "http_proxy": p,
            "NO_PROXY": "localhost,127.0.0.1", "no_proxy": "localhost,127.0.0.1", "NODE_USE_ENV_PROXY": "1"}


def docker_argv(*args) -> list:
    return ["wsl.exe", "-d", DISTRO, "-u", "root", "-e", "docker", *args]


def docker(*args, input: bytes = b"", timeout: float = 300, check: bool = True) -> subprocess.CompletedProcess:
    p = subprocess.run(docker_argv(*args), input=input, capture_output=True, timeout=timeout)
    if check and p.returncode:
        raise RuntimeError(f"docker {args[0]} failed, exit {p.returncode}: "
                           f"{p.stderr.decode('utf-8', 'replace').strip()[:500]}")
    return p


def payload(argv, env=None, cwd=None) -> str:
    """The bench-exec argument for one command."""
    return base64.b64encode(json.dumps({"argv": list(argv), "env": env or {}, "cwd": cwd and str(cwd)})
                            .encode("utf-8")).decode("ascii")


def unavailable(vendor: str) -> Optional[str]:
    """None when the vendor's containers can run here, else why not."""
    if not shutil.which("wsl.exe"):
        return "wsl.exe not found"
    net = endpoints(vendor).network
    try:
        p = docker("network", "inspect", net, timeout=60, check=False)
    except (OSError, subprocess.TimeoutExpired) as e:
        return f"wsl.exe failed: {e}"
    if p.returncode:
        return f"no Docker network {net} in {DISTRO}: run `python -E sandbox.py setup`"
    return None


def agent_info(image: str, version_argv: list) -> tuple:
    """(image id, version or None, None or why there is none) of a vendor image; the version is the
    stdout of version_argv run in a throwaway container with no network."""
    image_id = docker("image", "inspect", "-f", "{{.Id}}", image).stdout.decode().strip()
    try:
        p = docker("run", "--rm", "--network", "none", "-u", USER, image, "bench-exec", payload(version_argv),
                   timeout=120, check=False)
    except (OSError, subprocess.TimeoutExpired) as e:
        return image_id, None, f"launch failed: {type(e).__name__}: {e}"
    v = p.stdout.decode("utf-8", "replace").strip()
    return image_id, (v or None), (None if v else f"no output, exit {p.returncode}")


@dataclass(frozen=True)
class Entry:
    """One file (data) or directory (data None) to put into a container, at an absolute path."""
    path: PurePosixPath
    data: Optional[bytes] = None
    mode: int = 0o644
    uid: int = 0


def tar(entries) -> bytes:
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.PAX_FORMAT) as t:
        for e in entries:
            info = tarfile.TarInfo(str(e.path).lstrip("/"))
            info.mode, info.uid, info.gid, info.mtime = e.mode, e.uid, e.uid, int(time.time())
            if e.data is None:
                info.type = tarfile.DIRTYPE
                t.addfile(info)
            else:
                info.size = len(e.data)
                t.addfile(info, io.BytesIO(e.data))
    return buf.getvalue()


def _plain(member, path):
    """Extraction filter for what an agent wrote: regular files and folders only, inside the target."""
    if not (member.isfile() or member.isdir()):
        return None
    return tarfile.data_filter(member, path)


class Container:
    """One run's container: created from image on the vendor's network, removed on exit whatever happened."""

    def __init__(self, image: str, vendor: str):
        self.image, self.network = image, endpoints(vendor).network
        self.name = f"frontier-run-{uuid.uuid4().hex[:12]}"

    def __enter__(self):
        docker("run", "-d", "--name", self.name, "--network", self.network, "--hostname", "agent",
               "--label", "frontier-bench=run", *LIMITS, self.image, "sleep", "infinity")
        return self

    def __exit__(self, *exc):
        docker("rm", "-f", self.name, check=False)

    def put(self, entries) -> None:
        """Write the entries into the container, owners and modes as given."""
        docker("cp", "-a", "-", f"{self.name}:/", input=tar(entries))

    def run(self, argv, env, stdin, timeout, stdout_path, stderr_path, user=USER, cwd=WORK):
        """Run argv as user in cwd to completion or to the time limit, which kills the container.
        Returns (exit code or None, timed out)."""
        cmd = docker_argv("exec", "-i", "-u", user, "-w", str(cwd), self.name, "bench-exec", payload(argv, env))
        with open(stdout_path, "wb") as so, open(stderr_path, "wb") as se:
            proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=so, stderr=se)
            try:
                proc.communicate(stdin or b"", timeout=timeout)
                return proc.returncode, False
            except subprocess.TimeoutExpired:
                docker("kill", self.name, check=False)
                try:
                    proc.wait(timeout=60)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()
                return None, True

    def _tar_out(self, path) -> Optional[tarfile.TarFile]:
        p = docker("cp", f"{self.name}:{path}", "-", check=False, timeout=600)
        return tarfile.open(fileobj=io.BytesIO(p.stdout)) if p.returncode == 0 else None

    def get_dir(self, path, dest: Path) -> None:
        """Copy the folder path out into dest (created), regular files and folders only."""
        dest.mkdir(parents=True, exist_ok=True)
        t = self._tar_out(path)
        if t is None:
            return
        with t:
            top = PurePosixPath(path).name
            for m in t.getmembers():
                parts = PurePosixPath(m.name).parts
                if not parts or parts[0] != top or len(parts) == 1:
                    continue
                m.name = str(PurePosixPath(*parts[1:]))
                t.extract(m, dest, filter=_plain)

    def get_file(self, path) -> Optional[bytes]:
        """The bytes of the file at path, or None when there is none."""
        t = self._tar_out(path)
        if t is None:
            return None
        with t:
            m = next((m for m in t.getmembers() if m.isfile()), None)
            return t.extractfile(m).read() if m else None


def endpoints_table() -> bytes:
    """The lines "<vendor> <network> <proxy container>" that setup-wsl.sh reads from endpoints.tsv."""
    return "".join(f"{v} {e.network} {e.proxy}\n" for v in network_vendors() for e in [endpoints(v)]).encode()


def setup() -> int:
    """Stream env/ (line ends normalised to LF) and endpoints.tsv into WSL and run setup-wsl.sh
    there as root."""
    buf = io.BytesIO()
    files = [(f.relative_to(HERE / "env").as_posix(), f.read_bytes(), f.suffix)
             for f in sorted((HERE / "env").rglob("*")) if f.is_file()]
    with tarfile.open(fileobj=buf, mode="w") as t:
        for rel, raw, suffix in [*files, ("endpoints.tsv", endpoints_table(), ".tsv")]:
            data = raw.replace(b"\r\n", b"\n")
            info = tarfile.TarInfo(rel)
            info.size, info.mode = len(data), 0o755 if suffix == ".sh" else 0o644
            t.addfile(info, io.BytesIO(data))
    script = ("rm -rf /opt/frontier-bench && mkdir -p /opt/frontier-bench && tar -x -C /opt/frontier-bench "
              "&& exec bash /opt/frontier-bench/setup-wsl.sh")
    return subprocess.run(["wsl.exe", "-d", DISTRO, "-u", "root", "-e", "bash", "-c", script],
                          input=buf.getvalue()).returncode


if __name__ == "__main__":
    if sys.argv[1:] != ["setup"]:
        print(__doc__.strip().splitlines()[-1].strip(), file=sys.stderr)
        sys.exit(2)
    sys.exit(setup())
