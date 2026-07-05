# Deploying this Fracker instance

This checkout is wired to one specific Apps Script project through a **local,
untracked `.clasp.json`** — its scriptId is gitignored and never committed.
Deploys go to that project; the app *is* the Google Sheet that script is bound to.

Prereqs: `node` (npx), **@google/clasp v3+** (`npm i -g @google/clasp` — the bare
npm package named `clasp` is a bin-less stub), `python3`.

## One-time setup

1. **Authorize clasp** (opens a browser):
   ```
   npx @google/clasp login
   ```
   Enable the Apps Script API if prompted: https://script.google.com/home/usersettings
   Re-run this whenever you see `invalid_grant` / `invalid_rapt` — that's just an
   expired Google session, not a real failure.
2. **Wire the checkout to an instance** (skip if `.clasp.json` already exists):
   - *New instance:* `tools/bootstrap.sh "Name"` creates the Sheet + script +
     deployment and prints the two files to copy into the repo root.
   - *Existing script:* open the Sheet → Extensions → Apps Script → Project
     Settings → copy the **Script ID**, then:
     ```
     printf '{"scriptId":"<ID>","rootDir":""}' > .clasp.json
     echo '<AKfy…-deployment-id>' > .clasp-deployment   # only to reuse a deployment
     ```
3. **Confirm the target:** `cat .clasp.json` should show this instance's scriptId.

## Every deploy

```
tools/deploy.sh "what changed"
```

- Generates `Build.js` — a gitignored build stamp (message, time, and commit
  SHA, suffixed `-dirty` when the tree has uncommitted changes) shown in the
  version badge's tooltip.
- Pushes `Code.js`, `Index.html`, `Script.html`, `Styles.html`, `Build.js`,
  `appsscript.json` to the project's HEAD — `.claspignore` is a whitelist of
  exactly those six files, so nothing else can ever reach the script project.
- On the **first** run it creates the web-app deployment and remembers its id in
  the gitignored `.clasp-deployment`; **every later run redeploys that same id**,
  so the public `/exec` URL stays stable.
- Prints the live URL when done.

`clasp push` alone is *not* enough — the web app serves a pinned version, so the
redeploy step is what moves the live URL to your new code.

## Notes

- **Bound script required.** This must be a container-bound script (bound to the
  Sheet that is its database). The first load builds every sheet and column
  automatically (`ensureSchema()` in `Code.js`).
- **Access.** `appsscript.json` ships locked down: `access: MYSELF`,
  `executeAs: USER_ACCESSING` — only the deploying account can open it, and everyone
  acts as themselves. To let others in: share the Google Sheet with them (with
  `USER_ACCESSING` the Sheet's share list is the real gate), widen `access` to
  `DOMAIN` or `ANYONE` in `appsscript.json`, then redeploy.
- **Version cap.** Every deploy mints an immutable script version and Apps Script
  caps a project at **200**; `deploy.sh` warns past version 150. The only reset
  is migrating to a fresh script project.
- **Browser smoke test** (no Google needed):
  ```
  python3 tools/build_harness.py
  python3 -m http.server 8765 --directory /tmp/fracker_test
  ```
- This is separate from `tools/bootstrap.sh`, which creates a *brand-new* instance
  (new Sheet + script). Use `deploy.sh` to update *this* one.
