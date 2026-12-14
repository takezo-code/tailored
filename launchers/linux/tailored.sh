#!/usr/bin/env sh
set -e
cd "$(dirname "$0")/../.."

if ! command -v uv >/dev/null 2>&1; then
    echo "Instalando o uv, que traz o Python do Tailored..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    PATH="$HOME/.local/bin:$PATH"
    export PATH
fi

echo "Abrindo o Tailored. Na primeira vez, a instalação pode levar alguns minutos."
exec uv run --no-dev tailored-app
