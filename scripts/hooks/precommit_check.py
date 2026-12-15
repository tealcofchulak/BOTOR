#!/usr/bin/env python3
"""Claude Code PreToolUse hook: block `git commit` while the registry checker fails.

Contract (verified against https://code.claude.com/docs/en/hooks on 2026-12-15):
  - stdin: JSON with hook_event_name, tool_name, tool_input.command, cwd, ...
  - exit 0: tool call proceeds; exit 2: tool call is blocked and stderr is shown to
    the model; any other exit code is a NON-blocking error (the call proceeds).
So: exit 2 only when a commit is attempted and the checker fails; exit 0 otherwise.
Silent on success.

Self-test:  python scripts/hooks/precommit_check.py --self-test
"""
from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
CHECKER = ROOT / "scripts" / "check_registry.py"

SEPARATORS = re.compile(r"\|\||&&|\$\(|[;|&\n(){}`]")
ENV_ASSIGN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
WRAPPERS = {"sudo", "doas", "env", "command", "exec", "time", "nice", "nohup", "builtin",
            "noglob", "xargs", "timeout", "watch", "stdbuf"}
SHELLS = {"sh", "bash", "zsh", "dash", "fish", "pwsh", "powershell", "cmd", "eval"}
# git global options that consume the following token
GIT_OPTS_WITH_VALUE = {"-C", "-c", "--git-dir", "--work-tree", "--namespace",
                       "--super-prefix", "--config-env", "--exec-path", "--attr-source"}


def _tokens(segment: str) -> list[str]:
    try:
        return shlex.split(segment, posix=True)
    except ValueError:  # unbalanced quotes after naive splitting
        return segment.replace('"', " ").replace("'", " ").split()


def _strip_env(tokens: list[str]) -> list[str]:
    i = 0
    while i < len(tokens) and ENV_ASSIGN.match(tokens[i]):
        i += 1
    return tokens[i:]


def _is_git(token: str) -> bool:
    return os.path.basename(token.replace("\\", "/")).lower() in ("git", "git.exe")


def _git_subcommand(tokens: list[str]) -> str | None:
    """Return the git subcommand if tokens[0] is git, else None."""
    if not tokens or not _is_git(tokens[0]):
        return None
    i = 1
    while i < len(tokens):
        t = tokens[i]
        if t in GIT_OPTS_WITH_VALUE:
            i += 2
        elif t.startswith("-"):
            i += 1
        else:
            return t
    return None


def _alias_is_commit(sub: str) -> bool:
    try:
        out = subprocess.run(["git", "config", "--get", f"alias.{sub}"], cwd=ROOT,
                             capture_output=True, text=True, timeout=5).stdout.strip()
    except Exception:
        return False
    if not out:
        return False
    return out.split()[0] == "commit" or is_git_commit(out.lstrip("!"), _depth=1)


def is_git_commit(command: str, _depth: int = 0) -> bool:
    if "git" not in command and _depth == 0:
        return False
    for segment in SEPARATORS.split(command):
        tokens = _strip_env(_tokens(segment))
        if not tokens:
            continue
        head = os.path.basename(tokens[0]).lower()
        if head in WRAPPERS:  # sudo -u x git commit, xargs git commit, timeout 5 git commit
            for j in range(1, len(tokens)):
                if _is_git(tokens[j]):
                    tokens = tokens[j:]
                    break
        sub = _git_subcommand(tokens)
        if sub == "commit":
            return True
        if sub and _depth == 0 and _alias_is_commit(sub):
            return True
        if head in SHELLS and _depth < 3:  # bash -c "git commit ...", eval "..."
            for t in tokens[1:]:
                if "git" in t and is_git_commit(t, _depth + 1):
                    return True
    return False


def run_checker() -> tuple[int, str]:
    p = subprocess.run([sys.executable, str(CHECKER), "--quiet"], cwd=ROOT,
                       capture_output=True, text=True, timeout=120)
    return p.returncode, (p.stderr + p.stdout).strip()


def self_test() -> int:
    yes = [
        "git commit -m 'x'", "git commit -am x", "git commit --amend --no-edit",
        "git -C /tmp/repo commit -m x", "git -c user.name=a commit -m x",
        "git add -A && git commit -m 'feat: y'", "cd repo; git commit", "FOO=1 git commit -m x",
        "bash -c \"git commit -m 'z'\"", "git add . && git --no-pager commit -q -m x",
        "git commit -m \"$(cat <<'EOF'\nmsg\nEOF\n)\"", "/usr/bin/git commit", "sudo git commit -m x",
        "echo hi | xargs git commit -m", "(git commit -m x)", "sudo -u me git commit",
        "timeout 30 git commit -m x", "eval \"git commit -m x\"",
    ]
    no = [
        "git status", "git log --grep commit", "git show commit", "echo git commit",
        "git diff HEAD", "ls", "git push origin main", "grep -r 'git commit' docs",
        "git log -1 --format=%s", "git commit-graph write", "python scripts/check_registry.py",
        "git tag -a m0 -m 'git commit'",
    ]
    bad = [c for c in yes if not is_git_commit(c)] + [c for c in no if is_git_commit(c)]
    for c in bad:
        print(f"MISCLASSIFIED: {c!r}")
    print(f"self-test: {len(yes) + len(no) - len(bad)}/{len(yes) + len(no)} ok")
    return 1 if bad else 0


def main() -> int:
    if "--self-test" in sys.argv:
        return self_test()
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return 0  # not a hook payload: never interfere
    if not isinstance(payload, dict) or payload.get("tool_name") != "Bash":
        return 0
    command = (payload.get("tool_input") or {}).get("command") or ""
    if not isinstance(command, str) or not is_git_commit(command):
        return 0
    try:
        code, output = run_checker()
    except Exception as e:  # fail closed on commits
        code, output = 1, f"could not run registry checker: {e}"
    if code == 0:
        return 0
    print("BOTOR: commit blocked - the registry check is failing. A change with a stale "
          "registry is not complete.\n" + output +
          "\nFix the registry (or run /check), then commit again.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
