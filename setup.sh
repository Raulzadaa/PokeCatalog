#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_ROOT"

VENV_DIR="$PROJECT_ROOT/.pokevenv"

if command -v python3.12 >/dev/null 2>&1; then
  PYTHON_CMD="python3.12"
elif command -v python3.11 >/dev/null 2>&1; then
  PYTHON_CMD="python3.11"
elif command -v python3 >/dev/null 2>&1; then
  PYTHON_CMD="python3"
else
  echo "Erro: Python 3.11 ou 3.12 não encontrado. Instale o Python 3 e execute novamente."
  exit 1
fi

PYTHON_VERSION="$($PYTHON_CMD --version 2>&1)"
echo "Usando $PYTHON_VERSION"

if [[ ! -d "$VENV_DIR" ]]; then
  echo "Criando ambiente virtual em $VENV_DIR..."
  "$PYTHON_CMD" -m venv "$VENV_DIR"
else
  echo "Ambiente virtual já existe em $VENV_DIR."
fi

"$VENV_DIR/bin/python" -m pip install --upgrade pip
"$VENV_DIR/bin/python" -m pip install -r "$PROJECT_ROOT/requirements.txt"

mkdir -p "$PROJECT_ROOT/backend/db"

chmod +x "$PROJECT_ROOT/start.sh"

echo
echo "Instalação concluída!"
echo "Execute o projeto com: ./start.sh"
echo "Depois acesse: http://127.0.0.1:8000"
