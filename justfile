# Developer task runner. Install `just`: https://github.com/casey/just
# Backend tools come from `pip install -r backend/requirements-dev.txt`.
# Frontend tools come from `npm install` in depth-ui/ (lint-front runs it).

# List the available recipes.
default:
    @just --list

# Lint everything (backend + frontend).
lint: lint-back lint-front

# Format everything (backend + frontend).
fmt: fmt-back fmt-front

# Install dependencies: backend dev tools (pip) and frontend packages (npm).
install:
    pip install -r backend/requirements-dev.txt
    cd depth-ui && npm install

# First-time setup: install deps, install the pre-commit hooks, then lint and format.
setup: install
    pre-commit install
    just lint
    just fmt

# Run the app: build the frontend, then start the Flask server (serves UI + API on :5000).
run:
    cd depth-ui && npm run build
    python backend/app.py

# Lint the backend: ruff checks + mypy.
lint-back:
    ruff check backend/
    mypy

# Format the backend: ruff import fixes + the ruff formatter.
fmt-back:
    ruff check --fix backend/
    ruff format backend/

# Lint the frontend: install deps, then prettier + eslint + tsc.
lint-front:
    #!/usr/bin/env bash
    set -euo pipefail
    cd depth-ui
    npm install
    npx --yes prettier@3.3.3 --check "src/**/*.{ts,tsx,js,jsx,css,json}"
    npx eslint .
    npx tsc --noEmit

# Format the frontend: prettier --write.
fmt-front:
    #!/usr/bin/env bash
    set -euo pipefail
    cd depth-ui
    npx --yes prettier@3.3.3 --write "src/**/*.{ts,tsx,js,jsx,css,json}"
