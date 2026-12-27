# Depth
An Open Source Karaoke System

## Development

The backend is in `backend/` (Flask). The frontend is in `depth-ui/` (Create React App).

### Lint and type checks (pre-commit)

This repo uses [pre-commit](https://pre-commit.com/) to run ruff and mypy on the
backend, and Prettier, ESLint, and `tsc` on the frontend.

```bash
pip install -r backend/requirements-dev.txt   # installs pre-commit, ruff, mypy
pre-commit install                             # run the hooks on every commit
pre-commit run --all-files                     # run the hooks on the whole tree
```

The frontend hooks (ESLint and `tsc`) use the tools installed by `npm install` in
`depth-ui/`. Run that first:

```bash
cd depth-ui && npm install
```

### Task runner (just)

A [`justfile`](https://github.com/casey/just) wraps the lint and format commands:

```bash
just setup       # install deps, install pre-commit hooks, then lint and format
just run         # build the frontend, then start the Flask server on :5000
just install     # backend dev tools (pip) and frontend packages (npm)
just lint        # lint-back (ruff + mypy) and lint-front (prettier + eslint + tsc)
just fmt         # fmt-back (ruff) and fmt-front (prettier)
just lint-back   # backend only
just lint-front  # frontend only (runs npm install in depth-ui/ first)
just fmt-back
just fmt-front
```
