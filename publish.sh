#!/bin/bash
# Publishes this folder as a public GitHub repository. Needs: git, gh (sudo dnf install git gh; gh auth login)
# usage: ./publish.sh [owner/name]        default: <your GitHub name>/zerda-q
# It stops before it publishes anything that looks like a binary, a key or a secret, and asks you once.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
for t in git gh; do command -v $t >/dev/null || { echo "Missing: $t   ->   sudo dnf install git gh"; exit 1; }; done
gh auth status >/dev/null 2>&1 || { echo "First: gh auth login"; exit 1; }
REPO=${1:-$(gh api user -q .login)/zerda-q}
[ -d .git ] || git init -q -b main
printf '%s\n' '*.apk' '*.zip' '*.img' '*.xz' '*.ko' '*.so' '*.jar' '*.dex' '*.odex' '*.vdex' '*.oat' '*.keystore' '*.jks' '*.pem' '*.pk8' '__pycache__/' > .gitignore
git add -A
bad=$(git diff --cached --name-only --diff-filter=ACM | grep -iE '\.(apk|jar|dex|odex|vdex|oat|img|zip|tar|xz|jpg|png|mp4|so|ko|jks|keystore|pem|pk8)$' || true)
[ -z "$bad" ] || { echo "Stopped: these files must not be published:"; echo "$bad"; exit 1; }
sec=$(git diff --cached -U0 | grep -E '^\+' | grep -iE 'BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|api[_-]?key *[=:] *[A-Za-z0-9]{16,}' || true)
[ -z "$sec" ] || { echo "Stopped: something looks like a secret:"; echo "$sec" | cut -c1-120; exit 1; }
big=$(git diff --cached --name-only --diff-filter=ACM | while read -r f; do [ "$(stat -c %s "$f")" -gt 2000000 ] && echo "$f"; done || true)
[ -z "$big" ] || { echo "Stopped: files over 2 MB:"; echo "$big"; exit 1; }
git diff --cached --stat | tail -n 15
echo; read -rp "Publish these files as https://github.com/$REPO (public)? type yes: " a; [ "$a" = yes ] || { echo "Nothing was published."; exit 0; }
git diff --cached --quiet || git commit -q -m "Zerda-Q 0.4: sources and notes on the One UI 2 changes"
if gh repo view "$REPO" >/dev/null 2>&1; then
	git remote get-url origin >/dev/null 2>&1 || git remote add origin "https://github.com/$REPO.git"
	git push -u origin main || { echo "GitHub refused the push: the repository has other commits. Nothing was overwritten."; exit 1; }
else gh repo create "$REPO" --public --source=. --remote=origin --push --description "Zerda-Q: One UI 2.0 for the Galaxy Tab 3 Lite SM-T110/T111, sources and notes (no Samsung files)"; fi
echo "Published: https://github.com/$REPO"
