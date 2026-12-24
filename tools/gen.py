#!/usr/bin/env python3
"""Generate the Go vanity-import pages for clearancehq.dev/clearance.

Package list, first match wins:
  1. --packages FILE            (one import path per line)
  2. /Users/jerf/projects/clearance/_handoff/sep19-packages.txt, when it exists
  3. `go list ./...` in --module-dir (read-only), module prefix rewritten

Both github.com/jfillman/clearance and clearancehq.dev/clearance prefixes are accepted.
Writes clearance/index.html, clearance/<pkg>/index.html, 404.html, index.html.
Stale generated dirs under clearance/ are removed first.
"""
import argparse, html, os, shutil, subprocess, sys

VANITY = "clearancehq.dev/clearance"
OLD = "github.com/jfillman/clearance"
REPO = "https://github.com/clearance-io/clearance"
DOCS = "https://docs.clearancehq.dev"
HANDOFF = "/Users/jerf/projects/clearance/_handoff/sep19-packages.txt"
DEFAULT_MODULE_DIR = "/Users/jerf/projects/clearance/clearance"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(args):
    if args.packages:
        lines = open(args.packages).read().split()
    elif os.path.exists(HANDOFF):
        lines = open(HANDOFF).read().split()
    else:
        lines = subprocess.run(["go", "list", "./..."], cwd=args.module_dir, check=True,
                               capture_output=True, text=True).stdout.split()
    subs = set()
    for l in lines:
        l = l.strip()
        if not l or l.startswith("#"):
            continue
        for p in (OLD, VANITY):
            if l == p or l.startswith(p + "/"):
                l = VANITY + l[len(p):]
                break
        else:
            sys.exit("unexpected package path: " + l)
        if l != VANITY:
            subs.add(l[len(VANITY) + 1:])
    return sorted(subs)


def page(import_path, sub):
    d = "/" + sub if sub else ""
    # {/dir} is relative to the go-import prefix, so the templates are identical on every page
    src = (f"{VANITY} {REPO} {REPO}/tree/main{{/dir}} "
           f"{REPO}/blob/main{{/dir}}/{{file}}#L{{line}}")
    e = html.escape
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="go-import" content="{e(VANITY)} git {e(REPO)}">
<meta name="go-source" content="{e(src)}">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(import_path)}</title>
</head>
<body>
<h1>{e(import_path)}</h1>
<p>This is a Go import path. Use it with <code>go get {e(import_path)}</code>.</p>
<ul>
<li>Source: <a href="{e(REPO)}{e('/tree/main' + d)}">{e(REPO)}</a></li>
<li>Documentation: <a href="{e(DOCS)}">{e(DOCS)}</a></li>
</ul>
</body>
</html>
"""


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as fh:
        fh.write(text)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--packages")
    ap.add_argument("--module-dir", default=DEFAULT_MODULE_DIR)
    args = ap.parse_args()
    subs = load(args)
    out = os.path.join(ROOT, "clearance")
    shutil.rmtree(out, ignore_errors=True)
    write(os.path.join(out, "index.html"), page(VANITY, ""))
    # every package directory, plus each parent directory so intermediate paths also resolve
    dirs = set()
    for s in subs:
        parts = s.split("/")
        for i in range(1, len(parts) + 1):
            dirs.add("/".join(parts[:i]))
    for s in sorted(dirs):
        write(os.path.join(out, s, "index.html"), page(f"{VANITY}/{s}", s))
    root_page = page(VANITY, "")
    write(os.path.join(ROOT, "404.html"), root_page)
    write(os.path.join(ROOT, "index.html"), root_page)
    print(f"wrote root + {len(dirs)} directories ({len(subs)} packages)")


main()
