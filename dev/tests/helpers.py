import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PLUGIN = os.path.join(ROOT, "plugins", "khindie-bridge")
SCRIPTS = os.path.join(PLUGIN, "scripts")


class Sandbox(unittest.TestCase):
    """Each test gets its own home, Apps folder, Claude config and plugin data folder."""

    def setUp(self):
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix="khindie-test-"))
        self.home = os.path.join(self.tmp, "home")
        self.apps = os.path.join(self.home, "Apps")
        self.cfg = os.path.join(self.tmp, "claude-config")
        self.data = os.path.join(self.tmp, "plugin-data")
        for d in (self.home, self.cfg, self.data):
            os.makedirs(d)
        gitconfig = os.path.join(self.tmp, "gitconfig")
        open(gitconfig, "w").close()
        self.env = dict(os.environ, KHINDIE_HOME=self.home, KHINDIE_APPS_DIR=self.apps, HOME=self.home,
                        CLAUDE_CONFIG_DIR=self.cfg, CLAUDE_PLUGIN_DATA=self.data, GIT_CONFIG_GLOBAL=gitconfig,
                        GIT_CONFIG_NOSYSTEM="1")
        for k in ("GIT_AUTHOR_NAME", "GIT_AUTHOR_EMAIL", "GIT_COMMITTER_NAME", "GIT_COMMITTER_EMAIL"):
            self.env.pop(k, None)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def script(self, name, *args, cwd=None, stdin=None):
        p = subprocess.run([sys.executable, os.path.join(SCRIPTS, name)] + list(args), cwd=cwd or self.tmp,
                           env=self.env, input=stdin, capture_output=True, text=True)
        return p.returncode, p.stdout, p.stderr

    def guard(self, mode, tool, tool_input, cwd=None):
        payload = json.dumps({"tool_name": tool, "tool_input": tool_input, "cwd": cwd or self.tmp})
        rc, out, err = self.script("guard.py", mode, stdin=payload, cwd=cwd)
        self.assertEqual(rc, 0, err)
        if not out.strip():
            return None, ""
        o = json.loads(out)["hookSpecificOutput"]
        return o["permissionDecision"], o["permissionDecisionReason"]

    def bash(self, command, cwd=None, tool="Bash"):
        return self.guard("bash", tool, {"command": command}, cwd=cwd)[0]

    def git(self, repo, *args, check=True):
        p = subprocess.run(["git", "-C", repo] + list(args), env=self.env, capture_output=True, text=True)
        if check and p.returncode != 0:
            raise AssertionError("git %s failed: %s" % (" ".join(args), p.stderr))
        return p

    def write(self, path, text):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)

    def read(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    def new_app(self, name="expense-claims"):
        rc, out, err = self.script("new_app.py", name, "--maker", "Aina Test")
        self.assertEqual(rc, 0, out + err)
        return os.path.join(self.apps, name)


AWS_KEY = "AKIA" + "ABCDEFGHIJKLMNOP"
PRIVATE_KEY = "-----BEGIN RSA PRIVATE " + "KEY-----"
