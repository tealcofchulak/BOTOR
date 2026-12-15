#!/usr/bin/env python3
"""BOTOR relationship-web checker.

Validates docs/registry/*.yaml and its consistency with docs/MAPPING.md and
docs/kotor-reference/. Schema is documented in docs/registry/README.md.

Usage:
    python scripts/check_registry.py              # validate; exit 0 ok, 1 on errors
    python scripts/check_registry.py --quiet      # no output on success
    python scripts/check_registry.py --dependents <id>   # transitive dependents of an entry
    python scripts/check_registry.py --root <dir> # validate another checkout (used by tests)
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # fail closed: the commit hook treats this as a failure
    print("check_registry: PyYAML is missing. Run: python -m pip install -r requirements.txt",
          file=sys.stderr)
    sys.exit(1)

# kind -> registry file that must hold entries of that kind
KIND_FILES = {
    "system": "systems.yaml",
    "class": "classes.yaml",
    "subclass": "subclasses.yaml",
    "feat": "feats.yaml",
    "power": "powers.yaml",
    "race": "races.yaml",
    "weapon": "weapons.yaml",
    "item": "items.yaml",
    "map": "maps.yaml",
    "quest": "quests.yaml",
    "npc": "npcs.yaml",
    "dialog": "dialogs.yaml",
}
STATUSES = ["proposed", "implemented", "verified-in-game"]  # ordered, least to most advanced
REQUIRED = ["id", "kind", "kotor_source", "bg3_impl", "depends_on", "mapping", "status", "notes"]
OPTIONAL = ["third_party", "milestone"]
ID_RE = re.compile(r"^([a-z]+)\.[a-z0-9_]+$")
MAP_HEADING_RE = re.compile(r"^#{2,4}\s+(MAP-\d{3})\b", re.M)
MAP_STATUS_RE = re.compile(r"^\*\*Status:\*\*\s*(\w+)", re.M)
MAP_STATUSES = {"proposed", "decided", "superseded"}
REG_REF_RE = re.compile(r"\breg:([a-z]+\.[a-z0-9_]+)")
RESREF_RE = re.compile(r"^[A-Za-z0-9_\-]+$")
TEXT_EXT = {".txt", ".lsx", ".xml", ".lsj", ".json", ".yaml", ".yml", ".md"}


class Checker:
    def __init__(self, root: Path):
        self.root = root
        self.reg_dir = root / "docs" / "registry"
        self.ref_dir = root / "docs" / "kotor-reference"
        self.mapping_md = root / "docs" / "MAPPING.md"
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.entries: dict[str, dict] = {}
        self.map_ids: dict[str, str] = {}  # MAP id -> status
        self._tsv_cache: dict = {}
        self._impl_text: str | None = None

    def err(self, where: str, msg: str) -> None:
        self.errors.append(f"{where}: {msg}")

    def warn(self, where: str, msg: str) -> None:
        self.warnings.append(f"{where}: {msg}")

    # ---------- loading ----------
    def load_mapping(self) -> None:
        if not self.mapping_md.is_file():
            self.err("docs/MAPPING.md", "file missing")
            return
        text = self.mapping_md.read_text(encoding="utf-8")
        heads = list(MAP_HEADING_RE.finditer(text))
        for i, m in enumerate(heads):
            mid = m.group(1)
            body = text[m.end(): heads[i + 1].start() if i + 1 < len(heads) else len(text)]
            if mid in self.map_ids:
                self.err("docs/MAPPING.md", f"duplicate decision id {mid}")
            sm = MAP_STATUS_RE.search(body)
            if not sm:
                self.err("docs/MAPPING.md", f"{mid} has no '**Status:** <status>' line")
                self.map_ids[mid] = "?"
            elif sm.group(1) not in MAP_STATUSES:
                self.err("docs/MAPPING.md", f"{mid} status '{sm.group(1)}' not in {sorted(MAP_STATUSES)}")
                self.map_ids[mid] = "?"
            else:
                self.map_ids[mid] = sm.group(1)
        self.mapping_reg_refs = set(REG_REF_RE.findall(text))

    def load_registry(self) -> None:
        if not self.reg_dir.is_dir():
            self.err("docs/registry", "directory missing")
            return
        known_files = set(KIND_FILES.values())
        for path in sorted(self.reg_dir.glob("*.y*ml")):
            rel = f"docs/registry/{path.name}"
            if path.name not in known_files:
                self.err(rel, f"unexpected registry file (expected one of {sorted(known_files)})")
                continue
            try:
                doc = yaml.safe_load(path.read_text(encoding="utf-8"))
            except yaml.YAMLError as e:
                self.err(rel, f"YAML parse error: {e}")
                continue
            if not isinstance(doc, dict) or not isinstance(doc.get("entries"), list):
                self.err(rel, "top level must be a mapping with an 'entries' list")
                continue
            for i, entry in enumerate(doc["entries"]):
                self.check_entry_shape(rel, i, entry, path.name)
        for kind, fname in KIND_FILES.items():
            if not (self.reg_dir / fname).is_file():
                self.err(f"docs/registry/{fname}", f"missing registry file for kind '{kind}'")

    # ---------- per-entry ----------
    def check_entry_shape(self, rel: str, i: int, e, fname: str) -> None:
        if not isinstance(e, dict):
            self.err(f"{rel}[{i}]", "entry is not a mapping")
            return
        eid = e.get("id")
        where = f"{rel}:{eid or f'[{i}]'}"
        for f in REQUIRED:
            if f not in e:
                self.err(where, f"missing required field '{f}'")
        for f in e:
            if f not in REQUIRED and f not in OPTIONAL:
                self.err(where, f"unknown field '{f}'")
        if not isinstance(eid, str) or not ID_RE.match(eid):
            self.err(where, "id must look like '<kind>.<snake_case_slug>'")
            return
        kind = e.get("kind")
        if kind not in KIND_FILES:
            self.err(where, f"kind '{kind}' not in {sorted(KIND_FILES)}")
        else:
            if eid.split(".")[0] != kind:
                self.err(where, f"id prefix must equal kind '{kind}'")
            if KIND_FILES[kind] != fname:
                self.err(where, f"kind '{kind}' belongs in {KIND_FILES[kind]}")
        if eid in self.entries:
            self.err(where, "duplicate id")
            return
        self.entries[eid] = e

        status = e.get("status")
        if status not in STATUSES:
            self.err(where, f"status '{status}' not in {STATUSES}")
        if not isinstance(e.get("notes", ""), str):
            self.err(where, "notes must be a string")
        for lf in ("depends_on", "mapping"):
            v = e.get(lf, [])
            if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
                self.err(where, f"{lf} must be a list of strings")
        if isinstance(e.get("mapping"), list) and not e["mapping"]:
            self.err(where, "mapping must cite at least one MAP-### decision")
        self.check_kotor_source(where, e)
        self.check_bg3_impl(where, e)
        tp = e.get("third_party")
        if tp is not None:
            ok = isinstance(tp, list) and all(
                isinstance(x, dict) and x.get("source") and x.get("license") for x in tp)
            if not ok:
                self.err(where, "third_party must be a list of {source, license, ...}")

    def check_kotor_source(self, where: str, e: dict) -> None:
        src = e.get("kotor_source")
        if src is None or src == "":
            self.err(where, "kotor_source is empty")
            return
        if isinstance(src, str):
            if src.startswith("pending-extraction:") and src.split(":", 1)[1].strip():
                if e.get("status") != "proposed":
                    self.err(where, "kotor_source is pending-extraction; only allowed while "
                                    "status is 'proposed' (extract the K1 data first)")
                return
            if src.startswith("none:") and src.split(":", 1)[1].strip():
                return  # BOTOR-original thing with no K1 counterpart; reason is mandatory
            self.err(where, "kotor_source string must be 'pending-extraction: <what>' or "
                            "'none: <reason>'")
            return
        sources = src if isinstance(src, list) else [src]
        if not sources:
            self.err(where, "kotor_source list is empty")
        for one in sources:
            self.check_one_source(where, one)

    def check_one_source(self, where: str, src) -> None:
        if not isinstance(src, dict) or "file" not in src:
            self.err(where, "kotor_source must be {file, row|column} (or a list of them) | "
                            "'pending-extraction: ...' | 'none: ...'")
            return
        fname = str(src["file"])
        if fname.lower().endswith(".2da"):
            tsv = self.ref_dir / "2da" / (fname[:-4].lower() + ".tsv")
            if not tsv.is_file():
                self.err(where, f"kotor_source file '{fname}' not extracted "
                                f"(expected docs/kotor-reference/2da/{tsv.name})")
                return
            if "row" not in src and "column" not in src:
                self.err(where, f"kotor_source for {fname} needs 'row' (index or label) "
                                "and/or 'column'")
                return
            idx, labels, header = self.tsv_rows(tsv)
            if "row" in src and str(src["row"]) not in idx and str(src["row"]) not in labels:
                self.err(where, f"row '{src['row']}' not found in {fname}")
            if "column" in src and str(src["column"]) not in header:
                self.err(where, f"column '{src['column']}' not found in {fname}")
        else:
            p = (self.ref_dir / fname).resolve()
            if self.ref_dir.resolve() not in p.parents or not p.is_file():
                self.err(where, f"kotor_source file '{fname}' not found under docs/kotor-reference/")

    def tsv_rows(self, tsv: Path) -> tuple[set[str], set[str], set[str]]:
        if tsv not in self._tsv_cache:
            idx, labels = set(), set()
            lines = tsv.read_text(encoding="utf-8").splitlines()
            for line in lines[1:]:
                cells = line.split("\t")
                if len(cells) >= 2:
                    idx.add(cells[0])
                    labels.add(cells[1])
            self._tsv_cache[tsv] = (idx, labels, set(lines[0].split("\t")[2:]) if lines else set())
        return self._tsv_cache[tsv]

    def check_bg3_impl(self, where: str, e: dict) -> None:
        impl = e.get("bg3_impl")
        if not isinstance(impl, str) or not impl.strip():
            self.err(where, "bg3_impl is empty")
            return
        for prefix in ("native:", "placeholder:"):
            if impl.startswith(prefix):
                if not impl[len(prefix):].strip():
                    self.err(where, f"bg3_impl '{prefix}' needs a description")
                return
        if not RESREF_RE.match(impl):
            self.err(where, "bg3_impl must be 'native: <mechanic>', 'placeholder: <thing>', "
                            "or a bare resref (stats entry name / UUID, no spaces)")
            return
        if e.get("status") in ("implemented", "verified-in-game") and impl not in self.impl_text():
            self.err(where, f"status is '{e.get('status')}' but resref '{impl}' does not appear "
                            "in any text source under mod/ or poc/")

    def impl_text(self) -> str:
        if self._impl_text is None:
            chunks = []
            for base in ("mod", "poc"):
                d = self.root / base
                if d.is_dir():
                    for p in d.rglob("*"):
                        if p.is_file() and p.suffix.lower() in TEXT_EXT and p.stat().st_size < 5_000_000:
                            chunks.append(p.read_text(encoding="utf-8", errors="replace"))
            self._impl_text = "\n".join(chunks)
        return self._impl_text

    # ---------- cross-entry ----------
    def check_graph(self) -> None:
        for eid, e in self.entries.items():
            where = f"registry:{eid}"
            deps = e.get("depends_on") if isinstance(e.get("depends_on"), list) else []
            for d in deps:
                if d == eid:
                    self.err(where, "depends on itself")
                elif d not in self.entries:
                    self.err(where, f"dangling depends_on '{d}'")
                else:
                    s, ds = e.get("status"), self.entries[d].get("status")
                    if s in STATUSES and ds in STATUSES and STATUSES.index(s) > STATUSES.index(ds):
                        self.err(where, f"status '{s}' is ahead of dependency '{d}' ('{ds}')")
            maps = e.get("mapping") if isinstance(e.get("mapping"), list) else []
            for m in maps:
                if m not in self.map_ids:
                    self.err(where, f"mapping '{m}' is not a decision in docs/MAPPING.md")
                elif self.map_ids[m] == "superseded":
                    self.err(where, f"mapping '{m}' is superseded; cite its replacement")
                elif self.map_ids[m] == "proposed" and e.get("status") != "proposed":
                    self.err(where, f"status '{e.get('status')}' but mapping '{m}' is still only "
                                    "proposed (needs owner approval)")
        # cycles
        color: dict[str, int] = {}

        def visit(n: str, stack: list[str]) -> None:
            color[n] = 1
            for d in self.entries[n].get("depends_on") or []:
                if d not in self.entries:
                    continue
                if color.get(d) == 1:
                    cyc = stack[stack.index(d):] + [d] if d in stack else [n, d]
                    self.err("registry", "dependency cycle: " + " -> ".join(cyc))
                elif color.get(d) is None:
                    visit(d, stack + [d])
            color[n] = 2

        for n in self.entries:
            if color.get(n) is None:
                visit(n, [n])
        # MAPPING.md -> registry
        for ref in sorted(getattr(self, "mapping_reg_refs", set())):
            if ref not in self.entries:
                self.err("docs/MAPPING.md", f"references reg:{ref}, which is not in the registry")
        cited = {m for e in self.entries.values() for m in (e.get("mapping") or [])
                 if isinstance(m, str)}
        for mid, st in self.map_ids.items():
            if st == "decided" and mid not in cited:
                self.warn("docs/MAPPING.md", f"{mid} is decided but no registry entry cites it yet")

    def check_repo_hygiene(self) -> None:
        ga = self.root / ".gitattributes"
        if ga.is_file() and "filter=lfs" in ga.read_text(encoding="utf-8"):
            if shutil.which("git-lfs") is None:
                self.warn(".gitattributes", "Git LFS patterns are configured but git-lfs is not "
                                            "installed on this machine; do not commit binaries here")

    def run(self) -> bool:
        self.load_mapping()
        self.load_registry()
        self.check_graph()
        self.check_repo_hygiene()
        return not self.errors

    def dependents(self, target: str) -> list[str]:
        rev: dict[str, set[str]] = {}
        for eid, e in self.entries.items():
            for d in e.get("depends_on") or []:
                rev.setdefault(d, set()).add(eid)
        seen: set[str] = set()
        todo = [target]
        while todo:
            for n in rev.get(todo.pop(), ()):
                if n not in seen:
                    seen.add(n)
                    todo.append(n)
        return sorted(seen)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--quiet", action="store_true", help="print nothing on success")
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    ap.add_argument("--dependents", metavar="ID", help="list transitive dependents of ID and exit")
    args = ap.parse_args()

    c = Checker(args.root.resolve())
    ok = c.run()
    if args.dependents:
        if args.dependents not in c.entries:
            print(f"unknown id: {args.dependents}", file=sys.stderr)
            return 1
        for d in c.dependents(args.dependents):
            print(d)
        return 0
    if not ok:
        print(f"REGISTRY CHECK FAILED ({len(c.errors)} error(s)):", file=sys.stderr)
        for e in c.errors:
            print(f"  ERROR {e}", file=sys.stderr)
        for w in c.warnings:
            print(f"  warn  {w}", file=sys.stderr)
        return 1
    if not args.quiet:
        for w in c.warnings:
            print(f"warn  {w}")
        pending = sum(1 for e in c.entries.values()
                      if isinstance(e.get("kotor_source"), str)
                      and e["kotor_source"].startswith("pending-extraction"))
        print(f"registry OK: {len(c.entries)} entries, {len(c.map_ids)} mapping decisions, "
              f"{pending} awaiting K1 extraction")
    return 0


if __name__ == "__main__":
    sys.exit(main())
