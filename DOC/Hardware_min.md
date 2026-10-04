para dimensionar o hardware para o CliniCore atendendo até 30 usuários simultâneos (recepção, consultórios médicos, faturamento e financeiro), precisamos considerar a carga dos 4 contêineres Docker principais:

    Backend (FastAPI + Uvicorn + SQLAlchemy asyncpg): I/O assíncrono muito leve em CPU, processamento rápido.
    Frontend (Next.js 14 Node runtime): Consome memória moderada no servidor Node.
    PostgreSQL: Exige memória para shared_buffers, cache de índices e pool de conexões (30 a 50 conexões ativas).
    Redis: Cache e mensageria, consumo irrisório de CPU/RAM.

Abaixo estão os requisitos mínimos operacionais e a recomendação ideal para ambiente de produção:
1. Requisitos Mínimos de Hardware (Operação Enxuta)

Configuração suficiente para a aplicação rodar estável com 30 usuários em regime normal:

    Processador (CPU): 2 núcleos físicos / 4 threads (ex.: Intel Core i3 8ª geração+, AMD Ryzen 3, ou 2 a 4 vCPUs em nuvem).
    Memória RAM: 8 GB
        Distribuição estimada:
            Sistema Operacional (Linux Mint / Debian / Ubuntu Server): ~1,0 GB a 1,5 GB
            PostgreSQL: ~1,5 GB (buffers + conexões)
            Backend FastAPI (2 a 3 workers): ~600 MB a 800 MB
            Frontend Next.js: ~600 MB a 1,0 GB
            Redis: ~150 MB
            Margem livre / I/O cache do Linux: ~2,5 GB a 3 GB
    Armazenamento: 60 GB SSD (SATA III ou NVMe)
        Obrigatório o uso de SSD. O PostgreSQL e as compilações do Docker degradam fortemente em discos rígidos mecânicos (HDD).
    Rede: Interface de rede Gigabit (1000 Mbps) se for servidor local na rede da clínica, ou link de pelo menos 25 Mbps síncrono se hospedado em nuvem/VPS.

    Nota: Com 4 GB de RAM o sistema até sobe, mas ao rodar docker compose build ou relatórios pesados (DRE/Fluxo de Caixa), o kernel ativará swap ou o OOM Killer poderá derrubar contêineres. Portanto, 8 GB é o piso seguro.

2. Configuração Recomendada (Produção Confortável e Escalável)

Para garantir resposta abaixo de 100ms nas grades de agendamento, emissão instantânea de laudos/PDFs e execução de rotinas de backup diário sem lentidão:

    Processador (CPU): 4 núcleos / 8 threads (ex.: Intel Core i5 / AMD Ryzen 5, ou 4 vCPUs dedicadas).
    Memória RAM: 16 GB
        Permite alocar 4 GB de shared_buffers e cache de disco para o PostgreSQL, deixando o catálogo TUSS, CBHPM e CID-10 inteiramente em memória RAM.
    Armazenamento: 120 GB a 250 GB SSD NVMe
        Espaço suficiente para o crescimento de laudos em PDF, logs estruturados, snapshots do PostgreSQL e builds locais sem necessidade de expurgo frequente.
    Rede: 1 Gbps cabeada (servidor dedicado ligado direto no switch da clínica).

3. Ajustes Importantes para 30 Usuários no Docker

Se o sistema for rodar em servidor local físico (Linux Mint ou Ubuntu Server):

    Pool de Conexões do SQLAlchemy / asyncpg:
        Configure o pool do banco no database.py para acomodar os 30 acessos:
        python
        Copiar código

        pool_size=20, max_overflow=20

    Workers do FastAPI:
        No docker-compose.yml ou comando do Uvicorn, suba com workers = 3 ou 4 para distribuir as requisições paralelas entre os núcleos da CPU.
    Plano de Backup:
        Reserve um disco externo ou sincronização em nuvem (ex.: pg_dump diário compactado) para cumprir a retenção de prontuários exigida pelo CFM/LGPD.

