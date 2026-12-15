#!/usr/bin/env python3
"""Dump KOTOR 1 reference data to text under docs/kotor-reference/.

Standard library only (no PyKotor needed). Reads the K1 install read-only:
  chitin.key + data/*.bif  -> every 2DA table  -> docs/kotor-reference/2da/<name>.tsv
  dialog.tlk               -> the strings referenced by 2DA "name" columns
                              -> docs/kotor-reference/tlk/strings.tsv
  + docs/kotor-reference/INDEX.md and manifest.json (install fingerprint, per-table hashes)

Usage:
    python scripts/extract_kotor.py --kotor-dir "<K1 install dir>"
    KOTOR1_DIR=<dir> python scripts/extract_kotor.py
    python scripts/extract_kotor.py                  # tries common install locations
    python scripts/extract_kotor.py --self-test      # format round-trip on synthetic data

See docs/kotor-reference/EXTRACTION.md.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import struct
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DEFAULT = ROOT / "docs" / "kotor-reference"
RESTYPE_2DA = 2017
EMPTY = "****"

COMMON_DIRS = [
    "~/.steam/steam/steamapps/common/swkotor",
    "~/.local/share/Steam/steamapps/common/swkotor",
    "~/.var/app/com.valvesoftware.Steam/.local/share/Steam/steamapps/common/swkotor",
    "C:/Program Files (x86)/Steam/steamapps/common/swkotor",
    "C:/Program Files/Steam/steamapps/common/swkotor",
    "C:/GOG Games/Star Wars - KotOR",
    "C:/Program Files (x86)/GOG Galaxy/Games/Star Wars - KotOR",
    "C:/Program Files (x86)/LucasArts/SWKotOR",
]


class ExtractError(Exception):
    pass


# ---------------------------------------------------------------- helpers
def ci_child(parent: Path, name: str) -> Path | None:
    """Case-insensitive child lookup (K1 paths are Windows-cased)."""
    direct = parent / name
    if direct.exists():
        return direct
    if not parent.is_dir():
        return None
    low = name.lower()
    for c in parent.iterdir():
        if c.name.lower() == low:
            return c
    return None


def ci_path(base: Path, rel: str) -> Path | None:
    cur = base
    for part in rel.replace("\\", "/").split("/"):
        if not part:
            continue
        nxt = ci_child(cur, part)
        if nxt is None:
            return None
        cur = nxt
    return cur


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def clean_cell(s: str) -> str:
    s = s.replace("\t", " ").replace("\r", " ").replace("\n", " ")
    return s if s != "" else EMPTY


# ---------------------------------------------------------------- KEY / BIF
def read_key(key_path: Path):
    """Return (bif_names, resources) where resources = [(resref, restype, bif_index, res_index)]."""
    d = key_path.read_bytes()
    if d[:8] != b"KEY V1  ":
        raise ExtractError(f"{key_path}: not a KEY V1 file (header {d[:8]!r})")
    bif_count, key_count, off_files, off_keys = struct.unpack_from("<4I", d, 8)
    bifs = []
    for i in range(bif_count):
        _size, name_off, name_len, _drives = struct.unpack_from("<IIHH", d, off_files + 12 * i)
        bifs.append(d[name_off:name_off + name_len].split(b"\0")[0].decode("ascii", "replace"))
    resources = []
    for i in range(key_count):
        o = off_keys + 22 * i
        resref = d[o:o + 16].split(b"\0")[0].decode("ascii", "replace").lower()
        restype, resid = struct.unpack_from("<HI", d, o + 16)
        resources.append((resref, restype, resid >> 20, resid & 0xFFFFF))
    return bifs, resources


def read_bif_table(bif_path: Path) -> dict[int, tuple[int, int, int]]:
    """Return {res_index: (offset, size, restype)} for the variable resource table."""
    with bif_path.open("rb") as f:
        head = f.read(20)
        if head[:8] != b"BIFFV1  ":
            raise ExtractError(f"{bif_path}: not a BIFF V1 file (header {head[:8]!r})")
        var_count, _fixed, var_off = struct.unpack_from("<3I", head, 8)
        f.seek(var_off)
        raw = f.read(16 * var_count)
    table = {}
    for i in range(var_count):
        rid, off, size, rtype = struct.unpack_from("<4I", raw, 16 * i)
        table[rid & 0xFFFFF] = (off, size, rtype)
    return table


# ---------------------------------------------------------------- 2DA
def parse_2da(data: bytes, name: str = "?"):
    """Return (columns, [(row_label, [cells])]). Handles binary V2.b and text V2.0."""
    magic = data[:8]
    if magic == b"2DA V2.b":
        return _parse_2da_binary(data, name)
    if magic == b"2DA V2.0":
        return _parse_2da_text(data, name)
    raise ExtractError(f"{name}: unknown 2DA header {magic!r}")


def _parse_2da_binary(d: bytes, name: str):
    pos = 9  # 8-byte magic + '\n'
    end = d.index(b"\0", pos)
    cols = [c.decode("cp1252") for c in d[pos:end].split(b"\t") if c != b""]
    pos = end + 1
    (rows,) = struct.unpack_from("<I", d, pos)
    pos += 4
    labels = []
    for _ in range(rows):
        t = d.index(b"\t", pos)
        labels.append(d[pos:t].decode("cp1252"))
        pos = t + 1
    n = rows * len(cols)
    offsets = struct.unpack_from(f"<{n}H", d, pos)
    pos += 2 * n + 2  # offsets + u16 data size
    base = pos
    out = []
    cache: dict[int, str] = {}
    for r in range(rows):
        cells = []
        for c in range(len(cols)):
            off = offsets[r * len(cols) + c]
            if off not in cache:
                e = d.find(b"\0", base + off)
                if e < 0:
                    raise ExtractError(f"{name}: cell offset {off} runs past end of data")
                cache[off] = d[base + off:e].decode("cp1252")
            cells.append(cache[off])
        out.append((labels[r], cells))
    return cols, out


def _parse_2da_text(d: bytes, name: str):
    import shlex
    lines = d.decode("cp1252").splitlines()
    body = [ln for ln in lines[1:] if ln.strip() and not ln.strip().upper().startswith("DEFAULT:")]
    if not body:
        return [], []
    cols = body[0].split()
    out = []
    for ln in body[1:]:
        parts = shlex.split(ln)
        cells = [("" if c == EMPTY else c) for c in parts[1:]]
        cells += [""] * (len(cols) - len(cells))
        out.append((parts[0], cells[:len(cols)]))
    return cols, out


def build_2da_binary(cols: list[str], rows: list[tuple[str, list[str]]]) -> bytes:
    """Writer used only by --self-test."""
    out = b"2DA V2.b\n" + b"".join(c.encode() + b"\t" for c in cols) + b"\0"
    out += struct.pack("<I", len(rows)) + b"".join(l.encode() + b"\t" for l, _ in rows)
    blob, offs, seen = b"", [], {}
    for _, cells in rows:
        for c in cells:
            if c not in seen:
                seen[c] = len(blob)
                blob += c.encode("cp1252") + b"\0"
            offs.append(seen[c])
    return out + struct.pack(f"<{len(offs)}H", *offs) + struct.pack("<H", len(blob)) + blob


# ---------------------------------------------------------------- TLK
class Tlk:
    def __init__(self, path: Path):
        self.d = path.read_bytes()
        if self.d[:8] != b"TLK V3.0":
            raise ExtractError(f"{path}: not a TLK V3.0 file (header {self.d[:8]!r})")
        self.language, self.count, self.str_off = struct.unpack_from("<3I", self.d, 8)

    def get(self, strref: int) -> str | None:
        if not 0 <= strref < self.count:
            return None
        o = 20 + 40 * strref
        off, size = struct.unpack_from("<II", self.d, o + 28)
        return self.d[self.str_off + off:self.str_off + off + size].decode("cp1252", "replace")


# ---------------------------------------------------------------- extraction
def find_install(arg: str | None) -> Path:
    candidates = [arg] if arg else []
    if not arg and os.environ.get("KOTOR1_DIR"):
        candidates.append(os.environ["KOTOR1_DIR"])
    if not candidates:
        candidates = COMMON_DIRS
    for c in candidates:
        p = Path(c).expanduser()
        if p.is_dir() and ci_child(p, "chitin.key"):
            return p
    raise ExtractError(
        "K1 install not found. Pass --kotor-dir or set KOTOR1_DIR to the folder containing "
        "chitin.key. Tried: " + ", ".join(str(c) for c in candidates))


def guard_is_k1(install: Path, force: bool) -> str:
    """BOTOR's reference campaign is KOTOR 1. Refuse a TSL install."""
    if ci_child(install, "swkotor2.exe") or ci_child(install, "KOTOR2.app"):
        raise ExtractError(f"{install} looks like KOTOR 2 (TSL). BOTOR's reference is KOTOR 1.")
    exe = ci_child(install, "swkotor.exe")
    if exe:
        return f"swkotor.exe sha256={sha256_file(exe)} size={exe.stat().st_size}"
    if not force:
        raise ExtractError(f"{install}: swkotor.exe not found, cannot confirm this is KOTOR 1. "
                           "Re-run with --force if this is a K1 install on a non-Windows port.")
    return "swkotor.exe not found (forced)"


def is_strref_column(col: str, with_desc: bool) -> bool:
    c = col.lower()
    if "desc" in c:
        return with_desc
    return "name" in c or "strref" in c


def extract(install: Path, out: Path, with_desc: bool, force: bool) -> int:
    fingerprint = guard_is_k1(install, force)
    key_path = ci_child(install, "chitin.key")
    bif_names, resources = read_key(key_path)
    wanted = sorted((r for r in resources if r[1] == RESTYPE_2DA), key=lambda r: r[0])
    if not wanted:
        raise ExtractError("chitin.key lists no 2DA resources; is this a complete install?")

    out_2da = out / "2da"
    out_2da.mkdir(parents=True, exist_ok=True)
    for old in out_2da.glob("*.tsv"):
        old.unlink()
    bif_tables: dict[int, tuple[Path, dict]] = {}
    index_rows, manifest_tables = [], {}
    strrefs: dict[int, set[str]] = {}
    problems = []

    for resref, _rt, bif_i, res_i in wanted:
        if bif_i not in bif_tables:
            bp = ci_path(install, bif_names[bif_i])
            if bp is None:
                raise ExtractError(f"BIF '{bif_names[bif_i]}' listed in chitin.key not found")
            bif_tables[bif_i] = (bp, read_bif_table(bp))
        bp, table = bif_tables[bif_i]
        if res_i not in table:
            problems.append(f"{resref}: resource index {res_i} missing from {bp.name}")
            continue
        off, size, _ = table[res_i]
        with bp.open("rb") as f:
            f.seek(off)
            raw = f.read(size)
        try:
            cols, rows = parse_2da(raw, resref)
        except (ExtractError, ValueError, struct.error) as e:
            problems.append(f"{resref}: {e}")
            continue
        lines = ["row_index\trow_label\t" + "\t".join(cols)]
        for i, (label, cells) in enumerate(rows):
            lines.append(f"{i}\t{clean_cell(label)}\t" + "\t".join(clean_cell(c) for c in cells))
        (out_2da / f"{resref}.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8")
        digest = hashlib.sha256(raw).hexdigest()
        index_rows.append((resref, len(rows), len(cols), bif_names[bif_i].replace("\\", "/"), digest))
        manifest_tables[resref] = {"rows": len(rows), "cols": len(cols), "sha256": digest,
                                   "bif": bif_names[bif_i].replace("\\", "/")}
        for ci, col in enumerate(cols):
            if is_strref_column(col, with_desc):
                vals = [cells[ci] for _, cells in rows if cells[ci] != ""]
                nums = [v for v in vals if v.isdigit()]
                if nums and len(nums) >= 0.8 * len(vals):
                    for v in nums:
                        strrefs.setdefault(int(v), set()).add(f"{resref}.{col}")

    # strings
    tlk_path = ci_child(install, "dialog.tlk")
    n_strings = 0
    if tlk_path:
        tlk = Tlk(tlk_path)
        (out / "tlk").mkdir(exist_ok=True)
        lines = ["strref\ttext\treferenced_by"]
        for ref in sorted(strrefs):
            text = tlk.get(ref)
            if text is None:
                continue
            text = text.replace("\\", "\\\\").replace("\t", " ").replace("\r", "").replace("\n", "\\n")
            lines.append(f"{ref}\t{text}\t{','.join(sorted(strrefs[ref]))}")
            n_strings += 1
        (out / "tlk" / "strings.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    else:
        problems.append("dialog.tlk not found: 2DA name strrefs were NOT resolved")

    override = ci_child(install, "override")
    shadowed = sorted(p.stem.lower() for p in override.iterdir()
                      if p.suffix.lower() == ".2da") if override and override.is_dir() else []

    manifest = {
        "game": "KOTOR 1",
        "install_fingerprint": fingerprint,
        "chitin_key_sha256": sha256_file(key_path),
        "dialog_tlk_sha256": sha256_file(tlk_path) if tlk_path else None,
        "tlk_language_id": tlk.language if tlk_path else None,
        "descriptions_included": with_desc,
        "override_2da_present_but_ignored": shadowed,
        "tables": manifest_tables,
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n",
                                       encoding="utf-8")
    md = ["# K1 reference index", "",
          "Generated by `scripts/extract_kotor.py`. Do not edit by hand; re-run the script.", "",
          f"- Install fingerprint: `{fingerprint}`",
          f"- Tables: {len(index_rows)} · resolved name strings: {n_strings}",
          f"- Override 2DAs present in the install but ignored (vanilla BIF data is the source "
          f"of truth): {', '.join(shadowed) if shadowed else 'none'}", "",
          "| table | rows | cols | bif | sha256 (first 12) |", "|---|---|---|---|---|"]
    md += [f"| [{n}.2da](2da/{n}.tsv) | {r} | {c} | {b} | `{h[:12]}` |" for n, r, c, b, h in index_rows]
    if problems:
        md += ["", "## Problems", ""] + [f"- {p}" for p in problems]
    (out / "INDEX.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    print(f"extracted {len(index_rows)} 2DA tables and {n_strings} strings to {out}")
    for p in problems:
        print(f"PROBLEM: {p}", file=sys.stderr)
    return 1 if problems else 0


# ---------------------------------------------------------------- self-test
def self_test() -> int:
    cols = ["label", "name", "hitdie"]
    rows = [("0", ["Alpha", "5", "10"]), ("1", ["Beta", "6", ""]), ("2", ["Gamma", "", "8"])]
    twoda = build_2da_binary(cols, rows)
    with tempfile.TemporaryDirectory() as td:
        inst = Path(td) / "install"
        (inst / "data").mkdir(parents=True)
        (inst / "swkotor.exe").write_bytes(b"fake")
        # BIF: one variable resource (index 3 to exercise id mapping)
        pad = b"JUNK" * 5
        bif = b"BIFFV1  " + struct.pack("<3I", 1, 0, 20)
        bif += struct.pack("<4I", (0 << 20) | 3, 20 + 16 + len(pad), len(twoda), RESTYPE_2DA)
        bif += pad + twoda
        (inst / "data" / "2da.bif").write_bytes(bif)
        # KEY
        bifname = b"data\\2da.bif\0"
        off_files = 64
        off_names = off_files + 12
        off_keys = off_names + len(bifname)
        key = b"KEY V1  " + struct.pack("<6I", 1, 1, off_files, off_keys, 100, 1) + b"\0" * 32
        key += struct.pack("<IIHH", len(bif), off_names, len(bifname), 1) + bifname
        key += b"testtable".ljust(16, b"\0") + struct.pack("<HI", RESTYPE_2DA, (0 << 20) | 3)
        (inst / "chitin.key").write_bytes(key)
        # TLK with 7 strings
        strings = [f"String {i}".encode() for i in range(7)]
        entries, blob = b"", b""
        for s in strings:
            entries += struct.pack("<I16sIIIIf", 1, b"", 0, 0, len(blob), len(s), 0.0)
            blob += s
        (inst / "dialog.tlk").write_bytes(
            b"TLK V3.0" + struct.pack("<3I", 0, len(strings), 20 + len(entries)) + entries + blob)

        out = Path(td) / "out"
        rc = extract(inst, out, with_desc=False, force=False)
        got = (out / "2da" / "testtable.tsv").read_text().splitlines()
        want = ["row_index\trow_label\tlabel\tname\thitdie", "0\t0\tAlpha\t5\t10",
                "1\t1\tBeta\t6\t****", "2\t2\tGamma\t****\t8"]
        strs = (out / "tlk" / "strings.tsv").read_text().splitlines()
        want_s = ["strref\ttext\treferenced_by", "5\tString 5\ttesttable.name",
                  "6\tString 6\ttesttable.name"]
        ok = rc == 0 and got == want and strs == want_s
        # TSL guard
        (inst / "swkotor2.exe").write_bytes(b"x")
        try:
            guard_is_k1(inst, False)
            ok = False
            print("TSL guard did not fire")
        except ExtractError:
            pass
    if not ok:
        print("self-test FAILED", got, strs, sep="\n")
        return 1
    print("self-test ok: KEY/BIF/2DA/TLK round-trip on synthetic data "
          "(synthetic data only; real-install results are in docs/kotor-reference/INDEX.md)")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--kotor-dir", help="K1 install dir (contains chitin.key). Env: KOTOR1_DIR")
    ap.add_argument("--out", type=Path, default=OUT_DEFAULT)
    ap.add_argument("--with-descriptions", action="store_true",
                    help="also resolve description strrefs (long copyrighted text; off by default)")
    ap.add_argument("--force", action="store_true", help="skip the swkotor.exe presence check")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    try:
        install = find_install(args.kotor_dir)
        return extract(install, args.out, args.with_descriptions, args.force)
    except ExtractError as e:
        print(f"extract_kotor: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
