#!/usr/bin/env bash
# Set up a free local language model for `python -m actgen --reading-source local`.
#
#   bash tools/setup_local_model.sh            # installs Ollama if needed, downloads qwen2.5:7b (~4.7 GB)
#   MODEL=llama3.1:8b bash tools/setup_local_model.sh
#
# macOS and Windows: install the Ollama app from https://ollama.com first, then run
# `ollama pull qwen2.5:7b` (this script does the same thing if `ollama` is on your PATH).
# Linux without root: the script unpacks Ollama into ~/.local/ollama.
#
# If ollama.com is blocked on your network, the script falls back to GitHub (for Ollama)
# and Hugging Face (for the model file).
set -euo pipefail
MODEL="${MODEL:-qwen2.5:7b}"
DIR="${OLLAMA_HOME_DIR:-$HOME/.local/ollama}"
GGUF_URL="${GGUF_URL:-https://huggingface.co/bartowski/Qwen2.5-7B-Instruct-GGUF/resolve/main/Qwen2.5-7B-Instruct-Q4_K_M.gguf}"

if command -v ollama >/dev/null 2>&1; then
  OLLAMA=ollama
elif [ -x "$DIR/bin/ollama" ]; then
  OLLAMA="$DIR/bin/ollama"
else
  [ "$(uname -s)" = Linux ] || { echo "Install Ollama from https://ollama.com, then re-run."; exit 1; }
  echo "Downloading Ollama from GitHub releases..."
  mkdir -p "$DIR"
  arch=$(uname -m); [ "$arch" = x86_64 ] && arch=amd64; [ "$arch" = aarch64 ] && arch=arm64
  curl -fL "https://github.com/ollama/ollama/releases/latest/download/ollama-linux-${arch}.tar.zst" -o "$DIR/ollama.tar.zst"
  if command -v zstd >/dev/null; then zstd -dc "$DIR/ollama.tar.zst" | tar -x -C "$DIR"
  else python3 -m pip -q install zstandard && python3 -c "import zstandard,sys;zstandard.ZstdDecompressor().copy_stream(open(sys.argv[1],'rb'),sys.stdout.buffer)" "$DIR/ollama.tar.zst" | tar -x -C "$DIR"; fi
  rm -f "$DIR/ollama.tar.zst"
  OLLAMA="$DIR/bin/ollama"
fi

if ! curl -fs http://localhost:11434/api/tags >/dev/null; then
  echo "Starting the Ollama server..."
  nohup "$OLLAMA" serve > "$HOME/.ollama-serve.log" 2>&1 &
  for _ in $(seq 1 30); do curl -fs http://localhost:11434/api/tags >/dev/null && break; sleep 1; done
fi

if "$OLLAMA" list | grep -q "^${MODEL}"; then
  echo "Model $MODEL is already installed."
elif "$OLLAMA" pull "$MODEL"; then
  echo "Downloaded $MODEL."
else
  echo "ollama pull failed; downloading the model file from Hugging Face instead..."
  mkdir -p "$DIR/models"
  curl -fL "$GGUF_URL" -o "$DIR/models/model.gguf"
  printf 'FROM %s\nPARAMETER num_ctx 8192\n' "$DIR/models/model.gguf" > "$DIR/models/Modelfile"
  "$OLLAMA" create "$MODEL" -f "$DIR/models/Modelfile"
fi

echo "Ready. Try:  python -m actgen --reading-source local --sections reading"
