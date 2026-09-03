#!/usr/bin/env bash
set -Eeuo pipefail

APP_NAME="erp-clinica-medica"
NODE_MAJOR="22"
PNPM_VERSION="10.4.1"
DEFAULT_DEST="${HOME}/${APP_NAME}"
PACKAGE_PATH=""
DEST="${DEFAULT_DEST}"
DRY_RUN="false"
SKIP_SYSTEM="false"
GUI_MODE="false"
SETUP_DB="false"
DB_NAME="erp_clinica"
DB_USER="erp_app"

usage() {
  cat <<'HELP'
Uso:
  ./instalar-pacote-linux-mint.sh [opções]

Opções:
  --package ARQUIVO   Pacote .tar.gz; padrão: primeiro pacote ao lado do instalador
  --dest DIRETÓRIO    Diretório de instalação; padrão: ~/erp-clinica-medica
  --dry-run           Exibe ações sem alterar o sistema
  --skip-system       Não instala pacotes apt nem inicia MariaDB
  --gui               Abre uma interface gráfica para conduzir a instalação
  --setup-db          Cria o banco, usuário e arquivo .env após a instalação
  -h, --help          Exibe esta ajuda
HELP
}

log() { printf '[erp-installer] %s\n' "$*"; }
fail() { printf '[erp-installer] ERRO: %s\n' "$*" >&2; exit 1; }
run() { if [[ "${DRY_RUN}" == "true" ]]; then printf '+ %q' "$1"; shift; printf ' %q' "$@"; printf '\n'; else "$@"; fi; }

while [[ $# -gt 0 ]]; do
  case "$1" in
    --package) [[ $# -ge 2 ]] || fail "--package exige um caminho"; PACKAGE_PATH="$2"; shift 2 ;;
    --dest) [[ $# -ge 2 ]] || fail "--dest exige um diretório"; DEST="$2"; shift 2 ;;
    --dry-run) DRY_RUN="true"; shift ;;
    --skip-system) SKIP_SYSTEM="true"; shift ;;
    --gui) GUI_MODE="true"; shift ;;
    --setup-db) SETUP_DB="true"; shift ;;
    -h|--help) usage; exit 0 ;;
    *) fail "opção desconhecida: $1" ;;
  esac
done

if [[ "${GUI_MODE}" == "true" ]]; then
  command -v zenity >/dev/null 2>&1 || fail "zenity não encontrado; instale com: sudo apt-get install -y zenity"
  PACKAGE_PATH="$(zenity --file-selection --title="Selecione o pacote ERP" --file-filter='Pacotes ERP | *.tar.gz' || true)"
  [[ -n "${PACKAGE_PATH}" ]] || exit 0
  DEST="$(zenity --entry --title="Destino da instalação" --text="Diretório de instalação:" --entry-text="${DEST}" || true)"
  [[ -n "${DEST}" ]] || exit 0
  DB_NAME="$(zenity --entry --title="Banco de dados" --text="Nome do banco MariaDB:" --entry-text="${DB_NAME}" || true)"
  [[ -n "${DB_NAME}" ]] || exit 0
  DB_USER="$(zenity --entry --title="Usuário do banco" --text="Usuário MariaDB da aplicação:" --entry-text="${DB_USER}" || true)"
  [[ -n "${DB_USER}" ]] || exit 0
  command -v x-terminal-emulator >/dev/null 2>&1 || fail "terminal gráfico não encontrado"
  x-terminal-emulator -e bash -c 'script="$1"; shift; "$script" "$@"; status=$?; printf "\nProcesso finalizado com código %s. Pressione Enter para fechar.\n" "$status"; read -r' installer "$0" --package "${PACKAGE_PATH}" --dest "${DEST}" --setup-db
  exit $?
fi

[[ "${EUID}" -ne 0 ]] || fail "execute com usuário comum; o script usa sudo quando necessário"
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
if [[ -z "${PACKAGE_PATH}" ]]; then
  PACKAGE_PATH="$(find "${SCRIPT_DIR}" -maxdepth 1 -type f -name 'erp-clinica-medica-completo-*.tar.gz' -print -quit || true)"
fi
[[ -n "${PACKAGE_PATH}" ]] || fail "pacote não encontrado; use --package ARQUIVO"
[[ -f "${PACKAGE_PATH}" ]] || fail "pacote inexistente: ${PACKAGE_PATH}"

if [[ "${SKIP_SYSTEM}" != "true" ]]; then
  command -v sudo >/dev/null 2>&1 || fail "sudo não encontrado"
  run sudo apt-get update
  run sudo apt-get install -y ca-certificates curl git build-essential mariadb-server mariadb-client
  if ! command -v node >/dev/null 2>&1 || [[ "$(node -p 'process.versions.node.split(".")[0]')" -lt "${NODE_MAJOR}" ]]; then
    if [[ "${DRY_RUN}" == "true" ]]; then
      log "seria executado o instalador NodeSource ${NODE_MAJOR}.x"
    else
      curl -fsSL "https://deb.nodesource.com/setup_${NODE_MAJOR}.x" | sudo -E bash -
      sudo apt-get install -y nodejs
    fi
    PATH="/usr/bin:/bin:${PATH}"
    hash -r
  fi
  if [[ "${PATH}" == /usr/bin:* || "${PATH}" == /usr/bin:/bin:* ]]; then
    run sudo corepack enable
    run sudo corepack prepare "pnpm@${PNPM_VERSION}" --activate
  else
    run corepack enable
    run corepack prepare "pnpm@${PNPM_VERSION}" --activate
  fi
  run sudo systemctl enable --now mariadb
fi

run mkdir -p "${DEST}"
if [[ "${DRY_RUN}" == "true" ]]; then
  log "seria extraído ${PACKAGE_PATH} em ${DEST}"
  if [[ "${SETUP_DB}" == "true" ]]; then
    log "seria criado o banco MariaDB ${DB_NAME}"
    log "seria criado o usuário MariaDB ${DB_USER} com senha aleatória"
    log "seria criado ${DEST}/.env com DATABASE_URL e JWT_SECRET"
    log "seria executado DATABASE_URL=... pnpm db:push"
  fi
else
  TMP_DIR="$(mktemp -d)"
  trap 'rm -rf "${TMP_DIR}"' EXIT
  tar -xzf "${PACKAGE_PATH}" -C "${TMP_DIR}"
  ROOT_DIR="$(find "${TMP_DIR}" -mindepth 1 -maxdepth 1 -type d -print -quit)"
  [[ -n "${ROOT_DIR}" ]] || fail "pacote sem diretório raiz"
  if [[ -e "${DEST}/package.json" ]]; then
    BACKUP="${DEST}.backup.$(date -u +%Y%m%dT%H%M%SZ)"
    log "instalação existente preservada em ${BACKUP}"
    mv "${DEST}" "${BACKUP}"
    mkdir -p "${DEST}"
  fi
  cp -a "${ROOT_DIR}/." "${DEST}/"
fi

if [[ "${DRY_RUN}" != "true" ]]; then
  cd "${DEST}"
  [[ -f package.json ]] || fail "package.json não encontrado após extração"
  command -v pnpm >/dev/null 2>&1 || fail "pnpm não disponível; instale Node.js ${NODE_MAJOR} e pnpm antes de continuar"
  pnpm install --frozen-lockfile
  if [[ ! -f .env.example ]]; then
    cat > .env.example <<'ENV'
# Copie para .env e preencha os valores do ambiente local.
DATABASE_URL=mysql://usuario:senha@127.0.0.1:3306/erp_clinica
JWT_SECRET=gere-um-segredo-longo-e-aleatorio
ENV
  fi
  if [[ "${SETUP_DB}" == "true" ]]; then
    command -v mariadb >/dev/null 2>&1 || fail "cliente mariadb não encontrado"
    command -v openssl >/dev/null 2>&1 || fail "openssl não encontrado"
    valid_identifier() { [[ "$1" =~ ^[A-Za-z][A-Za-z0-9_]{0,63}$ ]]; }
    valid_identifier "${DB_NAME}" || fail "nome de banco inválido: ${DB_NAME}"
    valid_identifier "${DB_USER}" || fail "usuário de banco inválido: ${DB_USER}"
    DB_PASSWORD="$(openssl rand -hex 24)"
    JWT_SECRET="$(openssl rand -hex 32)"
    sudo mariadb --protocol=socket <<SQL
CREATE DATABASE IF NOT EXISTS \`${DB_NAME}\` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS '${DB_USER}'@'127.0.0.1' IDENTIFIED BY '${DB_PASSWORD}';
ALTER USER '${DB_USER}'@'127.0.0.1' IDENTIFIED BY '${DB_PASSWORD}';
GRANT ALL PRIVILEGES ON \`${DB_NAME}\`.* TO '${DB_USER}'@'127.0.0.1';
FLUSH PRIVILEGES;
SQL
    if [[ -f .env ]]; then
      ENV_BACKUP=".env.backup.$(date -u +%Y%m%dT%H%M%SZ)"
      cp -p .env "${ENV_BACKUP}"
      log "arquivo .env existente preservado em ${ENV_BACKUP}"
    fi
    umask 077
    cat > .env <<ENV
DATABASE_URL=mysql://${DB_USER}:${DB_PASSWORD}@127.0.0.1:3306/${DB_NAME}
JWT_SECRET=${JWT_SECRET}
NODE_ENV=development
ENV
    chmod 600 .env
    DATABASE_URL="mysql://${DB_USER}:${DB_PASSWORD}@127.0.0.1:3306/${DB_NAME}" pnpm db:push
  fi
  log "instalação concluída em ${DEST}"
  if [[ "${SETUP_DB}" == "true" ]]; then
    cat <<INFO
Configuração concluída:
  Banco: ${DB_NAME}
  Usuário: ${DB_USER}
  Ambiente: ${DEST}/.env
  Inicie com: cd "${DEST}" && pnpm dev
INFO
  else
    cat <<INFO
Próximos passos:
  1. cp "${DEST}/.env.example" "${DEST}/.env" e preencha os segredos.
  2. Crie o banco e ajuste DATABASE_URL; não use credenciais de produção em testes.
  3. cd "${DEST}" && pnpm check && pnpm test && pnpm build
  4. cd "${DEST}" && pnpm dev

O instalador não cria dados clínicos, não executa transmissão TISS e não configura certificados de operadoras.
INFO
  fi
else
  log "dry-run concluído; nenhuma alteração foi aplicada"
fi
