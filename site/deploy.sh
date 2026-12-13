#!/bin/sh
# Deploy site/_site to github.com/easy-to-learn-kz/easytolearn.kz (branch main, GitHub Pages, domain easytolearn.kz).
# Runs in GitHub Actions (.github/workflows/build.yml) after every push to main of the book repository.
# Each deploy is one fresh commit (force push), so the site repo does not pile up old PDFs.
# Access: an SSH deploy key with write access on easytolearn.kz; the workflow loads it from the secret
# SITE_DEPLOY_KEY and passes it through GIT_SSH_COMMAND. Nothing is written into this repository.
# usage: site/deploy.sh [git remote, default git@github.com:easy-to-learn-kz/easytolearn.kz.git]
set -eu
HERE=$(cd "$(dirname "$0")" && pwd)
SRC="$HERE/_site"
[ -f "$SRC/index.html" ] || { echo "build first: python3 site/build.py"; exit 1; }
[ -f "$SRC/CNAME" ] || { echo "CNAME missing in _site"; exit 1; }
REMOTE=${1:-git@github.com:easy-to-learn-kz/easytolearn.kz.git}
SHA=$(git -C "$HERE/.." rev-parse --short HEAD 2>/dev/null || echo local)
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
cp -a "$SRC/." "$TMP/"
cd "$TMP"
git init -q && git checkout -q -b main
git -c user.name="Easy to Learn bot" -c user.email="noreply@easytolearn.kz" add -A
git -c user.name="Easy to Learn bot" -c user.email="noreply@easytolearn.kz" commit -q \
  -m "Site build $(date -u +%Y-%m-%dT%H:%MZ) from easy-to-learn-kz/book@$SHA"
git push -q -f "$REMOTE" main
echo "pushed $(git rev-parse --short HEAD) (book@$SHA)"
