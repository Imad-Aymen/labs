#!/usr/bin/env bash
# CyberLabs — one-click start (Linux / macOS)
set -e
cd "$(dirname "$0")"
if [ ! -d .venv ]; then python3 -m venv .venv; fi
source .venv/bin/activate
pip install -q -r requirements.txt
python manage.py migrate --noinput
python manage.py seed_labs
echo ""
echo "  CyberLabs is running:  http://127.0.0.1:8000/"
echo ""
python manage.py runserver 0.0.0.0:8000
