# ERP_Clinica_M-dica

ERP-Clinica_Medica
VSCode + Manus + LLM com RAG

O mesmo código-fonte roda em Linux e em Windows. O que muda é apenas o instalador de ambiente.

## Conteúdo do repositório

| Arquivo | Descrição |
| --- | --- |
| `erp-clinica-medica-completo-20260903T154348Z.tar.gz` | Pacote atual (Linux e Windows) |
| `erp-clinica-medica-completo-20260902T121306Z.tar.gz` | Pacote anterior, apenas Linux |
| `instalar-pacote-linux-mint.sh` | Instalador para Linux Mint |
| `instalar-pacote-windows.ps1` | Instalador para Windows 10/11 |

Cada pacote acompanha um arquivo `.sha256` para verificação de integridade.

## Instalação no Linux Mint

Baixe o pacote e o instalador para a mesma pasta e execute:

```bash
sha256sum --check erp-clinica-medica-completo-20260903T154348Z.tar.gz.sha256
chmod +x instalar-pacote-linux-mint.sh
./instalar-pacote-linux-mint.sh --package erp-clinica-medica-completo-20260903T154348Z.tar.gz --setup-db
```

O instalador usa `apt-get` para preparar Node.js 22, pnpm, Git, ferramentas de compilação e MariaDB.

## Instalação no Windows 10/11

Baixe o mesmo pacote e o arquivo `instalar-pacote-windows.ps1` para a mesma pasta e execute em um PowerShell:

```powershell
Unblock-File .\instalar-pacote-windows.ps1
powershell -ExecutionPolicy Bypass -File .\instalar-pacote-windows.ps1 -Package .\erp-clinica-medica-completo-20260903T154348Z.tar.gz -SetupDb
```

Para conduzir a instalação por janelas gráficas, acrescente `-Gui`. Para conferir o fluxo sem alterar o sistema, use `-DryRun`.

O instalador usa `winget` para preparar Node.js 22, pnpm, Git e MariaDB, registra o serviço do banco e executa `pnpm install`. Não é necessário WSL, Docker ou Git Bash.

Para verificar a integridade do pacote no Windows, compare os dois valores:

```powershell
(Get-FileHash .\erp-clinica-medica-completo-20260903T154348Z.tar.gz -Algorithm SHA256).Hash.ToLower()
Get-Content .\erp-clinica-medica-completo-20260903T154348Z.tar.gz.sha256
```

## Documentação

A documentação completa acompanha o pacote, em `docs/`:

- `docs/INSTALACAO-PACOTE.md` — conteúdo do pacote e uso dos dois instaladores
- `docs/MANUAL-LINUX-MINT.md` — operação, backup e troubleshooting no Linux Mint
- `docs/MANUAL-WINDOWS.md` — operação, backup e troubleshooting no Windows
- `docs/DEPENDENCIAS-E-TROUBLESHOOTING.md` — dependências, variáveis de ambiente e comandos
- `docs/ARQUITETURA.md`, `docs/COMPLIANCE.md` e os manuais por módulo

## Aviso

Os instaladores não criam dados clínicos, não preenchem segredos, não configuram certificados de operadoras e não transmitem arquivos TISS. Antes de qualquer uso com dados pessoais e dados referentes à saúde, valide controles de acesso, logs, retenção, base legal, contratos, backups e os requisitos aplicáveis de LGPD, ANS e ANVISA.
