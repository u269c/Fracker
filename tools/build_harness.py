#!/usr/bin/env python3
"""Build a stubbed browser test page for Fracker.

Apps Script's google.script.run isn't available in a plain browser, so this
assembles the app's HTML with a fake backend (FAKE dataset + recorded saves in
window.__saves) into an output directory you can serve statically:

    python3 tools/build_harness.py [outdir]   # default: /tmp/fracker_test
    python3 -m http.server 8765 --directory /tmp/fracker_test

Used together with .claude/launch.json for browser smoke tests.
"""
import re
import sys
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/fracker_test")

TEST_USER = "francis@example.com"

STUB = """<script>
const FAKE = {
  digestsEnabled: false,
  isOwner: true,
  mySubs: [],
  users: [
    { email: 'francis@example.com', name: 'francis', prefs: JSON.stringify({ last_seen: new Date(Date.now() - 2 * 86400000).toISOString() }), saved_views: '[{"name":"My P0s","state":{"user":"francis","q":"","priority":"P0","status":"open","project":"","portfolio":"","due":"","sort":"due","dir":"asc"}}]' },
    { email: 'sam@example.com', name: 'sam', prefs: JSON.stringify({ avatar: '🐙' }), saved_views: '[]' }
  ],
  portfolios: [
    { id: 'pf-1', name: 'Customer Platform', description: 'Everything customer-facing', status: 'Active', lead: 'francis@example.com' },
    { id: 'pf-2', name: 'Internal Tooling', description: 'Make us faster', status: 'Planning', lead: 'sam@example.com' }
  ],
  projects: [
    { id: 'p-1', name: 'Mobile App', description: 'iOS and Android app rewrite', status: 'Active', portfolio_id: 'pf-1', lead: 'sam@example.com', start_date: '2026-05-01', target_date: '2026-06-05' },
    { id: 'p-2', name: 'Billing Revamp', description: 'New billing engine', status: 'Planning', portfolio_id: 'pf-1', lead: '', start_date: '2026-06-10', target_date: '2026-07-15' },
    { id: 'p-3', name: 'CI Pipeline', description: 'Faster builds', status: 'Active', portfolio_id: 'pf-2', lead: 'alex@example.com', target_date: '2026-08-30' },
    { id: 'p-4', name: 'Skunkworks', description: 'Unattached experiment', status: 'Planning', portfolio_id: '' }
  ],
  tasks: [
    { id: 't-1', project_id: 'p-1', title: 'Login screen', assignee: 'francis@example.com', due_date: '2026-06-05', status: 'In Progress', priority: 'P0', url: '', notes: 'auth flow', milestone_ids: 'i-1', portfolio_initiative_ids: 'pi-1', creation_date: '2026-05-01', completion_date: '', blocked_by: '', sort_order: '10', updated_at: new Date(Date.now() - 3 * 86400000).toISOString(), recurrence: '' },
    { id: 't-2', project_id: 'p-1', title: 'Push notifications', assignee: 'sam@example.com', due_date: '2026-06-20', status: 'Blocked', priority: 'P1', url: '', notes: '', milestone_ids: '', creation_date: '2026-05-02', completion_date: '', blocked_by: 't-1', sort_order: '20', updated_at: '', recurrence: '' },
    { id: 't-3', project_id: 'p-1', title: 'App icon', assignee: 'francis@example.com', due_date: '2026-05-20', status: 'Done', priority: 'P2', url: '', notes: '', milestone_ids: '', creation_date: '2026-05-03', completion_date: '2026-05-19', blocked_by: '', sort_order: '', updated_at: '', recurrence: 'weekly' },
    { id: 't-4', project_id: 'p-2', title: 'Invoice schema', assignee: 'alex@example.com', due_date: '2026-06-12', status: 'To Do', priority: 'P1', url: '', notes: 'tax fields', milestone_ids: '', creation_date: '2026-05-10', completion_date: '', blocked_by: '' },
    { id: 't-5', project_id: 'p-3', title: 'Cache docker layers', assignee: 'sam@example.com', due_date: '2026-06-11', status: 'In Progress', priority: 'P2', url: '', notes: '', milestone_ids: '', creation_date: '2026-05-12', completion_date: '', blocked_by: '' },
    { id: 't-6', project_id: 'p-4', title: 'Prototype', assignee: 'francis@example.com', due_date: new Date(Date.now() + 30 * 86400000).toISOString().split('T')[0], status: 'To Do', priority: '', url: '', notes: '', milestone_ids: '', creation_date: '2026-06-01', completion_date: '', blocked_by: '' },
    { id: 't-7', project_id: 'p-2', title: 'Dunning emails', assignee: 'francis@example.com', due_date: '2026-06-13', status: 'To Do', priority: 'P0', url: '', notes: 'retry ladder', milestone_ids: '', creation_date: '2026-05-15', completion_date: '', blocked_by: '' },
    { id: 't-8', project_id: 'p-1', title: '<img src=x onerror=alert(1)> "quoted" & <b>bold</b>', assignee: 'mallory@example.com', due_date: '2026-06-15', status: 'To Do', priority: 'P2', url: 'javascript:alert(1)', notes: '<script>alert(2)<\\/script>', milestone_ids: '', creation_date: '2026-06-01', completion_date: '', blocked_by: '' }
  ],
  milestones: [
    { id: 'i-1', project_id: 'p-1', name: 'Design', goal: 'UX foundations', depends_on: '', sort_order: '10' },
    { id: 'i-2', project_id: 'p-1', name: 'Build API', goal: 'Backend services', depends_on: 'i-1', sort_order: '20' },
    { id: 'i-3', project_id: 'p-1', name: 'Build UI', goal: 'Frontend screens', depends_on: 'i-1', sort_order: '30', color: '5' },
    { id: 'i-4', project_id: 'p-1', name: 'Beta', goal: 'Ship to testers', depends_on: 'i-2,i-3', sort_order: '40' },
    { id: 'i-5', project_id: 'p-1', name: 'Docs', goal: 'Write the manual', depends_on: '', sort_order: '50' }
  ],
  initiatives: [
    { id: 'pi-1', portfolio_id: 'pf-1', name: 'Enterprise Readiness', goal: 'SOC2 + SSO across the platform', depends_on: '', sort_order: '10' },
    { id: 'pi-2', portfolio_id: 'pf-1', name: 'Mobile Parity', goal: 'Feature parity on mobile', depends_on: 'pi-1', sort_order: '20' }
  ],
  snapshots: (function() {
    const out = [];
    for (let d = 14; d >= 1; d--) {
      const date = new Date(Date.now() - d * 86400000).toISOString().split('T')[0];
      out.push({ snap_date: date, project_id: 'p-1', portfolio_id: 'pf-1', total: 8, done: 2 + Math.floor((14 - d) / 4), open: 6 - Math.floor((14 - d) / 4), blocked: d % 5 === 0 ? 2 : 1, overdue: d < 7 ? 1 : 0 });
      out.push({ snap_date: date, project_id: 'p-2', portfolio_id: 'pf-1', total: 4, done: 1, open: 3, blocked: 0, overdue: d < 4 ? 1 : 0 });
    }
    return out;
  })(),
  comments: [
    { id: 'c-1', task_id: 't-1', author: 'francis@example.com', when: new Date(Date.now() - 5 * 3600000).toISOString(), text: 'Started on the OAuth flow' },
    { id: 'c-2', task_id: 't-1', author: 'sam@example.com', when: new Date(Date.now() - 2 * 3600000).toISOString(), text: 'Heads up, the redirect URI changed' },
    { id: 'c-3', task_id: 't-1', author: 'sam@example.com', when: new Date(Date.now() - 1 * 3600000).toISOString(), text: 'Also updated the docs' },
    { id: 'c-4', task_id: 't-2', author: 'francis@example.com', when: new Date(Date.now() - 26 * 3600000).toISOString(), text: 'Blocked on login screen' }
  ],
  log: [
    { when: new Date(Date.now() - 5 * 60000).toISOString(), who: 'sam@example.com', action: 'updated', kind: 'task', id: 't-1', name: 'Login screen', project_id: 'p-1', details: 'status: To Do → In Progress' },
    { when: new Date(Date.now() - 3 * 3600000).toISOString(), who: 'francis@example.com', action: 'created', kind: 'task', id: 't-2', name: 'Push notifications', project_id: 'p-1', details: '' },
    { when: new Date(Date.now() - 26 * 3600000).toISOString(), who: 'alex@example.com', action: 'deleted', kind: 'task', id: 't-99', name: 'Old spike', project_id: 'p-1', details: '' }
  ]
};
window.__saves = [];
function makeRunner() {
  const r = { _success: null, _failure: null };
  r.withSuccessHandler = function(f){ r._success = f; return r; };
  r.withFailureHandler = function(f){ r._failure = f; return r; };
  ['getSpreadsheetData','saveTask','saveProject','saveMilestone','savePortfolioInitiative','savePortfolio','saveUser','saveComment','updateProjectsOrder','updatePortfoliosOrder','softDelete','setSubscription','resetWorkspace','installDailyJobs','uninstallDailyJobs','sendMyDigestNow','recordDailySnapshot','archiveOldTasks'].forEach(m => {
    r[m] = function(arg){ window.__saves.push({ method: m, payload: arg }); setTimeout(function(){
      if (m === 'getSpreadsheetData') { if (r._success) r._success(JSON.parse(JSON.stringify(FAKE))); }
      else { if (r._success) r._success({ok:true}); }
    }, 60); };
  });
  return r;
}
window.google = { script: {} };
Object.defineProperty(window.google.script, 'run', { get: makeRunner });
</script>
"""


def must_replace(html, old, new):
    """Fail LOUDLY when the template drifts — a silent no-op here means the
    harness keeps 'working' while smoke tests exercise the wrong config."""
    assert html.count(old) == 1, f"template drift: expected exactly one occurrence of {old[:70]!r}"
    return html.replace(old, new)


def build():
    html = (ROOT / "Index.html").read_text(encoding="utf-8")

    # Inline any server-side includes: <?!= include('Name') ?> -> contents of Name.html
    def inline_include(m):
        return (ROOT / (m.group(1) + ".html")).read_text(encoding="utf-8")
    html = re.sub(r"<\?!=\s*include\('([^']+)'\)\s*\?>", inline_include, html)

    # Neutralize the template scriptlets — every one must match exactly once
    html = must_replace(html, 'const IDENTITY_CONTEXT = "<?= userEmail ?>";',
                        f'const IDENTITY_CONTEXT = "{TEST_USER}";')
    html = must_replace(html, 'const APP_URL = "<?= appUrl ?>";',
                        'const APP_URL = "https://script.google.com/macros/s/TEST/exec";')
    html = must_replace(html, 'const SHEET_URL = "<?= sheetUrl ?>";',
                        'const SHEET_URL = "https://docs.google.com/spreadsheets/d/TEST/edit";')
    html = must_replace(html, 'const INSTANCE_DOMAIN = "<?= mailDomain ?>";',
                        'const INSTANCE_DOMAIN = "example.com";')
    html = must_replace(html, 'const BUILD_TITLE = <?!= JSON.stringify(buildTitle) ?>;',
                        'const BUILD_TITLE = "test build: stubbed backend";')
    html = must_replace(html, 'const BUILD_WHEN = <?!= JSON.stringify(buildWhen) ?>;',
                        'const BUILD_WHEN = "2026-07-04 00:00";')
    html = must_replace(html, '<body class="<?= initialBodyClass ?>">', '<body class="">')
    html = must_replace(html, 'const INITIAL_ROUTE = { view: "<?= routeView ?>", pf: "<?= routePf ?>", p: "<?= routeP ?>", t: "<?= routeT ?>" };',
                        'const INITIAL_ROUTE = { view: "", pf: "", p: "", t: "" };')

    # No scriptlet may survive — blanking one silently would hide real drift
    leftovers = re.findall(r"<\?!?=[^?]*\?>", html)
    assert not leftovers, f"unhandled template scriptlets: {leftovers}"

    # Inject the fake backend right after <body ...>
    html = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + "\n" + STUB, html, count=1)

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "index.html").write_text(html, encoding="utf-8")
    print(f"harness written to {OUT}/index.html")


if __name__ == "__main__":
    build()
