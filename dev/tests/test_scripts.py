import datetime
import json
import os
import re
import stat
import subprocess
import sys
import unittest
import zipfile

from helpers import AWS_KEY, PLUGIN, SCRIPTS, Sandbox

DOCS = {
    "README.md": "# Expense Claims\n\n## Purpose\nTracks claims.\n\n## Owner and contacts\nAina.\n\n"
                 "## How to run\nphp artisan serve\n\n## Configuration\nSee .env.example.\n\n## Deployment\nGroup IT.\n",
    "RUNBOOK.md": "# Runbook\n\n## Health check\n/up\n\n## Logs\nstorage/logs\n\n## Common problems\nNone yet.\n\n"
                  "## Restart and recovery\nRestart PHP.\n\n## Escalation\nAina, then Group IT.\n",
    "DATA-INVENTORY.md": "# Data inventory\n\n| Source | Fields | Read or write | Classification |\n|---|---|---|---|\n"
                         "| Claims table | amount | Write | Internal |\n",
}


class NewAppTests(Sandbox):
    def test_creates_app(self):
        app = self.new_app()
        for f in ("docs/decision-record.md", "README.md", "RUNBOOK.md", "DATA-INVENTORY.md", "AGENTS.md",
                  ".gitignore", ".env.example", "scripts/guardrails/secret_scan.py", "scripts/guardrails/guardlib.py"):
            self.assertTrue(os.path.exists(os.path.join(app, f)), f)
        rec = self.read(os.path.join(app, "docs", "decision-record.md"))
        self.assertIn("| Started | %s |" % datetime.date.today().isoformat(), rec)
        self.assertIn("| Toolkit version | 2.0.0 |", rec)
        self.assertIn("# Decision record: Expense Claims", rec)
        self.assertIn('APP_NAME="Expense Claims"', self.read(os.path.join(app, ".env.example")))
        self.assertIn("90 days", self.read(os.path.join(self.apps, "README.md")))
        self.assertTrue(os.path.exists(os.path.join(self.apps, "AGENTS.md")))
        log = self.git(app, "log", "--oneline").stdout.strip().splitlines()
        self.assertEqual(len(log), 1)
        self.assertEqual(self.git(app, "remote").stdout.strip(), "")
        self.assertEqual(self.git(app, "config", "user.email").stdout.strip(), "maker@example.invalid")
        hook = os.path.join(app, ".git", "hooks", "pre-commit")
        self.assertTrue(os.stat(hook).st_mode & stat.S_IXUSR)

    def test_refuses_bad_or_existing(self):
        self.assertEqual(self.script("new_app.py", "Expense Claims")[0], 2)
        self.new_app()
        self.assertEqual(self.script("new_app.py", "expense-claims")[0], 3)
        os.makedirs(os.path.join(self.apps, "notes"))
        self.write(os.path.join(self.apps, "notes", "x.txt"), "x")
        self.assertEqual(self.script("new_app.py", "notes")[0], 4)

    def test_pre_commit_blocks_secret_outside_claude(self):
        app = self.new_app()
        self.write(os.path.join(app, "config.php"), "<?php $k = '%s';" % AWS_KEY)
        self.git(app, "add", "config.php")
        p = self.git(app, "commit", "-m", "leak", check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("Commit blocked", p.stdout + p.stderr)

    def test_merge_scaffold(self):
        app = self.new_app()
        sc = os.path.join(app, ".scaffold", "expense-claims")
        self.write(os.path.join(sc, "README.md"), "# Laravel\n")
        self.write(os.path.join(sc, ".gitignore"), "/vendor\n/node_modules\n.env\n")
        self.write(os.path.join(sc, ".env.example"), "APP_NAME=Laravel\nAPP_ENV=local\nDB_CONNECTION=sqlite\n")
        self.write(os.path.join(sc, ".env"), "APP_NAME=Laravel\n")
        self.write(os.path.join(sc, "app", "Models", "User.php"), "<?php\n")
        self.write(os.path.join(sc, "docs", "framework.md"), "x\n")
        self.write(os.path.join(sc, ".git", "HEAD"), "ref: refs/heads/main\n")
        rc, out, err = self.script("new_app.py", "--merge-scaffold", app)
        self.assertEqual(rc, 0, out + err)
        self.assertFalse(os.path.exists(os.path.join(app, ".scaffold")))
        self.assertIn("Expense Claims", self.read(os.path.join(app, "README.md")))
        gi = self.read(os.path.join(app, ".gitignore"))
        self.assertIn("/vendor", gi)
        self.assertEqual(gi.count("\n.env\n"), 1)
        ex = self.read(os.path.join(app, ".env.example"))
        self.assertIn('APP_NAME="Expense Claims"', ex)
        self.assertIn("DB_CONNECTION=sqlite", ex)
        self.assertIn("LOG_LEVEL=info", ex)
        self.assertTrue(os.path.exists(os.path.join(app, ".env")))
        self.assertTrue(os.path.exists(os.path.join(app, "app", "Models", "User.php")))
        self.assertTrue(os.path.exists(os.path.join(app, "docs", "framework.md")))
        self.assertTrue(os.path.exists(os.path.join(app, "docs", "decision-record.md")))
        self.assertEqual(len(self.git(app, "log", "--oneline").stdout.strip().splitlines()), 1)


class EnvToolTests(Sandbox):
    def setUp(self):
        super().setUp()
        self.d = os.path.join(self.tmp, "app")
        self.write(os.path.join(self.d, ".env"), 'APP_NAME=Claims\nDB_PASSWORD=Hunter22pw\nMAIL_FROM=\n# X=1\n')
        self.write(os.path.join(self.d, ".env.example"), "APP_NAME=\nDB_PASSWORD=\nMAIL_FROM=\nREDSHIFT_HOST=\n")

    def test_names_never_shows_values(self):
        rc, out, _ = self.script("env_tool.py", "names", os.path.join(self.d, ".env"))
        self.assertEqual(rc, 0)
        self.assertNotIn("Hunter22pw", out)
        self.assertIn("DB_PASSWORD (set)", out)
        self.assertIn("MAIL_FROM (empty)", out)
        self.assertNotIn("X (", out)

    def test_check(self):
        rc, out, _ = self.script("env_tool.py", "check", self.d)
        self.assertIn("Missing from .env: REDSHIFT_HOST", out)
        self.assertIn("Empty in .env: MAIL_FROM", out)
        self.assertNotIn("Hunter22pw", out)

    def test_set(self):
        env = os.path.join(self.d, ".env")
        self.assertEqual(self.script("env_tool.py", "set", "DB_PASSWORD", "x", env)[0], 3)
        self.assertEqual(self.script("env_tool.py", "set", "APP_KEY", "x", env)[0], 3)
        self.assertEqual(self.script("env_tool.py", "set", "APP_NAME", "Expense Claims", env)[0], 0)
        self.assertEqual(self.script("env_tool.py", "set", "REDSHIFT_HOST", "dw.internal", env)[0], 0)
        text = self.read(env)
        self.assertIn('APP_NAME="Expense Claims"', text)
        self.assertIn("REDSHIFT_HOST=dw.internal", text)
        self.assertIn("DB_PASSWORD=Hunter22pw", text)


class ReadyCheckTests(Sandbox):
    def fill_for_gate(self, app):
        for name, text in DOCS.items():
            self.write(os.path.join(app, name), text)
        rec_path = os.path.join(app, "docs", "decision-record.md")
        rec = self.read(rec_path).replace("<Personal, or Team or sensitive>", "Team or sensitive")
        rec = rec.replace("## Checks\n\n| Date | Smoke checks | Ready check verdict | Maker's click-through |\n|---|---|---|---|\n",
                          "## Checks\n\n| Date | Smoke checks | Ready check verdict | Maker's click-through |\n|---|---|---|---|\n"
                          "| 2026-12-16 | 4 passed | READY | all tasks fine |\n")
        self.write(rec_path, rec)
        self.write(os.path.join(app, "docs", "handover.md"),
                   "# Handover pack: Expense Claims\n\n17. **Business owner sign-off**: Confirmed by: Siti, 2026-12-16, "
                   "her answer in docs/questions-for-business-owner.md\n")
        self.write(os.path.join(app, "app.py"), "import logging\nlogging.info('x')\n")
        self.write(os.path.join(app, "requirements.txt"), "requests==2.32.3\n")
        self.git(app, "add", "-A")
        self.git(app, "commit", "-qm", "docs")

    def test_fresh_app_has_warnings_not_fails(self):
        app = self.new_app()
        rc, out, _ = self.script("ready_check.py", app)
        self.assertEqual(rc, 0, out)
        self.assertIn("READY WITH WARNINGS", out)
        self.assertIn("placeholder", out)

    def test_gate_fails_on_fresh_app(self):
        app = self.new_app()
        rc, out, _ = self.script("ready_check.py", app, "--gate")
        self.assertEqual(rc, 1)
        self.assertIn("Risk level is Team or sensitive", out)
        self.assertIn("docs/handover.md", out)

    def test_tracked_database_fails(self):
        app = self.new_app()
        self.write(os.path.join(app, "data", "app.sqlite"), "x")
        self.git(app, "add", "-f", "data/app.sqlite")
        self.git(app, "commit", "-qm", "db", "--no-verify")
        rc, out, _ = self.script("ready_check.py", app)
        self.assertEqual(rc, 1)
        self.assertIn("data/app.sqlite", out)

    def test_gate_and_zip(self):
        app = self.new_app()
        self.fill_for_gate(app)
        self.write(os.path.join(app, ".env"), "APP_KEY=base64:" + "B" * 43 + "=\n")
        self.write(os.path.join(app, "database", "database.sqlite"), "db")
        self.write(os.path.join(app, "storage", "app", "private", "real.csv"), "Name\nAli\n")
        rc, out, _ = self.script("ready_check.py", app, "--gate")
        self.assertEqual(rc, 0, out)
        rc, out, _ = self.script("make_handover_zip.py", app)
        self.assertEqual(rc, 0, out)
        z = zipfile.ZipFile(os.path.join(self.apps, "expense-claims-handover.zip"))
        names = z.namelist()
        self.assertIn("expense-claims/docs/decision-record.md", names)
        self.assertTrue(any(n.startswith("expense-claims/.git/") for n in names))
        self.assertFalse(any(n.endswith((".env", ".sqlite", "real.csv")) for n in names), names)

    def test_zip_refused_when_gate_fails(self):
        app = self.new_app()
        rc, out, _ = self.script("make_handover_zip.py", app)
        self.assertEqual(rc, 1)
        self.assertIn("NOT made", out)
        self.assertFalse(os.path.exists(os.path.join(self.apps, "expense-claims-handover.zip")))

    def test_secret_in_history_fails_gate(self):
        app = self.new_app()
        self.write(os.path.join(app, "old.php"), "<?php $k = '%s';" % AWS_KEY)
        self.git(app, "add", "old.php")
        self.git(app, "commit", "-qm", "leak", "--no-verify")
        self.git(app, "rm", "-q", "old.php")
        self.git(app, "commit", "-qm", "remove", "--no-verify")
        self.fill_for_gate(app)
        rc, out, _ = self.script("ready_check.py", app, "--gate")
        self.assertEqual(rc, 1)
        self.assertIn("No secrets in git history", out)
        self.assertNotIn(AWS_KEY, out)


class AlwaysOnTests(Sandbox):
    def test_install_preserves_and_upgrades(self):
        md = os.path.join(self.cfg, "CLAUDE.md")
        self.write(md, "My own notes.\n\n<!-- khindie-bridge:start v1 (old) -->\nold rules\n<!-- khindie-bridge:end -->\n\nMore notes.\n")
        self.assertEqual(self.script("always_on.py", "install")[0], 0)
        text = self.read(md)
        self.assertIn("My own notes.", text)
        self.assertIn("More notes.", text)
        self.assertNotIn("old rules", text)
        self.assertIn("khindie-bridge:start v2", text)
        self.assertIn("khindie-bridge:khindie-bridge", text)
        self.script("always_on.py", "install")
        self.assertEqual(self.read(md).count("khindie-bridge:start"), 1)
        self.assertEqual(self.script("always_on.py", "remove")[0], 0)
        text = self.read(md)
        self.assertNotIn("khindie-bridge", text)
        self.assertIn("More notes.", text)

    def test_check(self):
        self.write(os.path.join(self.cfg, "settings.json"), json.dumps({"enabledPlugins": {"khindie-bridge@khindie": True}}))
        self.script("always_on.py", "install")
        rc, out, _ = self.script("always_on.py", "check")
        self.assertEqual(rc, 0, out)
        self.assertIn("ON for every project", out)


class SessionStartTests(Sandbox):
    def start(self, cwd, source="startup"):
        rc, out, err = self.script("session_start.py", stdin=json.dumps({"cwd": cwd, "source": source}))
        self.assertEqual(rc, 0, err)
        return json.loads(out)["hookSpecificOutput"]["additionalContext"]

    def test_plain_folder(self):
        ctx = self.start(self.home)
        self.assertIn("Khindie Bridge is active", ctx)
        self.assertIn("always-on rules", ctx)
        self.assertNotIn("khindie app", ctx)

    def test_app_and_apps_folder(self):
        app = self.new_app()
        self.assertIn("khindie app \"expense-claims\" (status: Draft", self.start(os.path.join(app, "app")))
        self.assertIn("Apps: expense-claims", self.start(self.apps))

    def test_expired_personal_app(self):
        app = self.new_app()
        rec_path = os.path.join(app, "docs", "decision-record.md")
        rec = self.read(rec_path).replace("<Personal, or Team or sensitive>", "Personal")
        rec = re.sub(r"\| Expires \(Personal only\) \| [^|]+ \|", "| Expires (Personal only) | 2026-01-01 |", rec)
        self.write(rec_path, rec)
        self.assertIn("time limit ended on 2026-01-01", self.start(app))

    def test_compact(self):
        self.assertIn("compacted", self.start(self.home, source="compact"))


class SelfScanTests(Sandbox):
    def test_toolkit_files_hold_no_secrets(self):
        sys.path.insert(0, SCRIPTS)
        import secret_scan
        findings = [f for _, f in secret_scan.scan_paths([PLUGIN]) if f["severity"] == "deny"]
        self.assertEqual(findings, [])


if __name__ == "__main__":
    unittest.main()
