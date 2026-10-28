# CliniCore — ERP Modular para Clínicas Oftalmológicas

ERP + Prontuário Eletrônico do Paciente (PEP) para clínicas oftalmológicas, construído para operar **local-first** (instalação na própria clínica) ou em **VPS dedicada**, com conformidade a **LGPD**, **ANS/TISS**, **TUSS**, **CBHPM/AMB** e às resoluções do **CFM** sobre prontuário eletrônico.

> **Status:** desenvolvimento ativo. Módulo de autenticação, RBAC granular e auditoria encadeada implementados; módulos de negócio (agenda, PEP, faturamento, financeiro) em construção.

---

## Sumário

- [O que já está pronto](#o-que-já-está-pronto)
- [Visão de produto](#visão-de-produto)
- [Stack técnica](#stack-técnica)
- [Arquitetura](#arquitetura)
- [Estrutura de diretórios](#estrutura-de-diretórios)
- [Instalação por sistema operacional](#instalação-por-sistema-operacional)
- [Configuração](#configuração)
- [Rodando em desenvolvimento](#rodando-em-desenvolvimento)
- [Primeiro usuário (master)](#primeiro-usuário-master)
- [Migrações de banco](#migrações-de-banco)
- [Segurança e conformidade](#segurança-e-conformidade)
- [Roadmap de módulos](#roadmap-de-módulos)
- [Backup e restauração](#backup-e-restauração)
- [Solução de problemas](#solução-de-problemas)
- [Licença e contato](#licença-e-contato)

---

## O que já está pronto

| Módulo | Status | Descrição |
|---|---|---|
| Autenticação | ✅ | Login email/senha, JWT 15 min + refresh rotativo com estado em Redis, TOTP opcional, lockout após 5 tentativas |
| RBAC granular | ✅ | Usuário N:N Perfil N:N Permissão; perfil `Administrador` com bypass; decorator `@require("modulo:acao")` |
| Auditoria | ✅ | Tabela `audit_log` append-only com hash chain HMAC-SHA256; verificação de integridade da cadeia |
| Soft delete | ✅ | Todas as entidades com `deletado_em` / `deletado_por` (rastreabilidade exigida em saúde) |
| Migrações | ✅ | Alembic assíncrono, baseline aplicada |
| Infra local | ✅ | Docker Compose com PostgreSQL 16 + Redis 7, portas isoladas para coexistir com outros projetos |
| Cadastros base | 🔄 | Em construção (pacientes, médicos, convênios, salas) |
| Agenda | 🔄 | Em construção (15 médicos / 3 consultórios, detecção de conflito) |
| PEP oftalmológico | 🔄 | Em construção (campos bilaterais OD/OE) |
| Faturamento TISS | 📋 | Planejado |
| Financeiro + Repasses | 📋 | Planejado |

Legenda: ✅ implementado · 🔄 em desenvolvimento · 📋 planejado

---

## Visão de produto

O CliniCore cobre o ciclo operacional de uma clínica oftalmológica de pequeno e médio porte:

1. **Recepção** — cadastro de pacientes (dados completos: nome, CPF, CNS, contato, convênio, matrícula), agendamento por médico e consultório, confirmação de consultas D-1, remarcação em massa em caso de ausência médica.
2. **Médico** — abertura do prontuário com anamnese e exame oftalmológico bilateral (acuidade visual, refração, pressão intraocular, biomicroscopia, fundoscopia, tonometria, paquimetria, campo visual, OCT, retinografia), prescrição de óculos e medicamentos, registro de procedimentos realizados com lateralidade, assinatura digital do laudo.
3. **Faturamento** — montagem de guias TISS por convênio, codificação TUSS/CBHPM/AMB, geração de XML conforme XSD oficial ANS, agrupamento em lotes, controle de glosas e recurso.
4. **Financeiro** — fluxo de caixa, conciliação de convênios, repasse a médicos por regra configurável (percentual ou valor fixo por procedimento/convênio), fechamento mensal, DRE e balancete.
5. **RH** — cadastro de funcionários, escalas, controle de ponto.
6. **Administração** — gestão de usuários e perfis, parametrização global, consulta de auditoria.
7. **Master** — acesso irrestrito a todos os módulos de todas as clínicas em cenários multi-instância.

**Perfis de acesso**: Recepção, Faturamento, Financeiro, Médico, Administração, Master. Cada perfil recebe um conjunto de permissões granulares (ex.: `paciente:criar`, `agenda:cancelar`, `financeiro:fechar`); somente `Master` tem acesso total implícito.

---

## Stack técnica

**Backend**
- Python 3.12
- FastAPI 0.115
- SQLAlchemy 2.0 async + asyncpg
- Alembic (migrações assíncronas)
- Pydantic v2 + pydantic-settings
- bcrypt 4.2 (hash de senha) — sem passlib, por estabilidade com bcrypt≥4.1
- python-jose[cryptography] (JWT HS256)
- pyotp (2FA TOTP)
- redis[hiredis] (sessões de refresh)
- Celery (jobs assíncronos — planejado)
- Poetry (gerenciamento de dependências, venv local em `.venv`)

**Banco e cache**
- PostgreSQL 16 (JSONB para payloads TISS imutáveis, `INET` para IP em auditoria)
- Redis 7 (refresh token state, cache, filas)

**Frontend (a montar)**
- Next.js 14 (App Router) + TypeScript
- Tailwind CSS + Shadcn UI
- TanStack Query + Axios (interceptors de refresh automático)
- React Hook Form + Zod (validação)

**Infra**
- Docker Compose (dev e prod)
- Nginx como reverse proxy (produção)
- Deploy alvo: Linux VPS ou servidor local da clínica

---

## Arquitetura
