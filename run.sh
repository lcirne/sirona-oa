#!/usr/bin/env bash

set -euo pipefail

project_dir="$(cd "$(dirname "$0")" && pwd)"
cd "$project_dir"

.venv/bin/python manage.py migrate
.venv/bin/python manage.py seed_cases
.venv/bin/python manage.py runserver
