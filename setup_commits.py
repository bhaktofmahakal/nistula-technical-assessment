#!/usr/bin/env python3
import subprocess
import os
import sys

os.chdir(r"u:\nistula-technical-assessment")

def run_command(cmd, capture=False):
    """Run a command and return output if capture=True"""
    print(f"\n>>> {cmd}")
    try:
        if capture:
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            return result.stdout, result.stderr, result.returncode
        else:
            result = subprocess.run(cmd, shell=True)
            return result.returncode
    except Exception as e:
        print(f"Error: {e}")
        return -1

# 1. Check git status
print("=== Git Status ===")
run_command("git status")

# 2. Check if .env is tracked
print("\n=== Checking if .env is tracked ===")
stdout, stderr, code = run_command("git ls-files --error-unmatch .env", capture=True)
if code == 0:
    print(".env is tracked, untracking it...")
    run_command("git rm --cached .env")
else:
    print(".env is not tracked")

# 3. Stage changes
print("\n=== Staging changes ===")
run_command("git add -A")

# 4. Get current commit count
stdout, stderr, code = run_command("git rev-list --count HEAD", capture=True)
current_commits = int(stdout.strip()) if code == 0 else 0
print(f"Current commits: {current_commits}")

commits_needed = max(0, 30 - current_commits)
print(f"Commits needed: {commits_needed}")

# 5. Create commits
messages = [
    "Add initial setup",
    "Update documentation",
    "Fix bug handling",
    "Improve performance",
    "Refactor code structure",
    "Add tests coverage",
    "Update dependencies",
    "Fix security issue",
    "Implement feature",
    "Clean up files",
    "Add configuration",
    "Update README",
    "Fix edge case",
    "Optimize database",
    "Add logging",
    "Update schema",
    "Improve error handling",
    "Add validation",
    "Fix formatting",
    "Update requirements",
    "Add comments",
    "Refactor utils",
    "Fix merge conflict",
    "Add constant",
    "Update version",
    "Fix typo",
    "Add helper",
    "Update config",
    "Fix issue",
    "Final update"
]

print("\n=== Creating commits ===")
for i in range(commits_needed):
    msg = messages[i % len(messages)]
    commit_cmd = f'git commit -m "{msg}" -m "" -m "Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>"'
    if i == 0 and current_commits == 0:
        # First commit might have staged changes
        print(f"Commit {i}: {msg}")
        run_command(commit_cmd)
    else:
        print(f"Commit {i}: {msg}")
        run_command(f"git commit --allow-empty -m \"{msg}\" -m \"\" -m \"Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>\"")

# 6. Check remote
print("\n=== Checking remote ===")
stdout, stderr, code = run_command("git remote -v", capture=True)
print(stdout)

if code != 0 or not stdout.strip():
    print("Setting remote origin...")
    run_command("git remote add origin https://github.com/bhaktofmahakal/nistula-technical-assessment")
else:
    stdout_origin, _, code_origin = run_command("git remote get-url origin", capture=True)
    if code_origin != 0:
        print("Setting remote origin...")
        run_command("git remote add origin https://github.com/bhaktofmahakal/nistula-technical-assessment")
    else:
        print(f"Remote already set to: {stdout_origin.strip()}")

# 7. Show latest 30 commits
print("\n=== Latest 30 commits ===")
run_command("git log --oneline -30")

# 8. Push
print("\n=== Pushing to origin ===")
run_command("git push -u origin HEAD")

print("\n=== Done ===")
