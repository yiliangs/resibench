"""The instrument freeze: the one place that hashes the instrument and compares it with FREEZE.toml.

  python -E benchmark/harness/freeze.py check
  python -E benchmark/harness/freeze.py write [--vendor NAME] --basis "one sentence" [--add PATH ...] [--drop PATH ...]

The instrument (the grader, the label rules, the wall converter, the prompts, the instance set and
the harness files that define the test conditions) changes only with a numbered freeze, and every
run row carries it. The freeze has two levels (clause:C-FREEZE-POOL): the shared part, numbered
`freeze`, holds every file all vendors run on; each vendor's part, numbered `part`, holds only that
vendor's adapter, image and network allow list (env/images/<vendor>/allowlist.txt). Two runs are comparable when the shared part is equal; rows of one
vendor pool only when that vendor's part is also equal, and a change to one vendor's part touches
no other vendor.

benchmark/FREEZE.toml holds the shared number, its date and basis and [files], then per vendor
[vendors.<name>] with its part number, date and basis and [vendors.<name>.files]. Each file but
the clause file is listed once, by its path from the repository root, with the sha256 of its content with CRLF
normalised to LF, so that a Windows working copy, WSL and the container hash alike. The file lists
live in FREEZE.toml only. `write` rehashes the shared list and raises the shared number by one;
`write --vendor NAME` rehashes only that vendor's list and raises only its part number (a new part
starts at 1); --add and --drop change the targeted list. The instance manifest is in the shared
list, and check() also hashes every instance file the manifest names against the manifest's own
sha256.

check(vendor=None) reads each file once and returns a Snapshot of the shared part and, when a
vendor is named, that vendor's part: the verified bytes (LF), so that what the bench copies into
the grader cell's container is what was hashed, the instrument_sha256 and vendor_sha256 (each one
sha256 over its part's sorted "<sha256>  <path>" lines), and the mismatches. bench.py checks with
its adapter's vendor; grader_tool.py and corpus/run_corpus.py need the shared part only. There is
no second hashing code.

The clause file is the one path listed in every part, and each part records a hash of its own
clauses, not of the file: a clause tagged `vendor = "<name>"` belongs to that vendor's part, every
untagged clause and every table other than [[clause]] to the shared part. The hash is the sha256 of
the parsed part serialised as JSON with sorted keys, no spaces, UTF-8, the clauses sorted by id.
A comment or a reordering therefore changes no hash: the instrument reads parsed clauses only, and
the head comment of the file is documentation. A vendor tag is refused (a mismatch) on a clause
that reaches a shared file. The grader reads no clause at run time: it reads the constants of
grade.py, cells.py and room_labels.py that clauses bind through `code`, and the prompts take clause
sentences and values through `repo_check.py sync` (rules R01 to R26 of prompt_rules.md, the
[placeholders], and `<!-- clauses: -->` blocks). So a tagged clause may set no `check`, bind code
only in its own adapter (`vendors.<name>.`), be no numbered prompt rule, fill no placeholder, sit in
no block of a shared file, and name a vendor that has a part. A `clause:ID` citation is a pointer,
not a read, and is allowed.

poolable(by_file) is the pooling rule for every script that pools ledger rows into a table. Its
one exception to "two shared freezes never pool" (clause:C-FREEZE-POOL): a row of shared freeze
POOL_FROM pools with rows of POOL_INTO when its cell is in POOL_CELLS, it was regraded under the
current freeze POOL_INTO (regrade.py, its `regrade` record), its prompt_sha256 equals the prompt
the regrade rendered, its vendor_sha256 equals the current vendor part without the allow list
(core_sha256), and that vendor's allow list holds only lines of POOL_FROM_ALLOWLIST that no other
vendor's list holds.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tomllib
from dataclasses import dataclass, field
from datetime import date as _date
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
V1_REL = "benchmark"
FREEZE_REL = f"{V1_REL}/FREEZE.toml"
MANIFEST_REL = f"{V1_REL}/instances/rerun150/manifest.json"
CLAUSES_REL = f"{V1_REL}/clauses.toml"
EXIT_MISMATCH = 1
GUARD = "vendor tag refused: "
PROMPT_RULE_RE = re.compile(r"R\d+$")
BLOCK_RE = re.compile(r"<!-- clauses: ([^>]*?) -->")
# clause:C-FREEZE-POOL (author decision, 2026-11-22): the one pair of shared freezes whose rows
# may pool, and the cells whose rows may cross it; explicit cells never cross.
POOL_FROM, POOL_INTO = 12, 13
POOL_CELLS = ["implicit-once", "implicit-tools"]
# The union allow list every vendor's containers reached under POOL_FROM: benchmark/harness/env/
# allowlist.txt at master a5e002d, shared freeze 12.
POOL_FROM_ALLOWLIST = (r"(^|\.)anthropic\.com$", r"(^|\.)claude\.ai$", r"(^|\.)claude\.com$",
                       r"(^|\.)openai\.com$", r"(^|\.)chatgpt\.com$", r"(^|\.)z\.ai$", r"(^|\.)bigmodel\.cn$")


class Mismatch(RuntimeError):
    """The instrument does not match the freeze, or a ledger holds rows of another freeze."""


def lf(b: bytes) -> bytes:
    return b.replace(b"\r\n", b"\n")


def digest(b: bytes) -> str:
    return hashlib.sha256(lf(b)).hexdigest()


def clause_parts(text: str) -> dict:
    """{None: the shared part, vendor: that vendor's part} of a clause file, each serialised as the
    module docstring says. Raises tomllib.TOMLDecodeError on a file that does not parse."""
    data = tomllib.loads(text)
    parts = {None: {**data, "clause": []}}
    for c in data.get("clause", []):
        parts.setdefault(c.get("vendor"), {"clause": []})["clause"].append(c)
    return {k: json.dumps({**v, "clause": sorted(v["clause"], key=lambda c: str(c.get("id")))}, sort_keys=True,
                          ensure_ascii=False, separators=(",", ":"), default=str).encode("utf-8")
            for k, v in parts.items()}


def part_digest(rel: str, b: bytes, vendor: str | None = None) -> str:
    """The sha256 a part records for a file: of its content (LF), or for the clause file of that
    part's clauses (a vendor with none hashes an empty list)."""
    if rel != CLAUSES_REL:
        return digest(b)
    try:
        part = clause_parts(lf(b).decode("utf-8")).get(vendor, b'{"clause":[]}')
    except (tomllib.TOMLDecodeError, UnicodeDecodeError):
        return "the clause file does not parse"
    return hashlib.sha256(part).hexdigest()


def vendor_tag_defects(text: str, shared: dict, parts) -> list:
    """One GUARD message per vendor tag on a clause that reaches a shared file (the module docstring
    names the routes); shared maps each shared path to its content, parts are the vendors with a part."""
    try:
        data = tomllib.loads(text)
    except tomllib.TOMLDecodeError:
        return []
    filled = {str(r).split(".")[0] for r in data.get("placeholders", {}).values()}
    copied = {i: p for p, b in shared.items() for ids in BLOCK_RE.findall(b.decode("utf-8", "replace"))
              for i in ids.split()}
    out = []
    for c in data.get("clause", []):
        v, cid = c.get("vendor"), c.get("id")
        if v is None:
            continue
        code = c.get("code")
        refs = list(code.values()) if isinstance(code, dict) else [code] if code else []
        why = ([f"{v} has no part in the freeze"] if v not in parts else []) \
            + ([f"it sets check \"{c['check']}\", a grader check"] if c.get("check") else []) \
            + [f"it binds {r}, outside the {v} adapter" for r in refs if not str(r).startswith(f"vendors.{v}.")] \
            + (["it is a numbered rule of prompt_rules.md"] if PROMPT_RULE_RE.match(str(cid)) else []) \
            + (["it fills a prompt placeholder"] if cid in filled else []) \
            + ([f"{copied[cid]} carries a machine copy of it"] if cid in copied else [])
        out += [f"{GUARD}clause {cid} carries vendor = \"{v}\" but {w}; remove the tag from {CLAUSES_REL}"
                for w in why]
    return out


def combined(hashes: dict) -> str:
    """One sha256 over the sorted "<sha256>  <path>" lines of a part."""
    return hashlib.sha256("".join(f"{hashes[p]}  {p}\n" for p in sorted(hashes)).encode()).hexdigest()


def allowlist_rel(vendor: str) -> str:
    """The path of a vendor's network allow list, a file of its part."""
    return f"{V1_REL}/harness/env/images/{vendor}/allowlist.txt"


def core_sha256(vendor: str, vendor_hashes: dict) -> str:
    """combined() over a vendor part's recorded hashes without its allow list: equal to a
    POOL_FROM row's vendor_sha256 when nothing of the part but the allow list changed."""
    return combined({p: h for p, h in vendor_hashes.items() if p != allowlist_rel(vendor)})


def _cmd(vendor=None) -> str:
    v = f" --vendor {vendor}" if vendor else ""
    return f"python -E {V1_REL}/harness/freeze.py write{v} --basis \"<why the instrument changed>\""


@dataclass(frozen=True)
class Snapshot:
    freeze: int
    date: str
    basis: str
    files: dict                     # path from the root -> verified content, LF, of both parts
    hashes: dict                    # shared path -> sha256 recorded in FREEZE.toml
    instances: dict                 # floor id -> sha256 of its instance file, from the manifest
    vendor: str | None = None       # the vendor whose part was checked
    vendor_part: int | None = None
    vendor_hashes: dict = field(default_factory=dict)   # the vendor's path -> recorded sha256
    mismatches: list = field(default_factory=list)
    observed: dict = field(default_factory=dict)        # shared path -> sha256 in the working tree

    @property
    def ok(self) -> bool:
        return not self.mismatches

    @property
    def instrument_sha256(self) -> str:
        """The shared part's, from the recorded hashes."""
        return combined(self.hashes)

    @property
    def vendor_sha256(self) -> str | None:
        """The vendor part's, from the recorded hashes (None without a vendor part)."""
        return combined(self.vendor_hashes) if self.vendor_part is not None else None

    @property
    def observed_sha256(self) -> str:
        """The shared part's in the working tree, from the files read (equal to instrument_sha256 when ok)."""
        return combined(self.observed)

    def content(self, path: str) -> bytes:
        if path not in self.files:
            raise Mismatch(f"{path} is not in the freeze ({FREEZE_REL})")
        return self.files[path]

    def require(self) -> "Snapshot":
        if self.ok:
            return self
        part = f", {self.vendor} part {self.vendor_part}" if self.vendor_part is not None else ""
        stale = [m for m in self.mismatches if not m.startswith(GUARD)]
        in_vendor = any(m.startswith(f"{self.vendor} part, ") for m in stale)
        in_shared = any(not m.startswith(f"{self.vendor} part, ") for m in stale)
        cmds = ([_cmd()] if in_shared else []) + ([_cmd(self.vendor)] if in_vendor else [])
        raise Mismatch(f"the instrument does not match freeze {self.freeze}{part} ({FREEZE_REL}):\n  "
                       + "\n  ".join(self.mismatches)
                       + ("\nIf the change is intended, write a new freeze:\n  " + "\n  ".join(cmds) if cmds else ""))


def read_freeze(root: Path | None = None) -> dict:
    p = Path(root or ROOT) / FREEZE_REL
    if not p.is_file():
        raise Mismatch(f"no freeze file at {p}")
    return tomllib.loads(p.read_text(encoding="utf-8"))


def vendors(root: Path | None = None) -> list:
    """The vendors that have a part in the freeze."""
    return sorted(read_freeze(root).get("vendors", {}))


def _hash_files(root: Path, want: dict, files: dict, bad: list, vendor: str | None = None) -> dict:
    """The observed sha256 of every listed file; a vendor part's mismatches start "<vendor> part, "."""
    pre, observed = (f"{vendor} part, " if vendor else ""), {}
    if (root / CLAUSES_REL).is_file() and CLAUSES_REL not in want:
        bad.append(f"{pre}missing: {CLAUSES_REL} from the list; every part hashes its clauses")
    for rel in sorted(want):
        p = root / rel
        if not p.is_file():
            bad.append(f"{pre}missing: {rel}")
            continue
        b = lf(p.read_bytes())
        files[rel] = b
        observed[rel] = part_digest(rel, b, vendor)
        if observed[rel] != want[rel]:
            bad.append(f"{pre}changed: {rel}")
    return observed


def check(root: Path | None = None, vendor: str | None = None) -> Snapshot:
    """Hash every shared file FREEZE.toml lists, every instance file the manifest names and, when
    vendor is given, every file of that vendor's part against the recorded sha256; the Snapshot
    carries the mismatches (empty when the instrument matches). A vendor with no part is a mismatch."""
    root = Path(root or ROOT)
    fz = read_freeze(root)
    want, files, bad = dict(fz["files"]), {}, []
    observed = _hash_files(root, want, files, bad)
    if CLAUSES_REL in files:
        bad += vendor_tag_defects(files[CLAUSES_REL].decode("utf-8", "replace"),
                                  {p: files[p] for p in want if p in files}, set(fz.get("vendors", {})))
    instances = {}
    if MANIFEST_REL in files:
        for r in json.loads(files[MANIFEST_REL])["instances"]:
            instances[r["floor_id"]] = r["sha256"]
            p = root / V1_REL / r["file"]
            if not p.is_file():
                bad.append(f"missing instance: {V1_REL}/{r['file']}")
            elif digest(p.read_bytes()) != r["sha256"]:
                bad.append(f"instance differs from the manifest: {V1_REL}/{r['file']}")
    else:
        bad.append(f"the instance manifest {MANIFEST_REL} is not in the freeze")
    part, vwant = None, {}
    if vendor is not None:
        vp = fz.get("vendors", {}).get(vendor)
        if vp is None:
            bad.append(f"no part for vendor {vendor} in the freeze: write one with {_cmd(vendor)} --add "
                       f"{V1_REL}/harness/vendors/{vendor}.py {V1_REL}/harness/env/images/{vendor}/Dockerfile "
                       f"{allowlist_rel(vendor)}")
        else:
            part, vwant = int(vp["part"]), dict(vp["files"])
            _hash_files(root, vwant, files, bad, vendor)
    return Snapshot(int(fz["freeze"]), str(fz["date"]), str(fz["basis"]), files, want, instances,
                    vendor, part, vwant, bad, observed)


def git_state(root: Path | None = None, paths=()) -> dict:
    """{"git_commit": HEAD or None, "git_dirty": whether the working tree differs from HEAD at the
    given paths, or None without git}."""
    root = Path(root or ROOT)
    try:
        head = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True,
                              text=True, check=True).stdout.strip()
        st = subprocess.run(["git", "-C", str(root), "status", "--porcelain", "--", *paths],
                            capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return {"git_commit": None, "git_dirty": None}
    return {"git_commit": head, "git_dirty": bool(st.strip())}


def record(snap: Snapshot, root: Path | None = None) -> dict:
    """The fields every run row and run header carries."""
    return {"freeze": snap.freeze, "instrument_sha256": snap.instrument_sha256,
            "vendor_part": snap.vendor_part, "vendor_sha256": snap.vendor_sha256,
            **git_state(root, sorted({**snap.hashes, **snap.vendor_hashes}))}


def refuse_other_freezes(rows, snap: Snapshot, where) -> None:
    """Refuse to add rows of snap's freeze to a ledger that holds rows of another shared freeze, or
    rows of snap's vendor with another part; rows of other vendors may hold any part. Under freeze
    POOL_INTO, POOL_FROM rows that carried_refusals admits (regraded implicit rows, clause:C-FREEZE-POOL)
    stand for the current instrument, as in poolable."""
    rows = list(rows)
    if snap.freeze == POOL_INTO:
        carried = [r for r in rows if r.get("freeze") == POOL_FROM]
        refused = carried_refusals(carried) if carried else []
        if refused:
            raise Mismatch(f"{where} holds {len(refused)} row(s) of freeze {POOL_FROM} that may not pool with "
                           f"freeze {POOL_INTO} (clause:C-FREEZE-POOL):\n  " + "\n  ".join(refused[:10]))
        rows = [r for r in rows if r.get("freeze") != POOL_FROM]
    other = sorted({r.get("freeze") for r in rows} - {snap.freeze}, key=str)
    if other:
        raise Mismatch(f"{where} holds rows of freeze {', '.join(map(str, other))} and the instrument "
                       f"is freeze {snap.freeze}: results of two shared freezes are never pooled; write to "
                       "a new --out folder")
    parts = sorted({r.get("vendor_part") for r in rows if r.get("vendor") == snap.vendor} - {snap.vendor_part},
                   key=str)
    if parts:
        raise Mismatch(f"{where} holds {snap.vendor} rows of part {', '.join(map(str, parts))} and the "
                       f"instrument is {snap.vendor} part {snap.vendor_part}: rows of one vendor pool only "
                       "within one part; write to a new --out folder")


def carried_refusals(rows, root: Path | None = None) -> list:
    """Why each POOL_FROM row may not pool with POOL_INTO rows (the module docstring's exception,
    clause:C-FREEZE-POOL), one "<floor> <cell>: <reason>" per refused row; [] when every one may.
    The pool is made under the current instrument, which must be freeze POOL_INTO and hold."""
    root = Path(root or ROOT)
    shared = check(root)
    if shared.freeze != POOL_INTO or not shared.ok:
        return [f"the pool is made under the current instrument, freeze {shared.freeze}"
                f"{'' if shared.ok else ' (it does not hold)'}, and only freeze {POOL_INTO} admits rows of "
                f"freeze {POOL_FROM}"]
    parts, lists = {}, {}
    for v in vendors(root):
        s = check(root, v)
        parts[v] = s
        if s.ok and allowlist_rel(v) in s.vendor_hashes:
            lists[v] = [ln.strip() for ln in s.files[allowlist_rel(v)].decode("utf-8").splitlines() if ln.strip()]

    def why(r):
        v, g = r.get("vendor"), r.get("regrade") or {}
        if r.get("cell") not in POOL_CELLS:
            return f"cell {r.get('cell')} is not one of {', '.join(POOL_CELLS)}"
        if g.get("freeze") != POOL_INTO or g.get("instrument_sha256") != shared.instrument_sha256:
            return (f"not regraded under freeze {POOL_INTO} (instrument_sha256 {shared.instrument_sha256}); "
                    "run regrade.py")
        if not r.get("prompt_sha256") or r.get("prompt_sha256") != g.get("prompt_sha256"):
            return f"its prompt differs from the freeze {POOL_INTO} prompt"
        s = parts.get(v)
        if s is None or not s.ok:
            return f"vendor {v} has no part that holds in freeze {POOL_INTO}"
        core = core_sha256(v, s.vendor_hashes)
        if r.get("vendor_sha256") != core or g.get("vendor_core_sha256") != core:
            return f"the {v} part changed beyond its allow list"
        if v not in lists:
            return f"the {v} part holds no allow list ({allowlist_rel(v)})"
        outside = [x for x in lists[v] if x not in POOL_FROM_ALLOWLIST]
        shared_lines = [x for x in lists[v] for o in lists if o != v and x in lists[o]]
        if outside or shared_lines:
            return f"the {v} allow list adds {', '.join(outside or shared_lines)}"
        return None
    return [f"{r.get('floor_id')} {r.get('cell')}: {w}" for r in rows if (w := why(r))]


def poolable(by_file: dict, root: Path | None = None) -> list:
    """The rows of every file, pooled, when they may be pooled (clause:C-FREEZE-POOL); by_file maps a
    file name to its rows. Rows without a freeze field (runs older than the freeze) pool only with
    each other, as they did before the freeze existed; a mix of such rows with frozen rows raises
    Mismatch naming the unfrozen files. Also raises on rows of more than one shared freeze, but for
    POOL_FROM rows that carried_refusals admits into POOL_INTO, or on one vendor's rows of more than
    one part, an admitted POOL_FROM row standing for its vendor's current part."""
    by_file = {where: list(rs) for where, rs in by_file.items()}
    rows = [r for rs in by_file.values() for r in rs]
    unfrozen = [w for w, rs in by_file.items() if any("freeze" not in r for r in rs)]
    if unfrozen and len(unfrozen) < len(by_file) or any(
            "freeze" in r for w in unfrozen for r in by_file[w]):
        raise Mismatch(f"{', '.join(map(str, unfrozen))} hold rows without a freeze field (runs older than "
                       "the freeze): they pool only with each other, never with frozen runs")
    if unfrozen:
        return rows
    freezes = sorted({r["freeze"] for r in rows}, key=str)
    parted = rows
    if set(freezes) == {POOL_FROM, POOL_INTO}:
        refused = carried_refusals([r for r in rows if r["freeze"] == POOL_FROM], root)
        if refused:
            raise Mismatch(f"the rows of {', '.join(map(str, by_file))} hold freezes {POOL_FROM} and {POOL_INTO}, "
                           f"and {len(refused)} row(s) of freeze {POOL_FROM} may not pool with freeze {POOL_INTO} "
                           "(clause:C-FREEZE-POOL):\n  " + "\n  ".join(refused[:10])
                           + (f"\n  ... and {len(refused) - 10} more" if len(refused) > 10 else ""))
        freezes, parted = [POOL_INTO], [r for r in rows if r["freeze"] == POOL_INTO]
    if len(freezes) > 1:
        raise Mismatch(f"the rows of {', '.join(map(str, by_file))} hold freezes {', '.join(map(str, freezes))}: "
                       "results of two shared freezes are never pooled")
    for v in sorted({r.get("vendor") for r in parted}, key=str):
        ps = sorted({r.get("vendor_part") for r in parted if r.get("vendor") == v}, key=str)
        if len(ps) > 1:
            raise Mismatch(f"the {v} rows of {', '.join(map(str, by_file))} hold parts {', '.join(map(str, ps))}: "
                           "rows of one vendor pool only within one part")
    return rows


def _toml_str(s: str) -> str:
    return json.dumps(s, ensure_ascii=False)


def write(basis: str, add=(), drop=(), root: Path | None = None, today: str | None = None,
          vendor: str | None = None) -> int:
    """Rehash the targeted list (the shared one, or vendor's when given) with add and without drop
    into a new FREEZE.toml whose targeted number is one more than the current one (1 when there is
    none); the other part's lists and numbers are kept as recorded. Returns the new number."""
    root = Path(root or ROOT)
    p = root / FREEZE_REL
    old = tomllib.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}
    shared = {"freeze": old.get("freeze", 0), "date": old.get("date"), "basis": old.get("basis"),
              "files": dict(old.get("files", {}))}
    parts = {k: dict(v, files=dict(v["files"])) for k, v in old.get("vendors", {}).items()}
    if vendor is None:
        target, key = shared, "freeze"
    else:
        target, key = parts.setdefault(vendor, {"part": 0, "files": {}}), "part"
    elsewhere = {x for t in [shared, *parts.values()] if t is not target for x in t["files"]} - {CLAUSES_REL}
    add = {Path(a).as_posix() for a in add} | {CLAUSES_REL}
    drop = {Path(d).as_posix() for d in drop}
    if CLAUSES_REL in drop:
        raise Mismatch(f"{CLAUSES_REL} stays in every part: each part hashes its own clauses")
    paths = (set(target["files"]) | add) - drop
    missing = sorted(x for x in paths if not (root / x).is_file())
    if missing:
        raise Mismatch("not a file: " + ", ".join(missing))
    twice = sorted(add & elsewhere)
    if twice:
        raise Mismatch("already in another part of the freeze: " + ", ".join(twice))
    shared_now = {x: lf((root / x).read_bytes()) for x in (paths if target is shared else shared["files"])
                  if (root / x).is_file()}
    refused = vendor_tag_defects(shared_now[CLAUSES_REL].decode("utf-8", "replace"), shared_now,
                                 set(parts)) if CLAUSES_REL in shared_now else []
    if refused:
        raise Mismatch("\n".join(refused))
    n = int(target[key]) + 1
    target.update({key: n, "date": today or _date.today().isoformat(), "basis": basis})
    target["files"] = {x: part_digest(x, (root / x).read_bytes(), vendor) for x in paths}
    lines = [f"# The instrument freeze ({V1_REL}/harness/freeze.py); written by `freeze.py write`.",
             "# The shared part: every file all vendors run on.",
             f"freeze = {shared['freeze']}", f"date = {_toml_str(shared['date'])}",
             f"basis = {_toml_str(shared['basis'])}", "", "[files]"]
    lines += [f"{_toml_str(x)} = \"{h}\"" for x, h in sorted(shared["files"].items())]
    for name in sorted(parts):
        v = parts[name]
        lines += ["", f"# The {name} part: its adapter, its image and its clauses.", f"[vendors.{name}]",
                  f"part = {v['part']}", f"date = {_toml_str(v['date'])}", f"basis = {_toml_str(v['basis'])}",
                  "", f"[vendors.{name}.files]"]
        lines += [f"{_toml_str(x)} = \"{h}\"" for x, h in sorted(v["files"].items())]
    p.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return n


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check", help="check the shared part and every vendor part; exit 1 on a mismatch")
    w = sub.add_parser("write", help="rehash one part into its next number")
    w.add_argument("--vendor", help="the vendor whose part to write (default: the shared part)")
    w.add_argument("--basis", required=True, help="one sentence: why the instrument changed")
    w.add_argument("--add", nargs="*", default=[], help="paths from the repository root to add to the list")
    w.add_argument("--drop", nargs="*", default=[], help="paths to drop from the list")
    a = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    if a.cmd == "write":
        n = write(a.basis, a.add, a.drop, vendor=a.vendor)
        s = check(vendor=a.vendor)
        if a.vendor:
            print(f"wrote {a.vendor} part {n}: {len(s.vendor_hashes)} files, vendor_sha256 {s.vendor_sha256}")
        else:
            print(f"wrote freeze {n}: {len(s.hashes)} files, instrument_sha256 {s.instrument_sha256}")
        return 0 if s.ok else EXIT_MISMATCH
    code = 0
    for v in [None, *vendors()]:
        s = check(vendor=v)
        try:
            s.require()
        except Mismatch as e:
            print(e)
            code = EXIT_MISMATCH
            continue
        if v is None:
            print(f"freeze {s.freeze} holds: {len(s.hashes)} files, {len(s.instances)} instances, "
                  f"instrument_sha256 {s.instrument_sha256}")
        else:
            print(f"  {v} part {s.vendor_part} holds: {len(s.vendor_hashes)} files, vendor_sha256 {s.vendor_sha256}")
    return code


if __name__ == "__main__":
    sys.exit(main())
