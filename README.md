# Fracker

A program / portfolio / task manager that lives **entirely in a Google Sheet**.
Apps Script is the server, the Sheet is the database, one HTML page is the UI.
No infrastructure, no accounts, no cost.

## What it does

- **Dashboard → portfolios → projects**, each project with a Kanban board and
  a filterable, sortable task table with bulk edit.
- **Milestones** (per project) and **initiatives** (per portfolio) with
  dependency layouts and colors; tasks tag one of each.
- **Timeline** (Gantt from start/target dates), portfolio health, scope &
  burndown per project.
- **Comments, activity log, blockers, recurring tasks.**
- **Email notifications** — subscribe to any task/project/portfolio;
  immediate or daily digest, per scope, off by default. Immediate mail is
  sent from the acting user's account (disclosed in Settings).
- **People** — display names, emoji avatars, and plain **nicknames** for
  folks who haven't signed in yet (they claim their stuff on first login).
- **Keyboard-first** — `j/k/l/h` + `t/i/c/b/m` on the board, `⇧D/⇧I/⇧N` to
  navigate/create, `⇧K/⇧T` section jumps, `z`/`⇧Z` undo/redo, `⌘K` palette.
  Press `?` in the app for everything.
- Full in-app help, undo for every change, and a workspace reset guarded by
  an actual labyrinth.

## Run your own

Prereqs: `node` (for npx), clasp **v3** (`npx @google/clasp`), `python3`.

```bash
git clone https://github.com/u269c/Fracker.git && cd Fracker
# set timeZone in appsscript.json FIRST — triggers fire in the script's timezone
npx @google/clasp login   # one-time; also enable the Apps Script API at
                          # https://script.google.com/home/usersettings
tools/bootstrap.sh "My Fracker"
```

That creates a fresh Sheet + bound script, pushes the code, deploys the web
app, and prints your URL. Open it, click through Google's *"unverified app"*
warning (Advanced → Go to… — it's your own script), approve the permissions,
and the app builds its sheets automatically on first load.

To use `tools/deploy.sh` afterwards, wire this checkout to the instance:
copy `.clasp.json` from `~/Fracker-instances/<slug>/` into the repo root and
put the printed deployment id in `.clasp-deployment` (both stay gitignored).

**Sharing:** share the *Sheet* with your teammates — the Sheet's share list
is the app's access list. Keep the Sheet in My Drive (Shared Drives disable
the owner-only admin features).

## Updating a live instance

```bash
tools/deploy.sh "what changed"   # clasp push + repoint the stable /exec URL
```

## Hacking on it

| File | Role |
|---|---|
| `Code.js` | server: data access, schema/migrations, notifications, jobs |
| `Index.html` / `Script.html` / `Styles.html` | the UI (markup / JS / CSS) |
| `tools/build_harness.py` | builds `/tmp/fracker_test/index.html` with a stubbed backend for browser/jsdom tests |

Schema is code: adding a sheet or column means bumping `SCHEMA_VERSION` in
`Code.js` — instances self-migrate on next load, idempotently, under a lock.
Versioning: patch = behavior change, minor = schema change, aesthetics = no
bump.

## License

Apache-2.0 — see [LICENSE](LICENSE).
