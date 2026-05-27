#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

PYTHON_BIN="${PYTHON_BIN:-python3}"
VENV_DIR="${VENV_DIR:-.venv}"
DEEPSEEK_MODEL="${DEEPSEEK_MODEL:-deepseek-r1:1.5b}"
EMBEDDING_MODEL="${EMBEDDING_MODEL:-nomic-embed-text}"
OLLAMA_HOST="${OLLAMA_HOST:-http://localhost:11434}"
STREAMLIT_PORT="${STREAMLIT_PORT:-8501}"
OLLAMA_LOG="$ROOT_DIR/.ollama.log"
OLLAMA_PID_FILE="$ROOT_DIR/.ollama.pid"

info() {
  printf "\033[1;34m[INFO]\033[0m %s\n" "$1"
}

warn() {
  printf "\033[1;33m[WARN]\033[0m %s\n" "$1"
}

fail() {
  printf "\033[1;31m[ERROR]\033[0m %s\n" "$1" >&2
  exit 1
}

ensure_venv() {
  if [ ! -d "$VENV_DIR" ]; then
    info "Creating Python virtual environment..."
    "$PYTHON_BIN" -m venv "$VENV_DIR"
  fi

  info "Installing Python dependencies..."
  "$VENV_DIR/bin/pip" install --disable-pip-version-check -q -r requirements.txt
}

ensure_ollama_command() {
  if ! command -v ollama >/dev/null 2>&1; then
    fail "Ollama is not installed. Download it from https://ollama.com/download"
  fi
}

ollama_is_running() {
  curl -fsS "$OLLAMA_HOST/api/tags" >/dev/null 2>&1
}

start_ollama() {
  if ollama_is_running; then
    info "Ollama server is already running."
    return
  fi

  info "Starting Ollama server..."
  nohup ollama serve >"$OLLAMA_LOG" 2>&1 &
  echo "$!" >"$OLLAMA_PID_FILE"

  for _ in $(seq 1 30); do
    if ollama_is_running; then
      info "Ollama server is ready."
      return
    fi
    sleep 1
  done

  warn "Ollama did not become ready. Last log lines:"
  tail -n 40 "$OLLAMA_LOG" || true
  fail "Start Ollama manually or reinstall/update Ollama, then run this script again."
}

model_exists() {
  curl -fsS "$OLLAMA_HOST/api/tags" | grep -q "\"name\":\"$1\""
}

pull_model() {
  local model="$1"
  local attempts="${MODEL_PULL_ATTEMPTS:-3}"

  if model_exists "$model"; then
    info "Model already installed: $model"
    return
  fi

  info "Pulling model: $model"
  info "This can take several minutes the first time."

  for attempt in $(seq 1 "$attempts"); do
    if ollama pull "$model"; then
      return
    fi

    warn "Model pull failed for $model. Retrying ($attempt/$attempts)..."
    sleep 3
  done

  fail "Could not pull $model. Check your network, then try: ollama pull $model"
}

run_streamlit() {
  info "Starting Streamlit at http://localhost:$STREAMLIT_PORT"
  export DEEPSEEK_MODEL
  export EMBEDDING_MODEL
  "$VENV_DIR/bin/streamlit" run app.py --server.port "$STREAMLIT_PORT"
}

ensure_venv
ensure_ollama_command
start_ollama
pull_model "$DEEPSEEK_MODEL"
pull_model "$EMBEDDING_MODEL"
run_streamlit
