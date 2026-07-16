#!/usr/bin/env bash
# Ubuntu 24.04 setup + run script for xIoTz AI Security Analyst (FastAPI UI)
#
# Usage:
#   chmod +x scripts/ubuntu24_setup_and_run.sh
#   ./scripts/ubuntu24_setup_and_run.sh              # setup + run
#   ./scripts/ubuntu24_setup_and_run.sh setup        # install only
#   ./scripts/ubuntu24_setup_and_run.sh run          # run only
#   ./scripts/ubuntu24_setup_and_run.sh run --host 0.0.0.0 --port 8000
#
set -euo pipefail

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV_DIR="${APP_DIR}/venv"
PYTHON_BIN="${PYTHON_BIN:-python3}"
HOST="${HOST:-0.0.0.0}"
PORT="${PORT:-8000}"
MODE="${1:-all}"

if [[ "${MODE}" == "run" || "${MODE}" == "setup" || "${MODE}" == "all" ]]; then
  shift || true
fi

# Optional overrides: --host / --port
while [[ $# -gt 0 ]]; do
  case "$1" in
    --host)
      HOST="$2"
      shift 2
      ;;
    --port)
      PORT="$2"
      shift 2
      ;;
    *)
      echo "Unknown argument: $1" >&2
      exit 1
      ;;
  esac
done

log() { echo -e "\n==> $*\n"; }

need_cmd() {
  command -v "$1" >/dev/null 2>&1 || {
    echo "Missing required command: $1" >&2
    exit 1
  }
}

setup() {
  log "Updating apt and installing system packages (Ubuntu 24.04)"
  sudo apt-get update -y
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y \
    python3 \
    python3-venv \
    python3-pip \
    python3-dev \
    build-essential \
    curl \
    ca-certificates \
    chromium-browser \
    fonts-liberation \
    libnss3 \
    libatk-bridge2.0-0 \
    libgtk-3-0 \
    libx11-xcb1 \
    libxcb-dri3-0 \
    libdrm2 \
    libgbm1 \
    libasound2t64 \
    unzip

  # Chromium package name can differ; try chromium as fallback.
  if ! command -v chromium-browser >/dev/null 2>&1 && ! command -v chromium >/dev/null 2>&1; then
    sudo DEBIAN_FRONTEND=noninteractive apt-get install -y chromium || true
  fi

  need_cmd "${PYTHON_BIN}"
  log "Python version: $(${PYTHON_BIN} --version)"

  if [[ ! -d "${VENV_DIR}" ]]; then
    log "Creating virtualenv at ${VENV_DIR}"
    "${PYTHON_BIN}" -m venv "${VENV_DIR}"
  else
    log "Virtualenv already exists: ${VENV_DIR}"
  fi

  # shellcheck disable=SC1091
  source "${VENV_DIR}/bin/activate"

  log "Upgrading pip and installing Python dependencies"
  python -m pip install -U pip setuptools wheel
  python -m pip install -r "${APP_DIR}/requirements.txt"

  if [[ ! -f "${APP_DIR}/config/secrets.toml" ]]; then
    if [[ -f "${APP_DIR}/.streamlit/secrets.toml" ]]; then
      echo "NOTE: Using legacy .streamlit/secrets.toml (fallback)."
      echo "      Prefer: cp config/secrets.toml.example config/secrets.toml"
    else
      echo "WARNING: Missing ${APP_DIR}/config/secrets.toml"
      echo "         Copy config/secrets.toml.example → config/secrets.toml before login / AI / ES."
    fi
  else
    echo "Found secrets file: config/secrets.toml"
  fi

  if [[ -z "${XIOTZ_SESSION_SECRET:-}" ]]; then
    # Persist a stable secret for this machine/user if not already set.
    SECRET_FILE="${APP_DIR}/.xiotz_session_secret"
    if [[ ! -f "${SECRET_FILE}" ]]; then
      openssl rand -hex 32 > "${SECRET_FILE}"
      chmod 600 "${SECRET_FILE}"
      echo "Created ${SECRET_FILE}"
    fi
  fi

  log "Setup complete"
}

run_app() {
  cd "${APP_DIR}"
  # shellcheck disable=SC1091
  source "${VENV_DIR}/bin/activate"

  if [[ -z "${XIOTZ_SESSION_SECRET:-}" && -f "${APP_DIR}/.xiotz_session_secret" ]]; then
    export XIOTZ_SESSION_SECRET="$(<"${APP_DIR}/.xiotz_session_secret")"
  fi

  export PYTHONPATH="${APP_DIR}${PYTHONPATH:+:${PYTHONPATH}}"

  log "Starting FastAPI app on http://${HOST}:${PORT}"
  echo "Open in browser: http://127.0.0.1:${PORT}  (or http://<server-ip>:${PORT})"
  echo "Stop with Ctrl+C"
  echo

  exec uvicorn backend.app:app --host "${HOST}" --port "${PORT}"
}

case "${MODE}" in
  setup)
    setup
    ;;
  run)
    if [[ ! -d "${VENV_DIR}" ]]; then
      echo "venv not found. Run: $0 setup" >&2
      exit 1
    fi
    run_app
    ;;
  all)
    setup
    run_app
    ;;
  *)
    echo "Usage: $0 [all|setup|run] [--host 0.0.0.0] [--port 8000]" >&2
    exit 1
    ;;
esac
