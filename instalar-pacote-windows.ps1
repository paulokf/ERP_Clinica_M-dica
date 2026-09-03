<#
.SYNOPSIS
    Instalador do ERP Clínica Médica para Windows 10/11.

.DESCRIPTION
    Equivalente Windows de instalar-pacote-linux-mint.sh. Prepara Node.js 22,
    pnpm, Git e MariaDB, extrai o pacote distribuído (.tar.gz ou .zip), instala
    as dependências do projeto e, opcionalmente, cria banco, usuário e .env.

    O instalador não cria dados clínicos, não executa transmissão TISS e não
    configura certificados de operadoras.

.EXAMPLE
    .\instalar-pacote-windows.ps1
.EXAMPLE
    .\instalar-pacote-windows.ps1 -Package .\erp-clinica-medica-completo-20260902T121306Z.tar.gz -SetupDb
.EXAMPLE
    .\instalar-pacote-windows.ps1 -Dest D:\aplicacoes\erp-clinica-medica -DryRun

.NOTES
    Senha do root do MariaDB, quando -SetupDb é usado: informe por
    -RootPassword (SecureString), pela variável de ambiente
    ERP_MARIADB_ROOT_PASSWORD ou deixe o instalador perguntar. Ela nunca é
    passada na linha de comando do cliente MariaDB.
#>
[CmdletBinding()]
param(
    [string]$Package = "",
    [string]$Dest = "",
    [string]$DbName = "erp_clinica",
    [string]$DbUser = "erp_app",
    [System.Security.SecureString]$RootPassword = $null,
    [int]$DbPort = 3306,
    [switch]$SetupDb,
    [switch]$SkipSystem,
    [switch]$DryRun,
    [switch]$Gui
)

$ErrorActionPreference = "Stop"

$AppName = "erp-clinica-medica"
$NodeMajor = 22
$PnpmVersion = "10.4.1"
$ScriptPath = $MyInvocation.MyCommand.Path
$ScriptDir = Split-Path -Parent $ScriptPath
if ([string]::IsNullOrWhiteSpace($Dest)) { $Dest = Join-Path $env:USERPROFILE $AppName }

function Write-Log { param([string]$Message) Write-Host "[erp-installer] $Message" }
function Fail { param([string]$Message) Write-Host "[erp-installer] ERRO: $Message" -ForegroundColor Red; exit 1 }

function Test-CommandExists {
    param([string]$Name)
    return ($null -ne (Get-Command $Name -ErrorAction SilentlyContinue))
}

function Update-SessionPath {
    $machine = [System.Environment]::GetEnvironmentVariable("Path", "Machine")
    $user = [System.Environment]::GetEnvironmentVariable("Path", "User")
    $env:Path = @($machine, $user) -join ";"
}

function New-RandomHex {
    param([int]$ByteCount)
    $bytes = New-Object byte[] $ByteCount
    $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
    try { $rng.GetBytes($bytes) } finally { $rng.Dispose() }
    return (($bytes | ForEach-Object { $_.ToString("x2") }) -join "")
}

function Get-NodeMajorVersion {
    if (-not (Test-CommandExists "node")) { return 0 }
    try { return [int](& node -p "process.versions.node.split('.')[0]") } catch { return 0 }
}

function Find-MariaDbClient {
    if (Test-CommandExists "mariadb") { return (Get-Command mariadb).Source }
    if (Test-CommandExists "mysql") { return (Get-Command mysql).Source }
    $candidates = @()
    foreach ($root in @("$env:ProgramFiles\MariaDB *\bin", "${env:ProgramFiles(x86)}\MariaDB *\bin")) {
        $candidates += @(Get-ChildItem -Path $root -Filter "mariadb.exe" -ErrorAction SilentlyContinue)
        $candidates += @(Get-ChildItem -Path $root -Filter "mysql.exe" -ErrorAction SilentlyContinue)
    }
    if ($candidates.Count -gt 0) { return ($candidates | Sort-Object FullName -Descending | Select-Object -First 1).FullName }
    return ""
}

function Test-ValidIdentifier {
    param([string]$Value)
    return ($Value -match '^[A-Za-z][A-Za-z0-9_]{0,63}$')
}

function Protect-LocalFile {
    param([string]$Path)
    # Remove herança de ACL e concede acesso apenas ao usuário atual e ao SYSTEM.
    $account = "$env:USERDOMAIN\$env:USERNAME"
    & icacls $Path /inheritance:r /grant:r "${account}:(R,W)" "SYSTEM:(F)" | Out-Null
}

function ConvertFrom-SecureStringPlain {
    param([System.Security.SecureString]$Secure)
    if ($null -eq $Secure -or $Secure.Length -eq 0) { return "" }
    $bstr = [System.Runtime.InteropServices.Marshal]::SecureStringToBSTR($Secure)
    try { return [System.Runtime.InteropServices.Marshal]::PtrToStringBSTR($bstr) }
    finally { [System.Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr) }
}

function Read-PlainText {
    param([string]$Prompt)
    return (ConvertFrom-SecureStringPlain (Read-Host -Prompt $Prompt -AsSecureString))
}

# Senha do root em texto claro, mantida apenas em memória durante a execução.
# O parâmetro público é SecureString para que a senha não fique na linha de
# comando do processo nem no histórico do PowerShell.
$RootPasswordPlain = ConvertFrom-SecureStringPlain $RootPassword

# ------------------------------------------------------------------ modo gráfico
if ($Gui) {
    Add-Type -AssemblyName System.Windows.Forms
    Add-Type -AssemblyName Microsoft.VisualBasic
    $dialog = New-Object System.Windows.Forms.OpenFileDialog
    $dialog.Title = "Selecione o pacote ERP"
    $dialog.Filter = "Pacotes ERP (*.tar.gz;*.tgz;*.zip)|*.tar.gz;*.tgz;*.zip|Todos os arquivos (*.*)|*.*"
    $dialog.InitialDirectory = $ScriptDir
    if ($dialog.ShowDialog() -ne [System.Windows.Forms.DialogResult]::OK) { exit 0 }
    $Package = $dialog.FileName

    $Dest = [Microsoft.VisualBasic.Interaction]::InputBox("Diretório de instalação:", "Destino da instalação", $Dest)
    if ([string]::IsNullOrWhiteSpace($Dest)) { exit 0 }
    $DbName = [Microsoft.VisualBasic.Interaction]::InputBox("Nome do banco MariaDB:", "Banco de dados", $DbName)
    if ([string]::IsNullOrWhiteSpace($DbName)) { exit 0 }
    $DbUser = [Microsoft.VisualBasic.Interaction]::InputBox("Usuário MariaDB da aplicação:", "Usuário do banco", $DbUser)
    if ([string]::IsNullOrWhiteSpace($DbUser)) { exit 0 }

    $quote = [char]34
    $arguments = @(
        "-NoProfile", "-ExecutionPolicy", "Bypass", "-NoExit",
        "-File", ($quote + $ScriptPath + $quote),
        "-Package", ($quote + $Package + $quote),
        "-Dest", ($quote + $Dest + $quote),
        "-DbName", $DbName,
        "-DbUser", $DbUser,
        "-SetupDb"
    )
    Start-Process -FilePath "powershell.exe" -ArgumentList $arguments
    exit 0
}

# --------------------------------------------------------------------- validação
if ([string]::IsNullOrWhiteSpace($Package)) {
    $found = Get-ChildItem -Path $ScriptDir -File |
        Where-Object { $_.Name -like "$AppName-completo-*.tar.gz" -or $_.Name -like "$AppName-completo-*.zip" } |
        Sort-Object Name -Descending | Select-Object -First 1
    if ($null -eq $found) { Fail "pacote não encontrado; use -Package ARQUIVO" }
    $Package = $found.FullName
}
if (-not (Test-Path -LiteralPath $Package -PathType Leaf)) { Fail "pacote inexistente: $Package" }
$Package = (Resolve-Path -LiteralPath $Package).Path

if (-not (Test-ValidIdentifier $DbName)) { Fail "nome de banco inválido: $DbName" }
if (-not (Test-ValidIdentifier $DbUser)) { Fail "usuário de banco inválido: $DbUser" }

Write-Log "pacote: $Package"
Write-Log "destino: $Dest"

# -------------------------------------------------------- dependências do sistema
if (-not $SkipSystem) {
    if (-not (Test-CommandExists "winget")) {
        Fail "winget não encontrado; instale o App Installer pela Microsoft Store ou use -SkipSystem"
    }

    if (-not (Test-CommandExists "git")) {
        if ($DryRun) { Write-Log "seria instalado Git" }
        else {
            Write-Log "instalando Git"
            & winget install -e --id Git.Git --accept-package-agreements --accept-source-agreements --silent | Out-Null
            Update-SessionPath
        }
    }

    if ((Get-NodeMajorVersion) -lt $NodeMajor) {
        if ($DryRun) { Write-Log "seria instalado Node.js $NodeMajor" }
        else {
            Write-Log "instalando Node.js $NodeMajor"
            & winget install -e --id OpenJS.NodeJS.LTS --accept-package-agreements --accept-source-agreements --silent | Out-Null
            Update-SessionPath
            if ((Get-NodeMajorVersion) -lt $NodeMajor) {
                Fail "Node.js $NodeMajor não ficou disponível nesta sessão; reabra o PowerShell e execute novamente"
            }
        }
    }

    if ($DryRun) { Write-Log "seria ativado pnpm $PnpmVersion via corepack" }
    else {
        Write-Log "ativando pnpm $PnpmVersion via corepack"
        & corepack enable | Out-Null
        & corepack prepare "pnpm@$PnpmVersion" --activate | Out-Null
        Update-SessionPath
    }

    $mariaService = Get-Service -Name "MariaDB*" -ErrorAction SilentlyContinue
    if ($null -eq $mariaService) {
        if ($DryRun) { Write-Log "seria instalado MariaDB Server na porta $DbPort" }
        else {
            if ([string]::IsNullOrWhiteSpace($RootPasswordPlain)) { $RootPasswordPlain = New-RandomHex 24 }
            Write-Log "instalando MariaDB Server (serviço MariaDB, porta $DbPort)"
            $override = "/passive PASSWORD=$RootPasswordPlain SERVICENAME=MariaDB PORT=$DbPort UTF8=1"
            & winget install -e --id MariaDB.Server --accept-package-agreements --accept-source-agreements --override $override | Out-Null
            Update-SessionPath
            $credentialFile = Join-Path $env:USERPROFILE ".erp-mariadb-root.txt"
            Set-Content -LiteralPath $credentialFile -Value "root:$RootPasswordPlain" -Encoding utf8
            Protect-LocalFile $credentialFile
            Write-Log "senha root do MariaDB gravada em $credentialFile"
        }
    } else {
        Write-Log "MariaDB já instalado: serviço $($mariaService.Name)"
    }

    if ($DryRun) { Write-Log "seria iniciado o serviço MariaDB" }
    else {
        $service = Get-Service -Name "MariaDB*" -ErrorAction SilentlyContinue
        if ($null -ne $service) {
            Write-Log "iniciando o serviço $($service.Name)"
            Set-Service -Name $service.Name -StartupType Automatic
            if ($service.Status -ne "Running") { Start-Service -Name $service.Name }
        }
    }
}

# ----------------------------------------------------------------------- extração
if ($DryRun) {
    Write-Log "seria extraído $Package em $Dest"
    if ($SetupDb) {
        Write-Log "seria criado o banco MariaDB $DbName"
        Write-Log "seria criado o usuário MariaDB $DbUser com senha aleatória"
        Write-Log "seria criado $Dest\.env com DATABASE_URL e JWT_SECRET"
        Write-Log "seria executado pnpm db:push"
    }
    Write-Log "dry-run concluído; nenhuma alteração foi aplicada"
    exit 0
}

$tempDir = Join-Path ([System.IO.Path]::GetTempPath()) ("erp-install-" + [System.Guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $tempDir -Force | Out-Null
try {
    Write-Log "extraindo pacote"
    if ($Package -like "*.zip") {
        Expand-Archive -LiteralPath $Package -DestinationPath $tempDir -Force
    } else {
        if (-not (Test-CommandExists "tar")) { Fail "tar não encontrado; use o pacote .zip ou atualize o Windows" }
        & tar -xzf $Package -C $tempDir
        if ($LASTEXITCODE -ne 0) { Fail "falha ao extrair $Package" }
    }

    $rootDir = Get-ChildItem -Path $tempDir -Directory | Select-Object -First 1
    if ($null -eq $rootDir) { Fail "pacote sem diretório raiz" }

    if (Test-Path -LiteralPath (Join-Path $Dest "package.json")) {
        $backup = "$Dest.backup." + (Get-Date).ToUniversalTime().ToString("yyyyMMddTHHmmssZ")
        Write-Log "instalação existente preservada em $backup"
        Move-Item -LiteralPath $Dest -Destination $backup
    }
    New-Item -ItemType Directory -Path $Dest -Force | Out-Null
    Copy-Item -Path (Join-Path $rootDir.FullName "*") -Destination $Dest -Recurse -Force
} finally {
    Remove-Item -LiteralPath $tempDir -Recurse -Force -ErrorAction SilentlyContinue
}

# -------------------------------------------------------- dependências do projeto
Push-Location $Dest
try {
    if (-not (Test-Path -LiteralPath "package.json")) { Fail "package.json não encontrado após extração" }
    if (-not (Test-CommandExists "pnpm")) {
        Fail "pnpm não disponível; instale Node.js $NodeMajor e execute 'corepack enable' antes de continuar"
    }

    Write-Log "instalando dependências do projeto"
    & pnpm install --frozen-lockfile
    if ($LASTEXITCODE -ne 0) { Fail "pnpm install falhou" }

    if (-not (Test-Path -LiteralPath ".env.example")) {
        $envExample = @"
# Copie para .env e preencha os valores do ambiente local.
DATABASE_URL=mysql://usuario:senha@127.0.0.1:$DbPort/$DbName
JWT_SECRET=gere-um-segredo-longo-e-aleatorio
"@
        Set-Content -LiteralPath ".env.example" -Value $envExample -Encoding utf8
    }

    # --------------------------------------------------------------- banco de dados
    if ($SetupDb) {
        $client = Find-MariaDbClient
        if ([string]::IsNullOrWhiteSpace($client)) {
            Fail "cliente MariaDB não encontrado; instale o MariaDB Server ou remova -SetupDb"
        }

        # Ordem de procura da senha do root: parâmetro -RootPassword, variável de
        # ambiente ERP_MARIADB_ROOT_PASSWORD (para execução não interativa via
        # -File, que só aceita argumentos de texto), arquivo de credencial criado
        # por este instalador e, por fim, pergunta ao operador.
        if ([string]::IsNullOrWhiteSpace($RootPasswordPlain)) {
            $credentialFile = Join-Path $env:USERPROFILE ".erp-mariadb-root.txt"
            if (-not [string]::IsNullOrWhiteSpace($env:ERP_MARIADB_ROOT_PASSWORD)) {
                $RootPasswordPlain = $env:ERP_MARIADB_ROOT_PASSWORD
            } elseif (Test-Path -LiteralPath $credentialFile) {
                $stored = (Get-Content -LiteralPath $credentialFile -Raw).Trim()
                $RootPasswordPlain = $stored.Substring($stored.IndexOf(":") + 1)
            } else {
                $RootPasswordPlain = Read-PlainText "Senha do usuário root do MariaDB"
            }
        }

        $dbPassword = New-RandomHex 24
        $jwtSecret = New-RandomHex 32
        $tick = [char]96

        $sql = @"
CREATE DATABASE IF NOT EXISTS $tick$DbName$tick CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS '$DbUser'@'127.0.0.1' IDENTIFIED BY '$dbPassword';
ALTER USER '$DbUser'@'127.0.0.1' IDENTIFIED BY '$dbPassword';
GRANT ALL PRIVILEGES ON $tick$DbName$tick.* TO '$DbUser'@'127.0.0.1';
FLUSH PRIVILEGES;
"@
        $sqlFile = Join-Path ([System.IO.Path]::GetTempPath()) ("erp-setup-" + [System.Guid]::NewGuid().ToString("N") + ".sql")
        Set-Content -LiteralPath $sqlFile -Value $sql -Encoding ascii
        Protect-LocalFile $sqlFile
        try {
            Write-Log "criando banco $DbName e usuário $DbUser"
            # O SQL entra por stdin em vez do comando `source` do cliente, que
            # depende do parser de caminhos do próprio cliente. A senha do root
            # vai por MYSQL_PWD; nenhuma senha aparece na linha de comando.
            $env:MYSQL_PWD = $RootPasswordPlain
            Get-Content -LiteralPath $sqlFile -Raw | & $client --host=127.0.0.1 --port=$DbPort --user=root --protocol=TCP
            $sqlExit = $LASTEXITCODE
            if ($sqlExit -ne 0) { Fail "falha ao configurar o banco; verifique a senha root e o serviço MariaDB" }
        } finally {
            Remove-Item Env:\MYSQL_PWD -ErrorAction SilentlyContinue
            Remove-Item -LiteralPath $sqlFile -Force -ErrorAction SilentlyContinue
        }

        if (Test-Path -LiteralPath ".env") {
            $envBackup = ".env.backup." + (Get-Date).ToUniversalTime().ToString("yyyyMMddTHHmmssZ")
            Copy-Item -LiteralPath ".env" -Destination $envBackup
            Write-Log "arquivo .env existente preservado em $envBackup"
        }

        $databaseUrl = "mysql://${DbUser}:${dbPassword}@127.0.0.1:$DbPort/$DbName"
        $envContent = @"
DATABASE_URL=$databaseUrl
JWT_SECRET=$jwtSecret
NODE_ENV=development
"@
        Set-Content -LiteralPath ".env" -Value $envContent -Encoding utf8
        Protect-LocalFile ".env"

        Write-Log "aplicando migrações Drizzle"
        $env:DATABASE_URL = $databaseUrl
        & pnpm db:push
        $pushExit = $LASTEXITCODE
        Remove-Item Env:\DATABASE_URL -ErrorAction SilentlyContinue
        if ($pushExit -ne 0) { Fail "pnpm db:push falhou" }

        Write-Log "instalação concluída em $Dest"
        Write-Host @"

Configuração concluída:
  Banco: $DbName
  Usuário: $DbUser
  Ambiente: $Dest\.env
  Inicie com: cd "$Dest"; pnpm dev
"@
    } else {
        Write-Log "instalação concluída em $Dest"
        Write-Host @"

Próximos passos:
  1. Copie "$Dest\.env.example" para "$Dest\.env" e preencha os segredos.
  2. Crie o banco e ajuste DATABASE_URL; não use credenciais de produção em testes.
  3. cd "$Dest"; pnpm check; pnpm test; pnpm build
  4. cd "$Dest"; pnpm dev

O instalador não cria dados clínicos, não executa transmissão TISS e não
configura certificados de operadoras.
"@
    }
} finally {
    Pop-Location
}
