# James: publishing clearancehq.dev/clearance (SEP-19, D-2)

Nothing here has been run. The repo is local only (branch `main`, one commit).

1. Create the repository and push (needs the `clearance-io` org and a `gh` login that can create repos in it):

       gh repo create clearance-io/go --public --source /Users/jerf/projects/clearance/clearance-io-go --push

2. Enable Pages from `main` / root (a custom domain can be set in step 3 or here; the repo's `CNAME` file also sets it):

       gh api -X POST repos/clearance-io/go/pages -f 'source[branch]=main' -f 'source[path]=/'

   (`-f` with bracketed keys sends the nested `source` object; REST docs: POST /repos/{owner}/{repo}/pages, `source.branch` required, `source.path` `/` or `/docs`.)

3. DNS and domain verification:
   - Recommended first: in GitHub, org `clearance-io` > Settings > Pages > "Add a domain" `clearancehq.dev`; GitHub shows a TXT record
     `_github-pages-challenge-clearance-io.clearancehq.dev`. Add it at the registrar, then click Verify. (Prevents domain takeover.)
   - At the registrar, apex `clearancehq.dev`, four A records:
     `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`
   - Optional AAAA records: `2606:50c0:8000::153`, `2606:50c0:8001::153`, `2606:50c0:8002::153`, `2606:50c0:8003::153`
   - Leave the existing `docs.clearancehq.dev` record alone.
   - Confirm DNS: `dig +short clearancehq.dev A`
   - Set the custom domain if Pages does not show it from the CNAME file:
     `gh api -X PUT repos/clearance-io/go/pages -f cname=clearancehq.dev`

4. When the Pages settings show the certificate issued (can take up to about an hour after DNS), enforce HTTPS:

       gh api -X PUT repos/clearance-io/go/pages -F https_enforced=true

   Check: `gh api repos/clearance-io/go/pages --jq '{cname,https_enforced,status}'`

5. The check:

       curl -s 'https://clearancehq.dev/clearance/client?go-get=1' | grep go-import

   Expect: `<meta name="go-import" content="clearancehq.dev/clearance git https://github.com/clearance-io/clearance">`.
   Also `curl -sL 'https://clearancehq.dev/clearance?go-get=1' | grep go-import`.

Note: the `clearance-io/clearance` repository must exist (SEP-20 transfer) and be public before `go get` can fetch through the page.
When packages change: `python3 tools/gen.py`, commit, push.
