#!/bin/sh
# Claude Code PreToolUse guard: blocks dangerous Bash commands.
# Reads the tool call JSON from stdin; exit 2 = block.
input=$(cat)
cmd=$(printf '%s' "$input" | sed -n 's/.*"command"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p')
case "$cmd" in
  *"rm -rf"*|*"rm -fr"*)
    echo "BLOCKED: rm -rf is forbidden. Use a safer, targeted removal and confirm first." >&2
    exit 2 ;;
  *"git push"*"main"*|*"git push"*"master"*|*"git push --force"*|*"git push -f"*)
    echo "BLOCKED: direct push to main / force push is forbidden. Work on a branch and open a PR." >&2
    exit 2 ;;
  *"git merge"*"main"*|*"git checkout main"*"&&"*"git merge"*)
    echo "BLOCKED: merging into main directly is forbidden. Merges happen via PR after approval." >&2
    exit 2 ;;
  *".env"*"git add"*|*"git add"*".env"*|*"git commit"*".env"*)
    echo "BLOCKED: .env / secret files must never be committed." >&2
    exit 2 ;;
esac
exit 0
