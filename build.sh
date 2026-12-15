#!/usr/bin/env bash
# Build script used by Render. Exit on the first error.
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate
