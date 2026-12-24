# clearance-io/go

Static GitHub Pages site that serves the Go vanity import path `clearancehq.dev/clearance`
(spec SEP-19, decision D-2). Every page carries:

    <meta name="go-import" content="clearancehq.dev/clearance git https://github.com/clearance-io/clearance">
    <meta name="go-source" content="clearancehq.dev/clearance https://github.com/clearance-io/clearance https://github.com/clearance-io/clearance/tree/main{/dir} https://github.com/clearance-io/clearance/blob/main{/dir}/{file}#L{line}">

## Layout

- `clearance/index.html` is the module root; `clearance/<pkg>/index.html` one page per package directory.
- `404.html` and `index.html` carry the root tags too. Go accepts the meta tag from a non-200 response
  (`cmd/go/internal/web/http.go`: "accepting a non-200 OK here, so people can serve a meta import in their http 404 page"),
  so unknown subpaths still resolve through `404.html`; the per-package pages are the belt-and-braces option.
- `CNAME` (`clearancehq.dev`) and `.nojekyll` are required by Pages.

## Regenerating

    python3 tools/gen.py                       # uses _handoff/sep19-packages.txt if present, else `go list ./...`
    python3 tools/gen.py --packages list.txt   # explicit list, one import path per line

Run it when packages are added or removed, then commit. Setup steps: `JAMES-STEPS.md`.
