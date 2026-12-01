#!/usr/bin/env python3
"""Search the Internet Archive or list an item's files. Standard library only.

  ia_search.py "query" [--collection prelinger] [--mediatype movies|audio] [--rows 20]
  ia_search.py --files IDENTIFIER
"""
import argparse
import json
import urllib.parse
import urllib.request

UA = {"User-Agent": "archivo-internet-footage/1.0"}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def search(query, collection, mediatype, rows):
    q = f"({query})"
    if collection:
        q = f"collection:{collection} AND {q}"
    if mediatype:
        q += f" AND mediatype:{mediatype}"
    params = [("q", q), ("rows", str(rows)), ("output", "json"), ("sort[]", "downloads desc")]
    for f in ("identifier", "title", "year", "licenseurl", "downloads"):
        params.append(("fl[]", f))
    data = get("https://archive.org/advancedsearch.php?" + urllib.parse.urlencode(params))
    for d in data["response"]["docs"]:
        print(f"{d.get('identifier')}\t{d.get('year', '')}\t{d.get('title', '')}\t{d.get('licenseurl', '')}")
        print(f"    https://archive.org/details/{d.get('identifier')}")


def files(identifier):
    meta = get(f"https://archive.org/metadata/{urllib.parse.quote(identifier)}")
    m = meta.get("metadata", {})
    print(f"# {m.get('title')} ({m.get('year', m.get('date', ''))})")
    print(f"# licencia: {m.get('licenseurl') or m.get('rights') or 'no indicada: verificar'}")
    for f in meta.get("files", []):
        if f.get("source") == "metadata":
            continue
        size = int(f.get("size", 0) or 0) / 1e6
        print(f"{f.get('format', ''):<22} {size:8.1f} MB  https://archive.org/download/{identifier}/{urllib.parse.quote(f['name'])}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("query", nargs="?")
    ap.add_argument("--collection")
    ap.add_argument("--mediatype")
    ap.add_argument("--rows", type=int, default=20)
    ap.add_argument("--files")
    a = ap.parse_args()
    if a.files:
        files(a.files)
    elif a.query:
        search(a.query, a.collection, a.mediatype, a.rows)
    else:
        ap.print_help()
