#!/usr/bin/env bash
# Render build script
set -o errexit
pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate
# Warnings only (never fails the build): e.g. session files still on local disk after enabling Cloudinary.
python manage.py check --database default
