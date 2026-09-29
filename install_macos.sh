#!/usr/bin/env bash
set -e

echo "=================================================="
echo "       Instalador CliniCore ERP — macOS"
echo "=================================================="

# 1. Checagem de Homebrew e Docker
if ! command -v docker &> /dev/null; then
    echo "⚠️ Docker não detectado."
    if ! command -v brew &> /dev/null; then
        echo "❌ Homebrew não encontrado. Instale o Homebrew ou o Docker Desktop para Mac."
        exit 1
    fi
    echo "Instalando Docker Desktop via Homebrew Cask..."
    brew install --cask docker
    echo "Abra o aplicativo Docker em /Applications para concluir a inicialização do motor."
    exit 0
fi

# 2. Criação do .env
if [ ! -f .env ]; then
    echo "Criando arquivo .env base..."
    cat << 'ENVFILE' > .env
POSTGRES_USER=clinicore_user
POSTGRES_PASSWORD=clinicore_password
POSTGRES_DB=clinicore_db
DATABASE_URL=postgresql+asyncpg://clinicore_user:clinicore_password@postgres:5432/clinicore_db
REDIS_URL=redis://redis:6379/0
NEXT_PUBLIC_API_URL=http://localhost:8000
ENVFILE
fi

# 3. Inicialização dos containers
echo "🚀 Levantando serviços com Docker Compose..."
docker compose down --remove-orphans || true
docker compose up -d --build

echo "=================================================="
echo "✅ CliniCore ERP em execução no macOS!"
echo "📍 Frontend: http://localhost:3000"
echo "📍 Backend API: http://localhost:8000/docs"
echo "=================================================="
