# Pipeline de Dados — Winthor → SQL Server

> Pipeline de dados automatizado que extrai informações do ERP Winthor (Oracle/Totvs),
> organiza em camadas Bronze e Gold, e entrega dados atualizados diariamente no SQL Server —
> eliminando a alimentação manual de planilhas Excel.

![Python](https://img.shields.io/badge/Python-3.12+-blue)
![Oracle](https://img.shields.io/badge/Fonte-Oracle%20%2F%20Winthor-red)
![SQL Server](https://img.shields.io/badge/Destino-SQL%20Server-CC2927)
![Status](https://img.shields.io/badge/Status-Em%20Desenvolvimento-yellow)

---

## O Problema

As planilhas da empresa eram alimentadas **manualmente** com dados extraídos do ERP Winthor.
Esse processo consumia horas de trabalho repetitivo, era propenso a erros humanos e não escalava.

Conectar usuários Excel diretamente ao banco Oracle era inviável — risco operacional, de segurança
e de performance para o ERP em produção.

**A solução:** um pipeline automatizado que roda todo dia de madrugada, extrai os dados do Winthor,
e disponibiliza tudo no SQL Server pronto para consumo via Power Query — sem intervenção humana.

---

## Arquitetura

O projeto segue a **Arquitetura Medalhão** (Bronze → Gold), padrão de mercado em Engenharia de Dados:

```
┌─────────────────────────────────────────────────────────────┐
│                     Servidor Windows                         │
│                                                             │
│  ┌──────────────┐    ┌─────────────┐    ┌───────────────┐  │
│  │    ORACLE    │    │   BRONZE    │    │     GOLD      │  │
│  │   Winthor    │───▶│  CSV diário │───▶│  SQL Server   │  │
│  │  (via views) │    │  com data   │    │   DW_MPLUB    │  │
│  └──────────────┘    └─────────────┘    └───────┬───────┘  │
│                                                  │          │
│                                    ┌─────────────┘          │
│                                    │  Power Query / ODBC    │
│                                    ▼                        │
│                              ┌──────────┐                   │
│                              │  Excel   │                   │
│                              └──────────┘                   │
│                                                             │
│  ┌─────────────────────────────────────┐                   │
│  │   SQL Server Agent — 06h diário     │                   │
│  └─────────────────────────────────────┘                   │
└─────────────────────────────────────────────────────────────┘
```

| Camada | Formato | Responsabilidade |
|--------|---------|-----------------|
| **Views Oracle** | SQL | Joins, filtros e seleção de colunas — inteligência de negócio |
| **Bronze** | CSV datado | Dado bruto salvo localmente — proteção contra falhas |
| **Gold** | SQL Server | Tabelas prontas para consumo analítico |

> **Por que Bronze antes do Gold?**
> Se o SQL Server estiver indisponível durante a extração, o CSV já foi salvo.
> O pipeline pode reprocessar sem precisar consultar o Oracle novamente.

---

## Domínios de Dados (fase inicial)

| Tabela SQL Server | View Oracle | Conteúdo |
|---|---|---|
| `dw_clientes` | `VW_DW_CLIENTES` | Cadastro de clientes ativos |
| `dw_produtos` | `VW_DW_PRODUTOS` | Cadastro de produtos ativos |
| `dw_faturamento` | `VW_DW_FATURAMENTO` | Notas fiscais e movimentação |
| `dw_categorias` | `VW_DW_CATEGORIAS` | Categorias de produtos |

---

## Stack Tecnológica

| Componente | Tecnologia | Motivo da escolha |
|---|---|---|
| Linguagem | Python 3.12+ | Padrão de mercado em Engenharia de Dados |
| Oracle driver | `oracledb` (**thick mode** ✅) | Servidor é Oracle 11g (11.2.0.4.0) — thin mode exige 12.1+. Resolvido com Oracle Instant Client (`init_oracle_client`) |
| SQL Server driver | `pyodbc` + `sqlalchemy` | Combinação padrão Python → SQL Server |
| Manipulação de dados | `pandas` | Leitura de queries e carga no banco |
| Credenciais | `python-dotenv` | Variáveis de ambiente — senhas nunca no código |
| Agendamento | SQL Server Agent | Já disponível na infraestrutura — sem instalar nada novo |

---

## Estrutura do Projeto

```
C:\DataPipeLine\
├── .env                         ← credenciais (NUNCA versionar)
├── .env.example                 ← modelo de credenciais
├── .gitignore
├── README.md
├── bronze\                      ← CSVs extraídos do Oracle (retenção: 7 dias)
├── logs\                        ← log de cada execução (retenção: 30 dias)
├── sql\
│   └── views\
│       ├── VW_DW_CLIENTES.sql
│       ├── VW_DW_PRODUTOS.sql
│       ├── VW_DW_FATURAMENTO.sql
│       └── VW_DW_CATEGORIAS.sql
└── scripts\
    ├── config.py                ← configurações centrais (tabelas, caminhos)
    ├── oracle_to_bronze.py      ← PASSO 1: extrai Oracle → CSV
    ├── bronze_to_gold.py        ← PASSO 2: carrega CSV → SQL Server
    ├── run_pipeline.py          ← orquestra tudo (chamado pelo SQL Server Agent)
    └── testes\
        ├── teste_oracle.py      ← valida conexão Oracle
        └── teste_sqlserver.py   ← valida conexão SQL Server
```

---

## Como Configurar (primeira vez)

### Pré-requisitos

- Python 3.12+ instalado no servidor Windows
- SQL Server com banco `DW_MPLUB_COMERCIAL` criado
- Acesso de leitura ao Oracle do Winthor
- ODBC Driver 17 for SQL Server instalado

### 1. Criar e ativar o ambiente virtual

```cmd
cd C:\DataPipeLine
python -m venv .venv
.venv\Scripts\activate
```

### 2. Instalar dependências

```cmd
pip install oracledb pandas pyodbc sqlalchemy python-dotenv
```

### 3. Configurar credenciais

Copie `.env.example` para `.env` e preencha com os valores reais:

```ini
ORACLE_USER=seu_usuario
ORACLE_PASSWORD=sua_senha
ORACLE_DSN=192.168.x.x:1521/service_name

SQLSERVER_HOST=nome-do-servidor
SQLSERVER_DATABASE=DW_MPLUB_COMERCIAL
SQLSERVER_USER=pipeline_user
SQLSERVER_PASSWORD=sua_senha
```

### 4. Validar conexões

```cmd
python scripts\testes\teste_oracle.py
python scripts\testes\teste_sqlserver.py
```

### 5. Rodar o pipeline manualmente

```cmd
python scripts\run_pipeline.py
```

---

## Como Rodar (dia a dia)

O pipeline executa automaticamente via **SQL Server Agent** todo dia às **06h00**.
Nenhuma ação manual é necessária.

Em caso de falha, um e-mail de alerta é enviado automaticamente.

---

## Como Adicionar Nova Tabela

Apenas **dois passos:**

1. Crie a view no Oracle e valide: `SELECT COUNT(*) FROM VW_DW_NOVA_TABELA`
2. Adicione uma linha em `scripts\config.py`:

```python
TABELAS = [
    ("VW_DW_CLIENTES",      "dw_clientes"),
    ("VW_DW_PRODUTOS",      "dw_produtos"),
    ("VW_DW_FATURAMENTO",   "dw_faturamento"),
    ("VW_DW_CATEGORIAS",    "dw_categorias"),
    ("VW_DW_FORNECEDORES",  "dw_fornecedores"),  # ← nova linha
]
```

Na próxima execução, a tabela aparece automaticamente no SQL Server.

---

## Como Conectar o Excel

1. Excel → **Dados** → **Obter Dados** → **Do Banco de Dados SQL Server**
2. Servidor: `<nome-do-servidor-sql>`
3. Banco: `DW_MPLUB_COMERCIAL`
4. Autenticação: usuário `excel_user` (somente leitura)
5. Selecione a tabela → **Carregar**
6. Para atualizar: **Dados** → **Atualizar Tudo**

---

## Tratamento de Erros

| Situação | Comportamento |
|---|---|
| Oracle indisponível | Pipeline aborta; CSV anterior preservado; erro no log |
| View retorna 0 linhas | Alerta no log; SQL Server não é atualizado para esse domínio |
| SQL Server indisponível | Pipeline aborta após Bronze; CSV salvo para reprocessar |
| Timeout de conexão | 3 tentativas com intervalo de 30s antes de abortar |

---

## Roadmap

- [x] Arquitetura e design do pipeline
- [x] Ambiente Python configurado
- [x] Estrutura de pastas e credenciais
- [ ] Views Oracle criadas e validadas
- [x] Teste de conexão SQL Server (`teste_sqlserver.py`)
- [x] Teste de conexão Oracle (`teste_oracle.py`) — thick mode, Oracle 11g 11.2.0.4.0
- [x] Banco `DW_MPLUB_COMERCIAL` criado no SQL Server
- [ ] Scripts `oracle_to_bronze.py` e `bronze_to_gold.py`
- [ ] Orquestrador com logging
- [ ] SQL Server Agent configurado
- [ ] Excel conectado via Power Query
- [ ] Pipeline em produção por 5 dias consecutivos
- [ ] Carga incremental para faturamento (volumes maiores)
- [ ] Migração para Azure SQL
- [ ] Agentes de IA consumindo `DW_MPLUB_COMERCIAL`

---

## Autor

**Raphael Valente**
Pós-graduando em Engenharia de Dados e IA

---

*Pipeline Winthor v1.0 — primeiro pipeline de dados em produção*
