#!/usr/bin/env python3
"""Zero-dependency CLI for federated historical literature indexing, fetching, OCR QA, and Lean 4 scaffolding."""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Dict, List, Tuple

USER_AGENT = "MPC-Formalization-Hub/0.5 (https://github.com/mpc-formalization-hub)"

CYRILLIC_CONFUSABLES = set("аеорсхуіјѕАЕОРСХУІЈЅ")


def http_get_json(url: str, timeout: int = 20) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def http_download(url: str, dest: Path, max_bytes: int = 250 * 1024 * 1024, timeout: int = 60) -> Tuple[int, str]:
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    h = hashlib.sha256()
    total = 0
    with urllib.request.urlopen(req, timeout=timeout) as resp, dest.open("wb") as f:
        while True:
            chunk = resp.read(65536)
            if not chunk:
                break
            total += len(chunk)
            if total > max_bytes:
                dest.unlink(missing_ok=True)
                raise ValueError(f"File exceeded max_bytes limit ({max_bytes})")
            h.update(chunk)
            f.write(chunk)
    return total, h.hexdigest()


def search_zbmath(query: str, rows: int = 5, jfm_only: bool = False) -> List[Dict]:
    q = f"dt:JFM {query}" if jfm_only else query
    url = (
        "https://api.zbmath.org/v1/document/_search?"
        + urllib.parse.urlencode({"search_string": q, "results_per_page": rows})
    )
    data = http_get_json(url)
    out = []
    for item in (data.get("result") or [])[:rows]:
        zid = str(item.get("identifier") or item.get("id") or "")
        authors = "; ".join(a.get("name", "") for a in (item.get("contributors", {}).get("authors") or [])[:5])
        year = str(item.get("year") or "")
        title = (item.get("title", {}).get("title") or "").strip()
        links = item.get("links") or []
        best_url = f"https://zbmath.org/{zid}" if zid else ""
        for lk in links:
            if lk.get("url"):
                best_url = lk["url"]
                break
        out.append({
            "doc_id": f"{'jfm' if jfm_only else 'zbl'}_{re.sub(r'[^A-Za-z0-9._-]', '_', zid or title[:24])}",
            "source": "zbmath_jfm" if jfm_only else "zbmath",
            "title": title,
            "authors": authors,
            "year": year,
            "identifier": zid,
            "url": best_url,
            "protocol": "manual_lookup",
        })
    return out


def search_crossref(query: str, rows: int = 5) -> List[Dict]:
    url = "https://api.crossref.org/works?" + urllib.parse.urlencode({"query": query, "rows": rows})
    data = http_get_json(url)
    out = []
    for item in (data.get("message", {}).get("items") or [])[:rows]:
        doi = str(item.get("DOI") or "")
        title_list = item.get("title") or []
        title = title_list[0].strip() if title_list else ""
        authors = "; ".join(
            f"{a.get('given', '')} {a.get('family', '')}".strip() for a in (item.get("author") or [])[:5]
        )
        year = ""
        for key in ("published-print", "published-online", "issued", "created"):
            parts = (item.get(key) or {}).get("date-parts") or []
            if parts and parts[0]:
                year = str(parts[0][0])
                break
        out.append({
            "doc_id": f"doi_{re.sub(r'[^A-Za-z0-9._-]', '_', doi or title[:24])}",
            "source": "crossref",
            "title": title,
            "authors": authors,
            "year": year,
            "identifier": doi,
            "url": f"https://doi.org/{doi}" if doi else str(item.get("URL") or ""),
            "protocol": "doi_lookup",
        })
    return out


def search_dblp(query: str, rows: int = 5) -> List[Dict]:
    url = "https://dblp.org/search/publ/api?" + urllib.parse.urlencode({"q": query, "h": rows, "format": "json"})
    data = http_get_json(url)
    out = []
    hits = (data.get("result", {}).get("hits", {}).get("hit")) or []
    for h in hits[:rows]:
        info = h.get("info") or {}
        title = str(info.get("title") or "").strip()
        raw_auth = (info.get("authors") or {}).get("author") or []
        if isinstance(raw_auth, dict):
            raw_auth = [raw_auth]
        authors = "; ".join(str(a.get("text") if isinstance(a, dict) else a) for a in raw_auth[:5])
        key = str(info.get("key") or title[:24])
        out.append({
            "doc_id": f"dblp_{re.sub(r'[^A-Za-z0-9._-]', '_', key)}",
            "source": "dblp",
            "title": title,
            "authors": authors,
            "year": str(info.get("year") or ""),
            "identifier": key,
            "url": str(info.get("ee") or info.get("url") or ""),
            "protocol": "manual_lookup",
        })
    return out


def search_inspire(query: str, rows: int = 5) -> List[Dict]:
    url = "https://inspirehep.net/api/literature?" + urllib.parse.urlencode({"q": query, "size": rows})
    data = http_get_json(url)
    out = []
    for hit in ((data.get("hits") or {}).get("hits") or [])[:rows]:
        meta = hit.get("metadata") or {}
        hid = str(hit.get("id") or "")
        titles = meta.get("titles") or []
        title = str(titles[0].get("title") if titles else "").strip()
        authors = "; ".join(str(a.get("full_name") or "") for a in (meta.get("authors") or [])[:5])
        year = str((meta.get("earliest_date") or "")[:4])
        out.append({
            "doc_id": f"inspire_{hid}",
            "source": "inspire",
            "title": title,
            "authors": authors,
            "year": year,
            "identifier": hid,
            "url": f"https://inspirehep.net/literature/{hid}" if hid else "",
            "protocol": "manual_lookup",
        })
    return out


def search_ia(query: str, rows: int = 5) -> List[Dict]:
    q = f'({query}) AND mediatype:texts'
    params = [
        ("q", q),
        ("fl[]", "identifier"),
        ("fl[]", "title"),
        ("fl[]", "creator"),
        ("fl[]", "year"),
        ("rows", str(rows)),
        ("output", "json"),
    ]
    url = "https://archive.org/advancedsearch.php?" + urllib.parse.urlencode(params)
    data = http_get_json(url)
    out = []
    for doc in ((data.get("response") or {}).get("docs") or [])[:rows]:
        ident = str(doc.get("identifier") or "")
        creator = doc.get("creator") or ""
        if isinstance(creator, list):
            creator = "; ".join(str(c) for c in creator[:5])
        out.append({
            "doc_id": f"ia_{re.sub(r'[^A-Za-z0-9._-]', '_', ident)}",
            "source": "ia",
            "title": str(doc.get("title") or "").strip(),
            "authors": str(creator),
            "year": str(doc.get("year") or ""),
            "identifier": ident,
            "url": f"https://archive.org/details/{ident}" if ident else "",
            "protocol": "ia_item",
        })
    return out


SOURCE_FN = {
    "zbmath": lambda q, r: search_zbmath(q, r, jfm_only=False),
    "zbmath_jfm": lambda q, r: search_zbmath(q, r, jfm_only=True),
    "crossref": search_crossref,
    "dblp": search_dblp,
    "inspire": search_inspire,
    "ia": search_ia,
}


def run_federated_search(query: str, sources: List[str], rows: int = 5) -> List[Dict]:
    results = []
    for s in sources:
        fn = SOURCE_FN.get(s.strip())
        if not fn:
            continue
        try:
            results.extend(fn(query, rows))
        except Exception as exc:
            print(f"[WARN] source={s} query={query!r} failed: {exc}", file=sys.stderr)
    return results


def parse_simple_watch_yaml(path: Path) -> Tuple[int, List[Dict]]:
    """Minimal parser for provenance/cloud_watch_queries.yaml (no PyYAML required)."""
    max_rows = 5
    queries: List[Dict] = []
    cur: Dict = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("max_results_per_source:"):
            max_rows = int(line.split(":", 1)[1].strip())
        elif line.startswith("- name:"):
            if cur:
                queries.append(cur)
            cur = {"name": line.split(":", 1)[1].strip().strip('"' + "'"), "sources": ["zbmath", "crossref", "ia"]}
        elif line.startswith("query:") and cur:
            cur["query"] = line.split(":", 1)[1].strip().strip('"' + "'")
        elif line.startswith("sources:") and cur:
            val = line.split(":", 1)[1].strip().strip("[]")
            cur["sources"] = [x.strip().strip('"' + "'") for x in val.split(",") if x.strip()]
    if cur:
        queries.append(cur)
    return max_rows, queries


def qa_check_text(text: str) -> Dict:
    display_count = len(re.findall(r"(?<!\\)\$\$", text))
    begins = re.findall(r"\\begin\{([^}]+)\}", text)
    ends = re.findall(r"\\end\{([^}]+)\}", text)
    inline_count = len(re.findall(r"(?<!\\)(?<!\$)\$(?!\$)", text))
    stack = []
    environment_mismatch = False
    for kind, name in re.findall(r"\\(begin|end)\{([^}]+)\}", text):
        if kind == "begin":
            stack.append(name)
        elif not stack or stack.pop() != name:
            environment_mismatch = True
    environment_mismatch |= bool(stack)
    lefts = len(re.findall(r"\\left\b", text))
    rights = len(re.findall(r"\\right\b", text))
    uncertain = len(re.findall(r"\[\?UNCERTAIN", text))

    # Extract math segments and detect confusable Cyrillic letters inside math mode
    math_segs = re.findall(r"\$\$(.*?)\$\$|\$([^$]+)\$", text, flags=re.S)
    cyrillic_hits = []
    for seg in math_segs:
        body = seg[0] or seg[1]
        found = sorted({ch for ch in body if ch in CYRILLIC_CONFUSABLES})
        if found:
            cyrillic_hits.extend(found)
    cyrillic_hits = sorted(set(cyrillic_hits))

    warnings = []
    if display_count % 2 != 0:
        warnings.append("unbalanced_display_math_$$")
    if inline_count % 2:
        warnings.append("unbalanced_inline_math")
    if environment_mismatch:
        warnings.append("mismatched_latex_environment")
    if len(begins) != len(ends):
        warnings.append(f"unbalanced_begin_end ({len(begins)} vs {len(ends)})")
    if lefts != rights:
        warnings.append(f"unbalanced_left_right ({lefts} vs {rights})")
    if uncertain > 0:
        warnings.append(f"uncertain_ocr_tokens={uncertain}")
    if cyrillic_hits:
        warnings.append("cyrillic_confusables_in_math=" + "".join(cyrillic_hits))
    if len(text.strip()) < 50:
        warnings.append("very_short_text")

    grade = "A_clean_syntax"
    if warnings:
        grade = "C_manual_review_required" if (uncertain > 0 or cyrillic_hits or display_count % 2 != 0 or inline_count % 2 or environment_mismatch) else "B_check_warnings"

    return {
        "grade": grade,
        "char_count": len(text),
        "warnings": warnings,
        "lean_status": "not_formalized",
    }


def cmd_search(args: argparse.Namespace) -> int:
    sources = [s.strip() for s in args.sources.split(",") if s.strip()]
    hits = run_federated_search(args.query, sources, args.rows)
    if args.json:
        print(json.dumps(hits, ensure_ascii=False, indent=2))
    else:
        print(f"Found {len(hits)} candidate(s):")
        for h in hits:
            print(f"- [{h['source']}] ({h['year'] or '?'}) {h['title']} | {h['authors']} | {h['url']}")
    return 0


def cmd_cloud_sync(args: argparse.Namespace) -> int:
    watch = Path(args.watch)
    out_csv = Path(args.out)
    out_csv.parent.mkdir(parents=True, exist_ok=True)

    existing_ids = set()
    rows_all = []
    headers = ["doc_id", "source", "title", "authors", "year", "identifier", "url", "protocol", "status", "discovered_at"]
    if out_csv.exists():
        with out_csv.open("r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for r in reader:
                rows_all.append(r)
                if r.get("doc_id"):
                    existing_ids.add(r["doc_id"])

    max_rows, queries = parse_simple_watch_yaml(watch)
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    added = 0
    for q in queries:
        if not q.get("query"):
            continue
        hits = run_federated_search(q["query"], q.get("sources", ["zbmath", "crossref", "ia"]), max_rows)
        for h in hits:
            if h["doc_id"] in existing_ids:
                continue
            existing_ids.add(h["doc_id"])
            h["status"] = "candidate"
            h["discovered_at"] = now
            rows_all.append(h)
            added += 1

    with out_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=headers, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows_all)

    print(f"[OK] cloud-sync complete: +{added} new candidate(s), {len(rows_all)} total -> {out_csv}")
    return 0


def cmd_fetch(args: argparse.Namespace) -> int:
    dest_dir = Path(args.out_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)
    locator = args.locator.strip()
    if locator.startswith("arxiv:"):
        aid = locator.split(":", 1)[1].strip()
        url = f"https://arxiv.org/pdf/{aid}.pdf"
        out_file = dest_dir / f"arxiv_{re.sub(r'[^A-Za-z0-9._-]', '_', aid)}.pdf"
    elif locator.startswith("ia:"):
        ident = locator.split(":", 1)[1].strip()
        meta = http_get_json(f"https://archive.org/metadata/{urllib.parse.quote(ident)}")
        if str((meta.get("metadata") or {}).get("access-restricted-item", "")).lower() == "true":
            raise SystemExit("Restricted Internet Archive item; do not bypass borrowing/access controls")
        pdf_name = None
        for fobj in meta.get("files") or []:
            nm = str(fobj.get("name") or "")
            if nm.lower().endswith(".pdf") and str(fobj.get("private", "")).lower() != "true":
                pdf_name = nm
                break
        if not pdf_name:
            raise SystemExit(f"[ERR] No PDF file found in Internet Archive item: {ident}")
        url = f"https://archive.org/download/{urllib.parse.quote(ident)}/{urllib.parse.quote(pdf_name)}"
        out_file = dest_dir / f"ia_{re.sub(r'[^A-Za-z0-9._-]', '_', ident)}.pdf"
    elif locator.startswith("https://"):
        url = locator
        suffix = Path(urllib.parse.urlparse(url).path).suffix or ".bin"
        digest = hashlib.sha256(url.encode("utf-8")).hexdigest()[:10]
        out_file = dest_dir / f"fetch_{digest}{suffix}"
    else:
        raise SystemExit(f"[ERR] Unsupported locator format: {locator} (use arxiv:<id>, ia:<id>, or https://...)")

    size, sha = http_download(url, out_file)
    meta_out = out_file.with_suffix(out_file.suffix + ".meta.json")
    meta_out.write_text(
        json.dumps({"locator": locator, "url": url, "file": out_file.name, "bytes": size, "sha256": sha}, indent=2),
        encoding="utf-8",
    )
    print(f"[OK] Downloaded {size:,} bytes -> {out_file} (sha256={sha[:16]}...)")
    print("[NOTE] Keep downloaded third-party PDFs in workspace/ only; do NOT commit to git.")
    return 0


def cmd_qa_ocr(args: argparse.Namespace) -> int:
    text = Path(args.file).read_text(encoding="utf-8", errors="replace")
    report = qa_check_text(text)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


def cmd_scaffold(args: argparse.Namespace) -> int:
    zone_dir = Path("MPCStatements/Historical") if args.zone == "statements" else Path("MPCCandidates")
    zone_dir.mkdir(parents=True, exist_ok=True)
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,79}", args.name):
        raise SystemExit("Invalid Lean scaffold name; use 1–80 ASCII letters, digits, underscores")
    safe_name = args.name
    def comment_safe(value):
        return str(value).replace("-/", "- /").replace("/-", "/ -").replace("\n", " ").replace("\r", " ")
    if (zone_dir / f"{safe_name}.lean").exists():
        raise SystemExit("Refusing to overwrite existing scaffold")
    out_file = zone_dir / f"{safe_name}.lean"
    ns = "MPCStatements.Historical" if args.zone == "statements" else "MPCCandidates"
    body = f"""-- SPDX-License-Identifier: Apache-2.0
import Mathlib.Tactic

/-!
# {args.name}

* **Source ID**: `{comment_safe(args.doc_id)}`
* **Locator / URL**: {comment_safe(args.source_url or 'TODO: insert DOI / Zbl / JFM / IA URL')}
* **Zone**: `{ns}`
* **Review status**: `unchecked` (verify quantifiers, inequalities, and hypotheses against original scan!)
-/

namespace {ns}

theorem {safe_name.lower()} : True := by
  sorry

end {ns}
"""
    out_file.write_text(body, encoding="utf-8")
    print(f"[OK] Generated Lean 4 scaffold -> {out_file}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="mpc-hub", description="MPC Formalization Hub CLI")
    sub = p.add_subparsers(dest="cmd", required=True)

    ps = sub.add_parser("search", help="Federated live search across open math/physics/CS indexes")
    ps.add_argument("query")
    ps.add_argument("--sources", default="zbmath_jfm,zbmath,crossref,dblp,inspire,ia")
    ps.add_argument("--rows", type=int, default=5)
    ps.add_argument("--json", action="store_true")
    ps.set_defaults(func=cmd_search)

    pc = sub.add_parser("cloud-sync", help="Run batch discovery from provenance/cloud_watch_queries.yaml")
    pc.add_argument("--watch", default="provenance/cloud_watch_queries.yaml")
    pc.add_argument("--out", default="provenance/discovered_candidates.csv")
    pc.set_defaults(func=cmd_cloud_sync)

    pf = sub.add_parser("fetch", help="Download a legal/open paper into ignored workspace/")
    pf.add_argument("locator", help="arxiv:<id>, ia:<identifier>, or direct https:// URL")
    pf.add_argument("--out-dir", default="workspace/downloads")
    pf.set_defaults(func=cmd_fetch)

    pq = sub.add_parser("qa-ocr", help="Audit an OCR Markdown/LaTeX file for Lean 4 risk traps")
    pq.add_argument("file")
    pq.set_defaults(func=cmd_qa_ocr)

    pl = sub.add_parser("scaffold", help="Generate a Lean 4 statement/draft file with provenance header")
    pl.add_argument("doc_id")
    pl.add_argument("--name", required=True)
    pl.add_argument("--zone", choices=["statements", "candidates"], default="candidates")
    pl.add_argument("--source-url", default="")
    pl.set_defaults(func=cmd_scaffold)

    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())