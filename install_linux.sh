#!/usr/bin/env bash
set -e

echo "=================================================="
echo "    Instalador CliniCore ERP — Linux Mint / Ubuntu"
echo "=================================================="

# 1. Checagem do Docker e Docker Compose
if ! command -v docker &> /dev/null; then
    echo "❌ Docker não encontrado. Instalando Docker..."
    sudo apt-get update
    sudo apt-get install -y ca-certificates curl gnupg
    sudo install -m 0755 -d /etc/apt/keyrings
    curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
    sudo chmod a+r /etc/apt/keyrings/docker.gpg
    echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$UBUNTU_CODENAME") stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
    sudo apt-get update
    sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
    sudo usermod -aG docker "$USER"
    echo "⚠️ Adicionado ao grupo docker. Se necessário, reinicie a sessão."
fi

# 2. Resolução do conflito do PostgreSQL nativo
if systemctl is-active --quiet postgresql; then
    echo "⚠️ Serviço PostgreSQL local detectado ativo na porta 5432."
    echo "Liberando a porta para evitar conflitos com o container..."
    sudo systemctl stop postgresql || true
fi

# 3. Criação de variáveis de ambiente se não existirem
if [ ! -f .env ]; then
    echo "Criando arquivo .env padrão..."
    cat << 'ENVFILE' > .env
POSTGRES_USER=clinicore_user
POSTGRES_PASSWORD=clinicore_password
POSTGRES_DB=clinicore_db
DATABASE_URL=postgresql+asyncpg://clinicore_user:clinicore_password@postgres:5432/clinicore_db
REDIS_URL=redis://redis:6379/0
NEXT_PUBLIC_API_URL=http://localhost:8000
ENVFILE
fi

# 4. Construção e subida dos serviços
echo "🚀 Subindo os containers do CliniCore ERP..."
docker compose down --remove-orphans || true
docker compose up -d --build

echo "=================================================="
echo "✅ CliniCore ERP instalado e em execução!"
echo "📍 Frontend: http://localhost:3000"
echo "📍 Backend API (Swagger): http://localhost:8000/docs"
echo "=================================================="
