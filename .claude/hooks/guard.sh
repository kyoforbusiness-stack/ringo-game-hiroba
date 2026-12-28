#!/bin/sh
# Claude Code PreToolUse guard: blocks dangerous Bash commands.
# Invoked via: sh "$CLAUDE_PROJECT_DIR"/.claude/hooks/guard.sh
# Reads the tool-call JSON from stdin and matches against the raw text
# (robust to quotes inside the command). Exit 2 = block.
input=$(cat)
block() { echo "BLOCKED: $1" >&2; exit 2; }
has() { printf '%s' "$input" | grep -Eq "$1"; }

branch=$(git rev-parse --abbrev-ref HEAD 2>/dev/null)

# 1. Recursive + forced delete, any flag order/case (rm -rf, rm -r -f, rm -Rf ...)
if has 'rm[[:space:]]+-[a-zA-Z]*([rR][a-zA-Z]*[fF]|[fF][a-zA-Z]*[rR])' \
   || has 'rm[[:space:]]+-[a-zA-Z]*[rR][a-zA-Z]*[[:space:]]+-[a-zA-Z]*[fF]' \
   || has 'rm[[:space:]]+-[a-zA-Z]*[fF][a-zA-Z]*[[:space:]]+-[a-zA-Z]*[rR]' \
   || has 'rm[[:space:]][^"]*--recursive[^"]*--force' \
   || has 'rm[[:space:]][^"]*--force[^"]*--recursive'; then
  block "Recursive forced delete (rm -rf etc.) is forbidden. Remove specific files without -r/-f and confirm first."
fi

# 2. git push: no force, no direct push to main/master, no push while on main/master
if has 'git[[:space:]]+push'; then
  if has 'git[[:space:]]+push[^"]*(--force|[[:space:]]-f([[:space:]"]|$))'; then
    block "Force push is forbidden."
  fi
  if has 'git[[:space:]]+push[^"]*[[:space:]](main|master)([[:space:]:"]|$)'; then
    block "Direct push to main/master is forbidden. Push a branch and open a PR."
  fi
  case "$branch" in
    main|master) block "You are on $branch. Switch to a working branch before pushing." ;;
  esac
fi

# 3. Merges: PR merges are the owner's action; no merging while on main/master
if has 'gh[[:space:]]+pr[[:space:]]+merge'; then
  block "Merging PRs is reserved for the owner (Sakamoto). Leave the PR open for approval."
fi
if has 'git[[:space:]]+merge'; then
  case "$branch" in
    main|master) block "Merging on $branch directly is forbidden. Merges happen via PR after approval." ;;
  esac
fi

# 4. Secrets: never stage .env; no blanket staging (git add -A / --all / .)
if has 'git[[:space:]]+add[^"]*\.env'; then
  block ".env / secret files must never be committed."
fi
if has 'git[[:space:]]+add[[:space:]]+(-A|--all|\.)([[:space:]"]|$)'; then
  block "Add files explicitly by name instead of 'git add -A/--all/.' (secret-file protection)."
fi

exit 0
