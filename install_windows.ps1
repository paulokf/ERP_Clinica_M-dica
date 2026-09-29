Write-Host "==================================================" -ForegroundColor Cyan
Write-Host "     Instalador CliniCore ERP — Windows (WSL2)" -ForegroundColor Cyan
Write-Host "==================================================" -ForegroundColor Cyan

# 1. Checagem do Docker Desktop
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Write-Host "❌ Docker Desktop não encontrado no PATH." -ForegroundColor Red
    Write-Host "Por favor, instale o Docker Desktop com WSL2 habilitado: https://www.docker.com/products/docker-desktop/"
    Exit 1
}

# 2. Verificação se o Docker Daemon está ativo
try {
    docker info > $null 2>&1
} catch {
    Write-Host "❌ O Docker Desktop parece estar fechado. Inicie o Docker Desktop antes de continuar." -ForegroundColor Red
    Exit 1
}

# 3. Criação do arquivo .env
if (-not (Test-Path .env)) {
    Write-Host "Criando arquivo .env base..." -ForegroundColor Yellow
    @"
POSTGRES_USER=clinicore_user
POSTGRES_PASSWORD=clinicore_password
POSTGRES_DB=clinicore_db
DATABASE_URL=postgresql+asyncpg://clinicore_user:clinicore_password@postgres:5432/clinicore_db
REDIS_URL=redis://redis:6379/0
NEXT_PUBLIC_API_URL=http://localhost:8000
"@ | Out-File -FilePath .env -Encoding utf8
}

# 4. Subida dos containers
Write-Host "🚀 Construindo e iniciando serviços..." -ForegroundColor Green
docker compose down --remove-orphans
docker compose up -d --build

Write-Host "==================================================" -ForegroundColor Cyan
Write-Host "✅ CliniCore ERP inicializado no Windows!" -ForegroundColor Green
Write-Host "📍 Frontend: http://localhost:3000"
Write-Host "📍 Backend API: http://localhost:8000/docs"
Write-Host "==================================================" -ForegroundColor Cyan

