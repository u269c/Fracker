#!/usr/bin/env bash
#
# Bootstrap a brand-new Fracker instance.
#
# Creates a fresh Google Sheet with a bound Apps Script project, pushes the
# app code into it, and deploys it as a web app. The app creates all its
# sheets/columns automatically on first load (ensureSchema in Code.js), so a
# new instance is fully working the moment you open the printed URL.
#
# Usage:
#   tools/bootstrap.sh "My Team Fracker"             # workdir: ~/Fracker-instances/my-team-fracker
#   tools/bootstrap.sh "My Team Fracker" ~/elsewhere  # explicit workdir
#
# The workdir must NOT be inside this repo (or any clasp project): clasp
# refuses to create a project where a parent directory already has one.
#
# Prerequisites:
#   - node/npx and python3 installed
#   - @google/clasp v3+ (the bare npm package 'clasp' is a bin-less stub)
#   - logged in to clasp:        npx @google/clasp login
#   - Apps Script API enabled:   https://script.google.com/home/usersettings
#
# Each instance keeps its own .clasp.json inside its workdir, so the repo's
# main instance is never touched. To push updates to an instance later:
#   cp Code.js Index.html Script.html Styles.html appsscript.json <workdir>/
#   (cd <workdir> && npx @google/clasp push -f && npx @google/clasp deploy -i <deploymentId>)
#
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
APP_FILES=(Code.js Index.html Script.html Styles.html appsscript.json)

NAME="${1:-Fracker}"
SLUG="$(echo "$NAME" | tr '[:upper:]' '[:lower:]' | tr ' ' '-' | tr -cd 'a-z0-9-')"
TARGET="${2:-$HOME/Fracker-instances/$SLUG}"

say()  { printf '\n\033[1m▸ %s\033[0m\n' "$*"; }
die()  { printf '\033[31m✖ %s\033[0m\n' "$*" >&2; exit 1; }

# --- preflight ---------------------------------------------------------------
command -v npx >/dev/null || die "npx not found — install Node.js first"
command -v python3 >/dev/null || die "python3 not found — needed to read .clasp.json"
# clasp: prefer an installed binary, fall back to npx with the REAL package name.
if command -v clasp >/dev/null; then CLASP=(clasp); else CLASP=(npx @google/clasp); fi
CLASP_MAJOR="$("${CLASP[@]}" --version 2>/dev/null | grep -oE '^[0-9]+' || echo 0)"
[ "$CLASP_MAJOR" -ge 3 ] || die "@google/clasp v3+ required (found major: $CLASP_MAJOR) — npm i -g @google/clasp"
for f in "${APP_FILES[@]}"; do
  [ -f "$REPO_DIR/$f" ] || die "missing $f — run this from a checkout of the Fracker repo"
done
RESUME=""
[ -f "$TARGET/.clasp.json" ] && RESUME=1   # mid-run failure? rerun resumes from push
d="$(cd "$(dirname "$TARGET")" 2>/dev/null && pwd || echo "$HOME")"
while [ "$d" != "/" ]; do
  [ -f "$d/.clasp.json" ] && die "$d contains a .clasp.json — clasp would refuse; pick a workdir outside any clasp project"
  d="$(dirname "$d")"
done

say "Checking clasp login"
# clasp 3 can't reliably print who is logged in, so just check that
# credentials exist; real auth problems surface with clasp's own error later.
if [ ! -f "$HOME/.clasprc.json" ]; then
  die "not logged in to clasp — run: npx @google/clasp login   (and enable the Apps Script API at https://script.google.com/home/usersettings)"
fi

# --- create sheet + bound script ----------------------------------------------
say "Creating Google Sheet \"$NAME\" with a bound Apps Script project"
mkdir -p "$TARGET"
cp "${APP_FILES[@]/#/$REPO_DIR/}" "$TARGET/"
cd "$TARGET"
if [ -n "$RESUME" ]; then
  say "Workdir already has .clasp.json — resuming (skipping create-script)"
elif ! "${CLASP[@]}" create-script --type sheets --title "$NAME"; then
  die "clasp create-script failed — if the error mentions invalid_grant/invalid_rapt, your Google session expired: run 'npx @google/clasp login' and retry"
fi

SCRIPT_ID="$(python3 -c "import json; print(json.load(open('.clasp.json'))['scriptId'])")"
PARENT_ID="$(python3 -c "
import json
d = json.load(open('.clasp.json'))
p = d.get('parentId') or ''
print(p[0] if isinstance(p, list) and p else p)")"

# From here on the cloud project EXISTS — a failure must not lose its pointers.
trap 'printf "\n\033[31m✖ bootstrap failed AFTER the cloud project was created.\033[0m
   Script editor: https://script.google.com/d/$SCRIPT_ID/edit
   Spreadsheet:   https://docs.google.com/spreadsheets/d/$PARENT_ID
   Workdir kept:  $TARGET — rerun the same command to resume from the push step.\n" >&2' ERR

# --- push code + deploy --------------------------------------------------------
say "Pushing app code"
"${CLASP[@]}" push -f

say "Deploying as web app"
if [ -n "$RESUME" ] && [ -s .clasp-deployment ]; then
  DEPLOYMENT_ID="$(tr -d '[:space:]' < .clasp-deployment)"
  "${CLASP[@]}" deploy -i "$DEPLOYMENT_ID" -d "bootstrap (resumed)"
else
  DEPLOY_OUT="$("${CLASP[@]}" deploy -d "bootstrap")"
  echo "$DEPLOY_OUT"
  DEPLOYMENT_ID="$(echo "$DEPLOY_OUT" | grep -o 'AKfy[A-Za-z0-9_-]*' | head -1)"
  [ -n "$DEPLOYMENT_ID" ] || die "could not parse deployment id from clasp output — run 'npx @google/clasp list-deployments' in $TARGET"
  printf '%s\n' "$DEPLOYMENT_ID" > .clasp-deployment
fi
trap - ERR

# --- summary -------------------------------------------------------------------
APP_URL="https://script.google.com/macros/s/$DEPLOYMENT_ID/exec"
cat <<SUMMARY

──────────────────────────────────────────────────────────────────────
✅ New Fracker instance "$NAME" is deployed.

   App (open this!):  $APP_URL
   Spreadsheet:       https://docs.google.com/spreadsheets/d/$PARENT_ID
   Script editor:     https://script.google.com/d/$SCRIPT_ID/edit
   Instance workdir:  $TARGET

Next steps:
  1. Open the app URL and approve the one-time permissions prompt.
     The first load creates all sheets and columns automatically.
  2. Press ? in the app to enable daily digests / weekly reports.
  3. To let your team in: share the Google Sheet with them (the Sheet's
     share list is the real gate under USER_ACCESSING), widen access
     from "MYSELF" to "DOMAIN" or "ANYONE" in appsscript.json, redeploy.

To update this instance after changing the app:
  cp ${APP_FILES[*]} $TARGET/
  (cd $TARGET && npx @google/clasp push -f && npx @google/clasp deploy -i $DEPLOYMENT_ID)

To drive it with tools/deploy.sh from the repo instead:
  cp $TARGET/.clasp.json $TARGET/.clasp-deployment $REPO_DIR/
  (both are gitignored; deploy.sh will reuse this exact deployment id)
──────────────────────────────────────────────────────────────────────
SUMMARY
