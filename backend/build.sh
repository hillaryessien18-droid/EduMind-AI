#!/usr/bin/env bash
# Render build script
set -o errexit
pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate
# ADMIN_EMAIL + ADMIN_PASSWORD create (or reset) the admin account, since Render's free plan has no shell.
if [ -n "${ADMIN_EMAIL:-}" ]; then
  python manage.py ensure_admin
fi
# SEED_DEMO=true fills the site with the demo catalog (courses, videos, quizzes, session files).
# Safe on every deploy: only missing pieces are added. Demo accounts can't sign in unless
# DEMO_PASSWORD is set, since the default password is public in this repository.
if [ "${SEED_DEMO:-}" = "true" ]; then
  if [ -n "${DEMO_PASSWORD:-}" ]; then
    python manage.py seed_demo --password "$DEMO_PASSWORD"
  else
    python manage.py seed_demo --no-login
  fi
fi
# Warnings only (never fails the build): e.g. session files still on local disk after enabling Cloudinary.
python manage.py check --database default
